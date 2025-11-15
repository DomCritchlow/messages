"""Data models for analysis results."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Any


@dataclass
class ContactStats:
    """Statistics for a single contact."""
    name: str
    total_messages: int
    sent: int
    received: int
    first_message: datetime
    last_message: datetime
    avg_response_time_minutes: float = 0.0
    
    @property
    def response_ratio(self) -> float:
        """Calculate sent/received ratio."""
        if self.received == 0:
            return float('inf')
        return self.sent / self.received
        

@dataclass
class TemporalStats:
    """Temporal analysis statistics."""
    messages_by_hour: Dict[int, int] = field(default_factory=dict)
    messages_by_day_of_week: Dict[str, int] = field(default_factory=dict)
    messages_by_month: Dict[str, int] = field(default_factory=dict)
    peak_hour: int = 0
    peak_day: str = ""
    busiest_date: str = ""
    busiest_date_count: int = 0
    longest_streak_days: int = 0
    current_streak_days: int = 0


@dataclass
class AnalysisResult:
    """Complete analysis results."""
    # Overall stats
    total_messages: int
    total_sent: int
    total_received: int
    total_contacts: int
    total_group_chats: int
    date_range_start: datetime
    date_range_end: datetime
    
    # Contact analysis
    top_contacts: List[ContactStats]
    all_contacts: List[ContactStats]
    
    # Temporal analysis
    temporal_stats: TemporalStats
    
    # Daily data for charts
    daily_data: List[Dict[str, Any]]
    hourly_heatmap_data: List[Dict[str, Any]]
    
    # Group chats
    group_chat_stats: List[Dict[str, Any]]
    
    # Averages
    avg_messages_per_day: float
    avg_messages_per_contact: float
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for template rendering."""
        return {
            'total_messages': self.total_messages,
            'total_sent': self.total_sent,
            'total_received': self.total_received,
            'total_contacts': self.total_contacts,
            'total_group_chats': self.total_group_chats,
            'date_range_start': self.date_range_start.strftime('%Y-%m-%d'),
            'date_range_end': self.date_range_end.strftime('%Y-%m-%d'),
            'avg_messages_per_day': round(self.avg_messages_per_day, 1),
            'avg_messages_per_contact': round(self.avg_messages_per_contact, 1),
            'top_contacts': [
                {
                    'name': c.name,
                    'total': c.total_messages,
                    'sent': c.sent,
                    'received': c.received,
                    'ratio': round(c.response_ratio, 2) if c.response_ratio != float('inf') else 'N/A',
                    'avg_response_time': round(c.avg_response_time_minutes, 1),
                }
                for c in self.top_contacts
            ],
            'temporal_stats': {
                'peak_hour': self.temporal_stats.peak_hour,
                'peak_day': self.temporal_stats.peak_day,
                'busiest_date': self.temporal_stats.busiest_date,
                'busiest_date_count': self.temporal_stats.busiest_date_count,
                'longest_streak': self.temporal_stats.longest_streak_days,
                'current_streak': self.temporal_stats.current_streak_days,
            },
            'daily_data': self.daily_data,
            'hourly_heatmap_data': self.hourly_heatmap_data,
            'group_chat_stats': self.group_chat_stats,
        }

