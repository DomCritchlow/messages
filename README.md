# Messages Analyzer

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![macOS](https://img.shields.io/badge/macOS-10.15+-purple.svg)](https://www.apple.com/macos/)

A Python-based tool for analyzing your Mac Messages history. Generates beautiful HTML reports with statistics, leaderboards, and temporal analysis.

![Messages Analyzer Demo](https://via.placeholder.com/800x400/6366f1/ffffff?text=Interactive+HTML+Report+Preview)

> **Note:** Replace the placeholder image above with an actual screenshot of your report!

## Features

### Phase 1 - Basic Statistics
- Total messages sent/received
- Most messaged contacts (leaderboard)
- Messages per day/week/month
- Group chat vs individual stats
- Response time analysis

### Phase 2 - Temporal Analysis
- Activity heatmaps (day/hour)
- Conversation length patterns
- Peak messaging times
- Message streak tracking

## Installation

### From GitHub

```bash
pip install git+https://github.com/yourusername/messages-analyzer.git
```

### From Source

```bash
git clone https://github.com/yourusername/messages-analyzer.git
cd messages-analyzer
pip install -e .
```

## Requirements

- macOS (tested on Catalina and later)
- Python 3.8+
- Full Disk Access permission for Terminal/IDE

## Granting Full Disk Access

1. Open System Preferences → Security & Privacy → Privacy
2. Select "Full Disk Access" from the left panel
3. Click the lock to make changes
4. Add your Terminal app or Python interpreter

## Quick Start

See [QUICKSTART.md](QUICKSTART.md) for detailed setup instructions.

```bash
# Analyze last 30 days
messages-analyze --days 30

# Analyze all messages
messages-analyze

# Specify output location
messages-analyze --output ~/Desktop/report.html
```

### All Options

```bash
messages-analyze [OPTIONS]

Options:
  -o, --output PATH          Output path for HTML report
  -d, --days INTEGER         Analyze messages from last N days
  --start-date YYYY-MM-DD    Start date for analysis
  --end-date YYYY-MM-DD      End date for analysis
  --no-browser               Don't open browser automatically
  --db-path PATH             Custom Messages database path
  --help                     Show this message and exit
```

## Output

The tool generates a single HTML file with:
- Interactive charts and visualizations
- Contact leaderboards
- Temporal heatmaps
- Detailed statistics
- Embedded CSS/JS (no external dependencies)

The report automatically opens in your default browser.

## Privacy

- All analysis is performed locally
- No data is sent to external servers
- Messages database is accessed read-only
- A temporary copy is used for analysis

## Architecture

```
messages_analyzer/
├── db/              # Database connection and queries
├── analysis/        # Statistics and analysis engines
├── reports/         # HTML generation and templates
├── models/          # Data models
└── cli.py          # Command-line interface
```

## License

MIT

