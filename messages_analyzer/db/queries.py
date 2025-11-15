"""SQL queries for Messages database."""

import sqlite3
from typing import List, Dict, Any, Optional
from datetime import datetime
import pandas as pd


class MessageQueries:
    """Handles all SQL queries against the Messages database."""
    
    def __init__(self, db_connection: sqlite3.Connection):
        """
        Initialize query handler.
        
        Args:
            db_connection: Active SQLite connection to Messages database
        """
        self.conn = db_connection
        
    def get_all_messages(
        self, 
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> pd.DataFrame:
        """
        Retrieve all messages with contact information.
        
        Args:
            start_date: Filter messages after this date
            end_date: Filter messages before this date
            
        Returns:
            DataFrame with columns: message_id, text, date, is_from_me, 
                                   handle_id, contact_name, is_group_chat
        """
        # Mac timestamps are in seconds since 2001-01-01
        mac_epoch = datetime(2001, 1, 1)
        
        query = """
        SELECT 
            m.ROWID as message_id,
            m.text,
            m.date,
            m.is_from_me,
            m.handle_id,
            h.id as handle_id_str,
            c.display_name as chat_name,
            c.chat_identifier,
            CASE WHEN c.style = 43 THEN 1 ELSE 0 END as is_group_chat
        FROM message m
        LEFT JOIN handle h ON m.handle_id = h.ROWID
        LEFT JOIN chat_message_join cmj ON m.ROWID = cmj.message_id
        LEFT JOIN chat c ON cmj.chat_id = c.ROWID
        WHERE m.date IS NOT NULL
        """
        
        params = []
        
        if start_date:
            # Convert to Mac timestamp (nanoseconds since 2001-01-01)
            start_timestamp = (start_date - mac_epoch).total_seconds() * 1_000_000_000
            query += " AND m.date >= ?"
            params.append(start_timestamp)
            
        if end_date:
            end_timestamp = (end_date - mac_epoch).total_seconds() * 1_000_000_000
            query += " AND m.date <= ?"
            params.append(end_timestamp)
            
        query += " ORDER BY m.date"
        
        df = pd.read_sql_query(query, self.conn, params=params)
        
        # Convert Mac timestamps to datetime
        if not df.empty:
            df['date'] = pd.to_datetime(df['date'] / 1_000_000_000, unit='s', origin=mac_epoch)
            
            # Clean up contact names
            df['contact_name'] = df.apply(self._determine_contact_name, axis=1)
            
        return df
        
    def get_contact_summary(self) -> pd.DataFrame:
        """
        Get summary statistics for each contact.
        
        Returns:
            DataFrame with contact statistics
        """
        query = """
        SELECT 
            h.id as contact,
            COUNT(*) as total_messages,
            SUM(CASE WHEN m.is_from_me = 1 THEN 1 ELSE 0 END) as sent,
            SUM(CASE WHEN m.is_from_me = 0 THEN 1 ELSE 0 END) as received,
            MIN(m.date) as first_message,
            MAX(m.date) as last_message
        FROM message m
        JOIN handle h ON m.handle_id = h.ROWID
        WHERE m.date IS NOT NULL
        GROUP BY h.id
        ORDER BY total_messages DESC
        """
        
        df = pd.read_sql_query(query, self.conn)
        
        # Convert timestamps
        if not df.empty:
            mac_epoch = datetime(2001, 1, 1)
            df['first_message'] = pd.to_datetime(df['first_message'] / 1_000_000_000, unit='s', origin=mac_epoch)
            df['last_message'] = pd.to_datetime(df['last_message'] / 1_000_000_000, unit='s', origin=mac_epoch)
            
        return df
        
    def get_group_chats(self) -> pd.DataFrame:
        """
        Get all group chats with statistics.
        
        Returns:
            DataFrame with group chat information
        """
        query = """
        SELECT 
            c.chat_identifier,
            c.display_name,
            COUNT(m.ROWID) as message_count,
            COUNT(DISTINCT m.handle_id) as participant_count,
            MIN(m.date) as first_message,
            MAX(m.date) as last_message
        FROM chat c
        JOIN chat_message_join cmj ON c.ROWID = cmj.chat_id
        JOIN message m ON cmj.message_id = m.ROWID
        WHERE c.style = 43  -- Group chat
        AND m.date IS NOT NULL
        GROUP BY c.ROWID
        ORDER BY message_count DESC
        """
        
        df = pd.read_sql_query(query, self.conn)
        
        if not df.empty:
            mac_epoch = datetime(2001, 1, 1)
            df['first_message'] = pd.to_datetime(df['first_message'] / 1_000_000_000, unit='s', origin=mac_epoch)
            df['last_message'] = pd.to_datetime(df['last_message'] / 1_000_000_000, unit='s', origin=mac_epoch)
            
        return df
        
    def get_daily_counts(self) -> pd.DataFrame:
        """
        Get message counts by date.
        
        Returns:
            DataFrame with daily message counts
        """
        query = """
        SELECT 
            DATE(m.date / 1000000000 + strftime('%s', '2001-01-01'), 'unixepoch') as date,
            COUNT(*) as message_count,
            SUM(CASE WHEN m.is_from_me = 1 THEN 1 ELSE 0 END) as sent,
            SUM(CASE WHEN m.is_from_me = 0 THEN 1 ELSE 0 END) as received
        FROM message m
        WHERE m.date IS NOT NULL
        GROUP BY date
        ORDER BY date
        """
        
        df = pd.read_sql_query(query, self.conn)
        if not df.empty:
            df['date'] = pd.to_datetime(df['date'])
        return df
        
    @staticmethod
    def _determine_contact_name(row) -> str:
        """
        Determine the display name for a contact.
        
        Args:
            row: DataFrame row with contact information
            
        Returns:
            str: Display name for the contact
        """
        if pd.notna(row.get('chat_name')):
            return row['chat_name']
        elif pd.notna(row.get('handle_id_str')):
            return row['handle_id_str']
        elif pd.notna(row.get('chat_identifier')):
            return row['chat_identifier']
        else:
            return "Unknown"

