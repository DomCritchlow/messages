# Changelog

All notable changes to Messages Analyzer will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned
- Text analysis features (sentiment, word frequency, emoji usage)
- Export to CSV/JSON
- Attachment analysis
- Group chat participant breakdowns

## [0.1.0] - 2025-01-15

### Added
- Initial release
- **Phase 1 Features:**
  - Total messages sent/received statistics
  - Contact leaderboard with top 20 contacts
  - Messages per day/week/month analysis
  - Group chat vs individual message breakdown
  - Response time analysis per contact
- **Phase 2 Features:**
  - Activity heatmaps (hour × day)
  - Conversation length pattern analysis
  - Peak messaging time detection
  - Message streak tracking (longest and current)
  - Busiest date/day/hour identification
- **Report Generation:**
  - Beautiful HTML reports with modern UI
  - 6 interactive Plotly charts
  - Responsive design with purple gradient theme
  - Self-contained output (single HTML file)
- **CLI Interface:**
  - Date range filtering (--days, --start-date, --end-date)
  - Custom output paths
  - Automatic browser opening
  - Helpful error messages
- **Database Layer:**
  - Safe, read-only access to Messages DB
  - Temporary copy mechanism
  - Full Disk Access permission handling
- **Documentation:**
  - Comprehensive README
  - Quick Start guide
  - Detailed usage documentation
  - Complete architecture documentation
  - Publishing guide

### Technical Details
- Built with Python 3.8+
- Dependencies: pandas, click, plotly, jinja2
- Supports macOS Catalina (10.15) and later
- Modular architecture with clean separation of concerns

### Known Limitations
- macOS only (requires Messages.app database)
- Requires Full Disk Access permission
- Phase 3 text analysis features not yet implemented
- No attachment analysis yet

