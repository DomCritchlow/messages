"""Command-line interface for Messages Analyzer."""

import click
import sys
import webbrowser
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional

from .db import MessagesDB, MessageQueries
from .analysis import BasicStats, ContactAnalyzer, TemporalAnalyzer
from .reports import ReportGenerator
from .models.message import AnalysisResult


@click.command()
@click.option(
    '--output', '-o',
    type=click.Path(),
    default=None,
    help='Output path for HTML report (default: ~/messages_report_YYYY-MM-DD.html)'
)
@click.option(
    '--days', '-d',
    type=int,
    default=None,
    help='Analyze messages from the last N days'
)
@click.option(
    '--start-date',
    type=click.DateTime(formats=['%Y-%m-%d']),
    default=None,
    help='Start date for analysis (YYYY-MM-DD)'
)
@click.option(
    '--end-date',
    type=click.DateTime(formats=['%Y-%m-%d']),
    default=None,
    help='End date for analysis (YYYY-MM-DD)'
)
@click.option(
    '--no-browser',
    is_flag=True,
    help='Do not open browser automatically'
)
@click.option(
    '--db-path',
    type=click.Path(exists=True),
    default=None,
    help='Path to Messages database (default: ~/Library/Messages/chat.db)'
)
def main(
    output: Optional[str],
    days: Optional[int],
    start_date: Optional[datetime],
    end_date: Optional[datetime],
    no_browser: bool,
    db_path: Optional[str]
):
    """
    Analyze your Mac Messages history and generate a beautiful HTML report.
    
    This tool reads your Messages database, performs statistical analysis,
    and generates an interactive HTML dashboard with charts and insights.
    """
    click.echo("📱 Messages Analyzer")
    click.echo("=" * 50)
    
    # Determine date range
    if days:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        click.echo(f"📅 Analyzing last {days} days")
    elif start_date or end_date:
        start_str = start_date.strftime('%Y-%m-%d') if start_date else 'beginning'
        end_str = end_date.strftime('%Y-%m-%d') if end_date else 'now'
        click.echo(f"📅 Analyzing from {start_str} to {end_str}")
    else:
        click.echo("📅 Analyzing all messages")
    
    # Determine output path
    if output:
        output_path = Path(output)
    else:
        timestamp = datetime.now().strftime('%Y-%m-%d')
        output_path = Path.home() / f"messages_report_{timestamp}.html"
    
    try:
        # Connect to database
        click.echo("\n🔌 Connecting to Messages database...")
        db_path_obj = Path(db_path) if db_path else None
        
        with MessagesDB(db_path_obj) as db:
            queries = MessageQueries(db.get_connection())
            
            # Load messages
            click.echo("📊 Loading messages...")
            messages_df = queries.get_all_messages(start_date, end_date)
            
            if messages_df.empty:
                click.echo("❌ No messages found in the specified date range.", err=True)
                sys.exit(1)
                
            click.echo(f"✓ Loaded {len(messages_df):,} messages")
            
            # Run analyses
            click.echo("\n🔍 Performing analysis...")
            
            # Basic stats
            basic_stats = BasicStats(messages_df)
            total_messages = basic_stats.get_total_messages()
            sent_received = basic_stats.get_sent_received_counts()
            unique_contacts = basic_stats.get_unique_contacts()
            date_range = basic_stats.get_date_range()
            avg_per_day = basic_stats.get_messages_per_day()
            daily_counts = basic_stats.get_daily_counts()
            group_stats = basic_stats.get_group_chat_stats()
            
            click.echo(f"  • Total messages: {total_messages:,}")
            click.echo(f"  • Sent: {sent_received['sent']:,}, Received: {sent_received['received']:,}")
            click.echo(f"  • Unique contacts: {unique_contacts}")
            
            # Contact analysis
            click.echo("\n👥 Analyzing contacts...")
            contact_analyzer = ContactAnalyzer(messages_df)
            top_contacts = contact_analyzer.get_top_contacts(limit=50)
            click.echo(f"  • Top contact: {top_contacts[0].name if top_contacts else 'N/A'}")
            
            # Temporal analysis
            click.echo("\n⏰ Analyzing temporal patterns...")
            temporal_analyzer = TemporalAnalyzer(messages_df)
            temporal_stats = temporal_analyzer.analyze()
            hourly_heatmap = temporal_analyzer.get_hourly_heatmap_data()
            
            click.echo(f"  • Peak hour: {temporal_stats.peak_hour:02d}:00")
            click.echo(f"  • Peak day: {temporal_stats.peak_day}")
            click.echo(f"  • Longest streak: {temporal_stats.longest_streak_days} days")
            
            # Prepare daily data for charts
            daily_data = []
            for _, row in daily_counts.iterrows():
                daily_data.append({
                    'date': row['date'].strftime('%Y-%m-%d'),
                    'total': int(row['total']),
                    'sent': int(row['sent']),
                    'received': int(row['received'])
                })
            
            # Group chat stats
            group_chat_data = []
            if group_stats['total'] > 0:
                click.echo(f"  • Group chats: {group_stats['total']}")
            
            # Create analysis result
            result = AnalysisResult(
                total_messages=total_messages,
                total_sent=sent_received['sent'],
                total_received=sent_received['received'],
                total_contacts=unique_contacts,
                total_group_chats=group_stats['total'],
                date_range_start=date_range['start'].to_pydatetime(),
                date_range_end=date_range['end'].to_pydatetime(),
                top_contacts=top_contacts,
                all_contacts=top_contacts,
                temporal_stats=temporal_stats,
                daily_data=daily_data,
                hourly_heatmap_data=hourly_heatmap,
                group_chat_stats=group_chat_data,
                avg_messages_per_day=avg_per_day,
                avg_messages_per_contact=total_messages / unique_contacts if unique_contacts > 0 else 0
            )
            
            # Generate report
            click.echo("\n📝 Generating HTML report...")
            generator = ReportGenerator()
            output_path = generator.generate(result, output_path)
            
            click.echo(f"\n✨ Report generated: {output_path}")
            click.echo(f"   Size: {output_path.stat().st_size / 1024:.1f} KB")
            
            # Open in browser
            if not no_browser:
                click.echo("\n🌐 Opening report in browser...")
                webbrowser.open(f"file://{output_path.absolute()}")
            
            click.echo("\n✅ Analysis complete!")
            
    except FileNotFoundError as e:
        click.echo(f"\n❌ Error: {e}", err=True)
        click.echo("\n💡 The Messages database was not found at the expected location.", err=True)
        click.echo("   Make sure you're running this on a Mac with Messages history.", err=True)
        sys.exit(1)
        
    except PermissionError as e:
        click.echo(f"\n❌ Error: {e}", err=True)
        click.echo("\n💡 This tool needs Full Disk Access to read Messages.", err=True)
        click.echo("\n   To grant access:", err=True)
        click.echo("   1. Open System Preferences → Security & Privacy → Privacy", err=True)
        click.echo("   2. Select 'Full Disk Access' from the left sidebar", err=True)
        click.echo("   3. Click the lock icon and authenticate", err=True)
        click.echo("   4. Click '+' and add your Terminal app or Python interpreter", err=True)
        click.echo("   5. Restart Terminal and try again", err=True)
        sys.exit(1)
        
    except Exception as e:
        click.echo(f"\n❌ Unexpected error: {e}", err=True)
        click.echo(f"\n   {type(e).__name__}: {str(e)}", err=True)
        sys.exit(1)


if __name__ == '__main__':
    main()

