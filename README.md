# System Monitor

A real-time terminal system monitoring dashboard:
- CPU usage with color-coded progress bar (green/yellow/red)
- Load averages (1m, 5m, 15m)
- Memory usage (used/free/total)
- Disk usage for root partition
- Top 8 processes by CPU usage
- Auto-refresh every N seconds

## Usage
```bash
# Default (refresh every 2s)
python3 monitor.py

# Custom interval (5 seconds)
python3 monitor.py 5

# Run for N iterations then exit
python3 monitor.py 2 10
```

## Requirements
- Python 3.6+
- Linux/macOS
- No external dependencies
