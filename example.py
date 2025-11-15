#!/usr/bin/env python3
"""
Example script showing how to use Messages Analyzer as a Python library.

This demonstrates the programmatic API for custom analysis workflows.
"""

from datetime import datetime, timedelta
from pathlib import Path

from messages_analyzer.db import MessagesDB, MessageQueries
from messages_analyzer.analysis import BasicStats, ContactAnalyzer, TemporalAnalyzer
from messages_analyzer.reports import ReportGenerator
from messages_analyzer.models.message import AnalysisResult


def main():
    """Run a custom analysis workflow."""
    
    print("📱 Messages Analyzer - Python API Example")
    print("=" * 50)
    
    # Define date range (last 90 days)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=90)
    
    print(f"\n📅 Analyzing messages from {start_date.date()} to {end_date.date()}")
    
    # Connect to Messages database
    print("\n🔌 Connecting to database...")
    with MessagesDB() as db:
        queries = MessageQueries(db.get_connection())
        
        # Load messages
        print("📊 Loading messages...")
        messages_df = queries.get_all_messages(start_date, end_date)
        
        if messages_df.empty:
            print("❌ No messages found!")
            return
            
        print(f"✓ Loaded {len(messages_df):,} messages")
        
        # Basic Statistics
        print("\n📈 Computing basic statistics...")
        stats = BasicStats(messages_df)
        
        total = stats.get_total_messages()
        sent_received = stats.get_sent_received_counts()
        contacts = stats.get_unique_contacts()
        avg_per_day = stats.get_messages_per_day()
        
        print(f"  • Total messages: {total:,}")
        print(f"  • Sent: {sent_received['sent']:,}")
        print(f"  • Received: {sent_received['received']:,}")
        print(f"  • Unique contacts: {contacts}")
        print(f"  • Average per day: {avg_per_day:.1f}")
        
        # Contact Analysis
        print("\n👥 Analyzing contacts...")
        contact_analyzer = ContactAnalyzer(messages_df)
        top_contacts = contact_analyzer.get_top_contacts(limit=10)
        
        print(f"  Top 5 contacts:")
        for i, contact in enumerate(top_contacts[:5], 1):
            print(f"    {i}. {contact.name}: {contact.total_messages:,} messages")
            print(f"       Sent: {contact.sent}, Received: {contact.received}")
            print(f"       Avg response time: {contact.avg_response_time_minutes:.1f} min")
        
        # Temporal Analysis
        print("\n⏰ Analyzing temporal patterns...")
        temporal_analyzer = TemporalAnalyzer(messages_df)
        temporal_stats = temporal_analyzer.analyze()
        
        print(f"  • Peak hour: {temporal_stats.peak_hour:02d}:00")
        print(f"  • Peak day: {temporal_stats.peak_day}")
        print(f"  • Busiest date: {temporal_stats.busiest_date} ({temporal_stats.busiest_date_count} messages)")
        print(f"  • Longest streak: {temporal_stats.longest_streak_days} days")
        print(f"  • Current streak: {temporal_stats.current_streak_days} days")
        
        # Messages by hour
        print(f"\n  Messages by hour:")
        for hour in sorted(temporal_stats.messages_by_hour.keys())[:5]:
            count = temporal_stats.messages_by_hour[hour]
            print(f"    {hour:02d}:00 - {count:,} messages")
        
        # Conversation lengths
        print(f"\n  Conversation length distribution:")
        conv_lengths = temporal_analyzer.get_conversation_length_distribution()
        for bucket, count in conv_lengths.items():
            print(f"    {bucket} messages: {count} conversations")
        
        # Generate full report
        print("\n📝 Generating HTML report...")
        
        daily_counts = stats.get_daily_counts()
        daily_data = [
            {
                'date': row['date'].strftime('%Y-%m-%d'),
                'total': int(row['total']),
                'sent': int(row['sent']),
                'received': int(row['received'])
            }
            for _, row in daily_counts.iterrows()
        ]
        
        hourly_heatmap = temporal_analyzer.get_hourly_heatmap_data()
        group_stats = stats.get_group_chat_stats()
        date_range = stats.get_date_range()
        
        result = AnalysisResult(
            total_messages=total,
            total_sent=sent_received['sent'],
            total_received=sent_received['received'],
            total_contacts=contacts,
            total_group_chats=group_stats['total'],
            date_range_start=date_range['start'].to_pydatetime(),
            date_range_end=date_range['end'].to_pydatetime(),
            top_contacts=top_contacts,
            all_contacts=top_contacts,
            temporal_stats=temporal_stats,
            daily_data=daily_data,
            hourly_heatmap_data=hourly_heatmap,
            group_chat_stats=[],
            avg_messages_per_day=avg_per_day,
            avg_messages_per_contact=total / contacts if contacts > 0 else 0
        )
        
        # Generate HTML report
        output_path = Path.home() / "messages_example_report.html"
        generator = ReportGenerator()
        output_path = generator.generate(result, output_path)
        
        print(f"✨ Report saved to: {output_path}")
        print(f"   Size: {output_path.stat().st_size / 1024:.1f} KB")
        
        print("\n✅ Analysis complete!")
        print(f"\nOpen the report: file://{output_path.absolute()}")


if __name__ == '__main__':
    main()

