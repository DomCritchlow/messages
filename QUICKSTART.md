# Quick Start Guide

Get up and running with Messages Analyzer in 5 minutes!

## Step 1: Install Dependencies

```bash
cd /Users/dominicseton/Code/OpenAI/messages
pip install -e .
```

## Step 2: Grant Full Disk Access

**This is required for the tool to access your Messages database.**

1. Open **System Preferences** (or **System Settings** on newer macOS)
2. Go to **Security & Privacy** → **Privacy** → **Full Disk Access**
3. Click the 🔒 lock icon and authenticate
4. Click **+** and add **Terminal** (in `/Applications/Utilities/Terminal.app`)
5. **Restart Terminal**

## Step 3: Run Your First Analysis

```bash
messages-analyze
```

That's it! The tool will:
- ✨ Analyze your entire Messages history
- 📊 Generate beautiful charts and statistics
- 🌐 Open the report in your browser automatically

## What You Get

The HTML report includes:

- **📈 Overview Stats**: Total messages, contacts, averages
- **📅 Timeline Chart**: Your messaging activity over time
- **🕐 Activity Patterns**: Hourly/daily heatmaps
- **🏆 Contact Leaderboard**: Your top 20 most messaged contacts
- **💬 Response Analytics**: Average response times
- **📊 Interactive Charts**: All powered by Plotly

## Quick Examples

### Last 30 days only
```bash
messages-analyze --days 30
```

### Specific year
```bash
messages-analyze --start-date 2023-01-01 --end-date 2023-12-31
```

### Custom output location
```bash
messages-analyze --output ~/Desktop/my_report.html
```

## Troubleshooting

### ❌ "Permission denied"
→ Make sure you granted Full Disk Access and **restarted Terminal**

### ❌ "Database not found"
→ Verify the file exists: `ls ~/Library/Messages/chat.db`

### ❌ "No messages found"
→ Try without date filters: `messages-analyze`

## Need More Help?

- See [USAGE.md](USAGE.md) for detailed documentation
- See [README.md](README.md) for architecture details

## Architecture Overview

```
messages_analyzer/
├── cli.py              # Command-line interface
├── db/                 # Database layer
│   ├── connection.py   # Connects to Messages DB
│   └── queries.py      # SQL queries
├── analysis/           # Analysis engines
│   ├── stats.py        # Basic statistics
│   ├── contacts.py     # Contact analysis
│   └── temporal.py     # Time-based patterns
├── reports/            # Report generation
│   ├── generator.py    # Creates HTML
│   └── templates/      # Jinja2 templates
└── models/             # Data models
    └── message.py      # Result structures
```

## Privacy Note

🔒 **All analysis runs locally on your Mac**
- No data is sent to external servers
- Database is accessed read-only
- Safe and secure

⚠️ **The HTML report contains your message data**
- Be careful when sharing reports
- They include contact names and message counts

