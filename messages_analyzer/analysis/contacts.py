"""Contact-based analysis."""

import pandas as pd
from typing import List
from ..models.message import ContactStats


class ContactAnalyzer:
    """Analyze messaging patterns by contact."""
    
    def __init__(self, messages_df: pd.DataFrame):
        """
        Initialize with messages DataFrame.
        
        Args:
            messages_df: DataFrame containing all messages
        """
        self.df = messages_df
        
    def get_top_contacts(self, limit: int = 20) -> List[ContactStats]:
        """
        Get top contacts by message count.
        
        Args:
            limit: Number of top contacts to return
            
        Returns:
            List of ContactStats for top contacts
        """
        if self.df.empty:
            return []
            
        # Group by contact
        contact_groups = self.df.groupby('contact_name').agg({
            'message_id': 'count',
            'is_from_me': lambda x: (x == 1).sum(),
            'date': ['min', 'max']
        }).reset_index()
        
        contact_groups.columns = ['name', 'total', 'sent', 'date_min', 'date_max']
        contact_groups['received'] = contact_groups['total'] - contact_groups['sent']
        
        # Sort by total messages
        contact_groups = contact_groups.sort_values('total', ascending=False).head(limit)
        
        # Calculate response times
        results = []
        for _, row in contact_groups.iterrows():
            avg_response_time = self._calculate_avg_response_time(row['name'])
            
            stats = ContactStats(
                name=row['name'],
                total_messages=int(row['total']),
                sent=int(row['sent']),
                received=int(row['received']),
                first_message=row['date_min'].to_pydatetime(),
                last_message=row['date_max'].to_pydatetime(),
                avg_response_time_minutes=avg_response_time
            )
            results.append(stats)
            
        return results
        
    def _calculate_avg_response_time(self, contact_name: str) -> float:
        """
        Calculate average response time for a contact.
        
        Args:
            contact_name: Name of the contact
            
        Returns:
            Average response time in minutes
        """
        contact_messages = self.df[self.df['contact_name'] == contact_name].sort_values('date')
        
        if len(contact_messages) < 2:
            return 0.0
            
        # Find response pairs (received message followed by sent message)
        response_times = []
        
        for i in range(len(contact_messages) - 1):
            current = contact_messages.iloc[i]
            next_msg = contact_messages.iloc[i + 1]
            
            # If we received a message and then sent one
            if current['is_from_me'] == 0 and next_msg['is_from_me'] == 1:
                time_diff = (next_msg['date'] - current['date']).total_seconds() / 60
                # Only count responses within 24 hours as "response times"
                if 0 < time_diff < 1440:
                    response_times.append(time_diff)
                    
        if not response_times:
            return 0.0
            
        return sum(response_times) / len(response_times)
        
    def get_contact_leaderboard(self) -> pd.DataFrame:
        """
        Get a formatted leaderboard of contacts.
        
        Returns:
            DataFrame with contact rankings
        """
        top_contacts = self.get_top_contacts(limit=50)
        
        if not top_contacts:
            return pd.DataFrame()
            
        data = []
        for rank, contact in enumerate(top_contacts, 1):
            data.append({
                'rank': rank,
                'name': contact.name,
                'total_messages': contact.total_messages,
                'sent': contact.sent,
                'received': contact.received,
                'ratio': contact.response_ratio if contact.response_ratio != float('inf') else 'N/A',
                'avg_response_min': round(contact.avg_response_time_minutes, 1),
            })
            
        return pd.DataFrame(data)

