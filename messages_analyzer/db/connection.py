"""Handle connection to Mac Messages database."""

import sqlite3
import shutil
import tempfile
from pathlib import Path
from typing import Optional
import os


class MessagesDB:
    """Manages connection to the Mac Messages database."""
    
    DEFAULT_DB_PATH = Path.home() / "Library" / "Messages" / "chat.db"
    
    def __init__(self, db_path: Optional[Path] = None):
        """
        Initialize database connection.
        
        Args:
            db_path: Path to Messages database. Defaults to standard Mac location.
        """
        self.original_db_path = db_path or self.DEFAULT_DB_PATH
        self.temp_db_path: Optional[Path] = None
        self.connection: Optional[sqlite3.Connection] = None
        
    def __enter__(self):
        """Context manager entry - create temp copy and connect."""
        self.connect()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - cleanup."""
        self.close()
        
    def connect(self) -> sqlite3.Connection:
        """
        Create a temporary copy of the database and connect to it.
        
        Returns:
            sqlite3.Connection: Database connection
            
        Raises:
            FileNotFoundError: If Messages database doesn't exist
            PermissionError: If lacking Full Disk Access
        """
        if not self.original_db_path.exists():
            raise FileNotFoundError(
                f"Messages database not found at {self.original_db_path}\n"
                f"Expected location: ~/Library/Messages/chat.db"
            )
            
        try:
            # Create temporary copy to avoid locking the main database
            temp_dir = tempfile.mkdtemp()
            self.temp_db_path = Path(temp_dir) / "chat.db"
            shutil.copy2(self.original_db_path, self.temp_db_path)
            
            # Connect to temp database
            self.connection = sqlite3.connect(str(self.temp_db_path))
            self.connection.row_factory = sqlite3.Row
            
            return self.connection
            
        except PermissionError as e:
            raise PermissionError(
                f"Permission denied accessing Messages database.\n"
                f"Please grant Full Disk Access:\n"
                f"1. System Preferences → Security & Privacy → Privacy\n"
                f"2. Select 'Full Disk Access'\n"
                f"3. Add your Terminal or Python interpreter\n"
                f"Original error: {e}"
            )
            
    def close(self):
        """Close connection and cleanup temporary files."""
        if self.connection:
            self.connection.close()
            self.connection = None
            
        if self.temp_db_path and self.temp_db_path.exists():
            try:
                self.temp_db_path.unlink()
                self.temp_db_path.parent.rmdir()
            except Exception:
                pass  # Best effort cleanup
                
    def get_connection(self) -> sqlite3.Connection:
        """
        Get the current database connection.
        
        Returns:
            sqlite3.Connection: Active database connection
            
        Raises:
            RuntimeError: If not connected
        """
        if not self.connection:
            raise RuntimeError("Not connected to database. Call connect() first.")
        return self.connection
        
    def execute(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        """
        Execute a SQL query.
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            sqlite3.Cursor: Query cursor
        """
        conn = self.get_connection()
        return conn.execute(query, params)
        
    def get_schema_version(self) -> int:
        """
        Detect the Messages database schema version.
        
        Returns:
            int: Schema version (approximate macOS version)
        """
        cursor = self.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
        tables = {row[0] for row in cursor.fetchall()}
        
        # Heuristic: newer versions have more tables/features
        if "message_attachment_join" in tables:
            return 13  # macOS Ventura+
        elif "chat_message_join" in tables:
            return 12  # macOS Monterey+
        else:
            return 11  # Older versions

