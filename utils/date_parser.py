"""
Smart date parsing for natural language inputs
"""

from datetime import datetime, timedelta
from dateutil import parser as dateutil_parser
from dateutil.relativedelta import relativedelta
import re

from config import DAYS_OF_WEEK


class DateParser:
    """Parse natural language dates to datetime objects"""
    
    @staticmethod
    def parse_date(date_str: str, reference_date: datetime = None) -> datetime:
        """
        Parse a date string in natural language format
        
        Args:
            date_str: Date string (e.g., "today", "tomorrow", "Friday", "12th of January")
            reference_date: Reference date for calculations (default: today)
            
        Returns:
            datetime object
        """
        if reference_date is None:
            reference_date = datetime.now()
        
        date_str = date_str.lower().strip()
        
        # Simple keywords
        if date_str == "today":
            return reference_date
        elif date_str == "tomorrow":
            return reference_date + timedelta(days=1)
        elif date_str == "yesterday":
            return reference_date - timedelta(days=1)
        
        # Day of week
        for i, day in enumerate(DAYS_OF_WEEK):
            if date_str == day:
                days_ahead = i - reference_date.weekday()
                if days_ahead <= 0:  # Target day already happened this week
                    days_ahead += 7
                return reference_date + timedelta(days=days_ahead)
        
        # Parse specific dates like "12th of January" or "January 12"
        try:
            # Try parsing with dateutil
            parsed = dateutil_parser.parse(date_str, fuzzy=True)
            # If year not specified, use current year
            if parsed.year == 1900:
                parsed = parsed.replace(year=reference_date.year)
            return parsed
        except:
            pass
        
        # Pattern: "Xth/st/nd/rd of Month"
        match = re.search(r'(\d{1,2})(?:st|nd|rd|th)?(?:\s+of\s+)?(\w+)', date_str)
        if match:
            day = int(match.group(1))
            month_str = match.group(2)
            try:
                parsed = dateutil_parser.parse(f"{day} {month_str}")
                parsed = parsed.replace(year=reference_date.year)
                return parsed
            except:
                pass
        
        # Fallback: return reference date
        return reference_date
    
    @staticmethod
    def parse_day_of_forecast(day_str: str, reference_date: datetime = None) -> int:
        """
        Parse a day string to index in weather forecast (0-6)
        
        Args:
            day_str: Day string (e.g., "today", "tomorrow", "Friday")
            reference_date: Reference date (default: today)
            
        Returns:
            Index in forecast (0=today, 1=tomorrow, ..., 6=6 days from now)
        """
        if reference_date is None:
            reference_date = datetime.now()
        
        day_str = day_str.lower().strip()
        
        # Simple keywords
        if day_str == "today":
            return 0
        elif day_str == "tomorrow":
            return 1
        elif day_str == "yesterday":
            return -1
        
        # Day of week
        target_date = DateParser.parse_date(day_str, reference_date)
        days_diff = (target_date.date() - reference_date.date()).days
        
        # Ensure it's within 7 days
        if -1 <= days_diff <= 6:
            return days_diff
        
        return 0  # Fallback to today
    
    @staticmethod
    def format_date_for_display(date_obj: datetime) -> str:
        """Format a datetime object for display"""
        return date_obj.strftime("%A, %B %d, %Y")
