"""Basic statistics calculations."""

import pandas as pd
from typing import Dict, Any


class BasicStats:
    """Calculate basic message statistics."""
    
    def __init__(self, messages_df: pd.DataFrame):
        """
        Initialize with messages DataFrame.
        
        Args:
            messages_df: DataFrame containing all messages
        """
        self.df = messages_df
        
    def get_total_messages(self) -> int:
        """Get total number of messages."""
        return len(self.df)
        
    def get_sent_received_counts(self) -> Dict[str, int]:
        """
        Get counts of sent vs received messages.
        
        Returns:
            Dict with 'sent' and 'received' counts
        """
        sent = len(self.df[self.df['is_from_me'] == 1])
        received = len(self.df[self.df['is_from_me'] == 0])
        return {'sent': sent, 'received': received}
        
    def get_unique_contacts(self) -> int:
        """Get number of unique contacts."""
        return self.df['contact_name'].nunique()
        
    def get_date_range(self) -> Dict[str, pd.Timestamp]:
        """
        Get the date range of messages.
        
        Returns:
            Dict with 'start' and 'end' dates
        """
        if self.df.empty:
            return {'start': pd.Timestamp.now(), 'end': pd.Timestamp.now()}
            
        return {
            'start': self.df['date'].min(),
            'end': self.df['date'].max()
        }
        
    def get_messages_per_day(self) -> float:
        """Calculate average messages per day."""
        date_range = self.get_date_range()
        days = (date_range['end'] - date_range['start']).days
        if days == 0:
            return 0
        return len(self.df) / days
        
    def get_daily_counts(self) -> pd.DataFrame:
        """
        Get message counts by date.
        
        Returns:
            DataFrame with date, total, sent, received columns
        """
        if self.df.empty:
            return pd.DataFrame(columns=['date', 'total', 'sent', 'received'])
            
        daily = self.df.groupby(self.df['date'].dt.date).agg({
            'message_id': 'count',
            'is_from_me': lambda x: (x == 1).sum()
        }).reset_index()
        
        daily.columns = ['date', 'total', 'sent']
        daily['received'] = daily['total'] - daily['sent']
        daily['date'] = pd.to_datetime(daily['date'])
        
        return daily.sort_values('date')
        
    def get_group_chat_stats(self) -> Dict[str, int]:
        """
        Get group chat statistics.
        
        Returns:
            Dict with group chat counts
        """
        if 'is_group_chat' not in self.df.columns:
            return {'total': 0, 'messages': 0}
            
        group_messages = self.df[self.df['is_group_chat'] == 1]
        return {
            'total': group_messages['chat_identifier'].nunique() if not group_messages.empty else 0,
            'messages': len(group_messages)
        }

