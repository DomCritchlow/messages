"""Temporal analysis of messaging patterns."""

import pandas as pd
from typing import Dict, List, Any
from ..models.message import TemporalStats


class TemporalAnalyzer:
    """Analyze temporal patterns in messages."""
    
    def __init__(self, messages_df: pd.DataFrame):
        """
        Initialize with messages DataFrame.
        
        Args:
            messages_df: DataFrame containing all messages
        """
        self.df = messages_df
        
    def analyze(self) -> TemporalStats:
        """
        Perform complete temporal analysis.
        
        Returns:
            TemporalStats with all temporal metrics
        """
        stats = TemporalStats()
        
        if self.df.empty:
            return stats
            
        # Messages by hour
        stats.messages_by_hour = self._messages_by_hour()
        stats.peak_hour = max(stats.messages_by_hour, key=stats.messages_by_hour.get, default=0)
        
        # Messages by day of week
        stats.messages_by_day_of_week = self._messages_by_day_of_week()
        stats.peak_day = max(
            stats.messages_by_day_of_week, 
            key=stats.messages_by_day_of_week.get, 
            default=""
        )
        
        # Messages by month
        stats.messages_by_month = self._messages_by_month()
        
        # Busiest date
        busiest = self._busiest_date()
        stats.busiest_date = busiest['date']
        stats.busiest_date_count = busiest['count']
        
        # Streaks
        streaks = self._calculate_streaks()
        stats.longest_streak_days = streaks['longest']
        stats.current_streak_days = streaks['current']
        
        return stats
        
    def _messages_by_hour(self) -> Dict[int, int]:
        """Get message counts by hour of day (0-23)."""
        if self.df.empty:
            return {}
            
        hourly = self.df.groupby(self.df['date'].dt.hour).size()
        return hourly.to_dict()
        
    def _messages_by_day_of_week(self) -> Dict[str, int]:
        """Get message counts by day of week."""
        if self.df.empty:
            return {}
            
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        daily = self.df.groupby(self.df['date'].dt.dayofweek).size()
        
        return {days[i]: int(daily.get(i, 0)) for i in range(7)}
        
    def _messages_by_month(self) -> Dict[str, int]:
        """Get message counts by month."""
        if self.df.empty:
            return {}
            
        monthly = self.df.groupby(self.df['date'].dt.to_period('M')).size()
        return {str(k): int(v) for k, v in monthly.items()}
        
    def _busiest_date(self) -> Dict[str, Any]:
        """Find the busiest date."""
        if self.df.empty:
            return {'date': '', 'count': 0}
            
        daily = self.df.groupby(self.df['date'].dt.date).size()
        busiest_idx = daily.idxmax()
        
        return {
            'date': busiest_idx.strftime('%Y-%m-%d'),
            'count': int(daily.max())
        }
        
    def _calculate_streaks(self) -> Dict[str, int]:
        """
        Calculate messaging streaks.
        
        Returns:
            Dict with 'longest' and 'current' streak in days
        """
        if self.df.empty:
            return {'longest': 0, 'current': 0}
            
        # Get unique dates with messages
        dates = sorted(self.df['date'].dt.date.unique())
        
        if not len(dates):
            return {'longest': 0, 'current': 0}
            
        longest_streak = 1
        current_streak = 1
        temp_streak = 1
        
        for i in range(1, len(dates)):
            days_diff = (dates[i] - dates[i-1]).days
            
            if days_diff == 1:
                temp_streak += 1
                longest_streak = max(longest_streak, temp_streak)
            else:
                temp_streak = 1
                
        # Calculate current streak (from most recent date)
        today = pd.Timestamp.now().date()
        last_date = dates[-1]
        days_since = (today - last_date).days
        
        if days_since <= 1:
            # Still active, count backwards
            for i in range(len(dates) - 1, 0, -1):
                if (dates[i] - dates[i-1]).days == 1:
                    current_streak += 1
                else:
                    break
        else:
            current_streak = 0
            
        return {'longest': longest_streak, 'current': current_streak}
        
    def get_hourly_heatmap_data(self) -> List[Dict[str, Any]]:
        """
        Get data for hour x day heatmap.
        
        Returns:
            List of dicts with day, hour, count
        """
        if self.df.empty:
            return []
            
        # Create hour and day columns
        df_with_time = self.df.copy()
        df_with_time['hour'] = df_with_time['date'].dt.hour
        df_with_time['day'] = df_with_time['date'].dt.dayofweek
        
        # Group by day and hour
        heatmap = df_with_time.groupby(['day', 'hour']).size().reset_index(name='count')
        
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        result = []
        for _, row in heatmap.iterrows():
            result.append({
                'day': days[int(row['day'])],
                'day_num': int(row['day']),
                'hour': int(row['hour']),
                'count': int(row['count'])
            })
            
        return result
        
    def get_conversation_length_distribution(self) -> Dict[str, int]:
        """
        Analyze conversation length patterns.
        
        Returns:
            Dict with conversation length buckets
        """
        if self.df.empty:
            return {}
            
        # Define a conversation as messages within 30 minutes of each other
        df_sorted = self.df.sort_values('date')
        df_sorted['time_diff'] = df_sorted['date'].diff().dt.total_seconds() / 60
        
        # Start new conversation if gap > 30 minutes
        df_sorted['new_conversation'] = df_sorted['time_diff'] > 30
        df_sorted['conversation_id'] = df_sorted['new_conversation'].cumsum()
        
        # Count messages per conversation
        conv_lengths = df_sorted.groupby('conversation_id').size()
        
        # Bucket the lengths
        buckets = {
            '1-5': 0,
            '6-10': 0,
            '11-20': 0,
            '21-50': 0,
            '51-100': 0,
            '100+': 0
        }
        
        for length in conv_lengths:
            if length <= 5:
                buckets['1-5'] += 1
            elif length <= 10:
                buckets['6-10'] += 1
            elif length <= 20:
                buckets['11-20'] += 1
            elif length <= 50:
                buckets['21-50'] += 1
            elif length <= 100:
                buckets['51-100'] += 1
            else:
                buckets['100+'] += 1
                
        return buckets

