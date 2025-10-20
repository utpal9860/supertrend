import schedule
import time
import logging
import os
from datetime import datetime, timedelta
from screener import SupertrendScreener


class ScreenerScheduler:
    """
    Handles scheduling and automated execution of the Supertrend Screener.
    """
    
    def __init__(self, factor: float = 3.0, atr_period: int = 10, 
                 log_dir: str = "logs"):
        """
        Initialize the scheduler.
        
        Args:
            factor: Supertrend factor
            atr_period: ATR period
            log_dir: Directory for log files
        """
        self.factor = factor
        self.atr_period = atr_period
        self.log_dir = log_dir
        
        # Create log directory
        os.makedirs(log_dir, exist_ok=True)
        
        # Setup logging
        self._setup_logging()
        self.logger = logging.getLogger(__name__)
        
        # Initialize screener
        self.screener = SupertrendScreener(factor=factor, atr_period=atr_period)
        
        self.logger.info("Screener Scheduler initialized")
    
    def _setup_logging(self):
        """Setup logging configuration for scheduler."""
        log_file = os.path.join(self.log_dir, "scheduler.log")
        
        # Create a separate logger for scheduler
        scheduler_logger = logging.getLogger('scheduler')
        scheduler_logger.setLevel(logging.INFO)
        
        # Create handlers
        file_handler = logging.FileHandler(log_file)
        console_handler = logging.StreamHandler()
        
        # Create formatters and add it to handlers
        log_format = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(log_format)
        console_handler.setFormatter(log_format)
        
        # Add handlers to the logger
        scheduler_logger.addHandler(file_handler)
        scheduler_logger.addHandler(console_handler)
    
    def run_daily_screener(self):
        """Run the daily screener job."""
        try:
            self.logger.info("Starting scheduled daily screener run")
            
            # Check if it's a trading day (Monday to Friday)
            today = datetime.now().weekday()
            if today >= 5:  # Saturday = 5, Sunday = 6
                self.logger.info("Weekend detected, skipping screener run")
                return
            
            # Run the screener
            start_time = datetime.now()
            results = self.screener.run_screener()
            end_time = datetime.now()
            
            # Log completion
            duration = end_time - start_time
            self.logger.info(f"Daily screener completed in {duration}")
            
            # Log summary
            summary = self.screener.get_signal_summary()
            self.logger.info(f"Signal summary: {summary}")
            
        except Exception as e:
            self.logger.error(f"Error in daily screener run: {e}")
    
    def schedule_daily_run(self, time_str: str = "09:15"):
        """
        Schedule daily screener run at specified time.
        
        Args:
            time_str: Time in HH:MM format (24-hour)
        """
        self.logger.info(f"Scheduling daily screener run at {time_str}")
        
        # Schedule for weekdays only
        schedule.every().monday.at(time_str).do(self.run_daily_screener)
        schedule.every().tuesday.at(time_str).do(self.run_daily_screener)
        schedule.every().wednesday.at(time_str).do(self.run_daily_screener)
        schedule.every().thursday.at(time_str).do(self.run_daily_screener)
        schedule.every().friday.at(time_str).do(self.run_daily_screener)
        
        self.logger.info("Daily schedule set successfully")
    
    def schedule_multiple_runs(self, times: list):
        """
        Schedule multiple daily runs.
        
        Args:
            times: List of time strings in HH:MM format
        """
        self.logger.info(f"Scheduling multiple daily runs at: {times}")
        
        for time_str in times:
            self.schedule_daily_run(time_str)
    
    def run_immediately(self):
        """Run the screener immediately."""
        self.logger.info("Running screener immediately")
        self.run_daily_screener()
    
    def start_scheduler(self, check_interval: int = 60):
        """
        Start the scheduler loop.
        
        Args:
            check_interval: Interval in seconds to check for pending jobs
        """
        self.logger.info("Starting scheduler loop")
        self.logger.info(f"Checking for jobs every {check_interval} seconds")
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            self.logger.info("Scheduler stopped by user")
        except Exception as e:
            self.logger.error(f"Scheduler error: {e}")
    
    def get_next_run(self) -> datetime:
        """Get the next scheduled run time."""
        next_run = schedule.next_run()
        if next_run:
            return next_run
        return None
    
    def get_all_jobs(self) -> list:
        """Get all scheduled jobs."""
        return schedule.get_jobs()
    
    def clear_schedule(self):
        """Clear all scheduled jobs."""
        schedule.clear()
        self.logger.info("All scheduled jobs cleared")


def create_cron_job():
    """
    Create a cron job entry for Unix/Linux systems.
    
    Returns:
        String containing the cron job entry
    """
    # Get the current working directory
    import os
    current_dir = os.getcwd()
    python_path = "python3"  # Adjust if needed
    
    cron_entry = f"# Supertrend Screener - Run daily at 09:15 AM (Monday to Friday)\n"
    cron_entry += f"15 9 * * 1-5 cd {current_dir} && {python_path} -c \"from scheduler import ScreenerScheduler; ScreenerScheduler().run_daily_screener()\"\n"
    
    return cron_entry


def main():
    """Main function to run the scheduler."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Supertrend Screener Scheduler')
    parser.add_argument('--time', default='09:15', help='Time to run screener (HH:MM)')
    parser.add_argument('--factor', type=float, default=3.0, help='Supertrend factor')
    parser.add_argument('--atr-period', type=int, default=10, help='ATR period')
    parser.add_argument('--run-now', action='store_true', help='Run screener immediately')
    parser.add_argument('--cron', action='store_true', help='Generate cron job entry')
    
    args = parser.parse_args()
    
    if args.cron:
        print("Cron job entry:")
        print(create_cron_job())
        return
    
    # Create scheduler
    scheduler = ScreenerScheduler(factor=args.factor, atr_period=args.atr_period)
    
    if args.run_now:
        scheduler.run_immediately()
    else:
        # Schedule daily run
        scheduler.schedule_daily_run(args.time)
        
        # Start scheduler loop
        print(f"Scheduler started. Screener will run daily at {args.time}")
        print("Press Ctrl+C to stop")
        scheduler.start_scheduler()


if __name__ == "__main__":
    main() 