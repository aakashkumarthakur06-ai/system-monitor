#!/usr/bin/env python3
"""System Monitor - Real-time terminal system monitoring dashboard."""
import time
import os
import sys
import threading
import subprocess
import platform
from datetime import datetime

def clear():
    os.system('clear' if os.name != 'nt' else 'cls')

def read_file(path):
    try:
        with open(path) as f:
            return f.read().strip()
    except:
        return None

def get_cpu_usage():
    """Read CPU usage from /proc/stat."""
    try:
        line1 = read_file("/proc/stat")
        if not line1:
            return 0
        vals1 = list(map(int, line1.split('\n')[0].split()[1:]))
        time.sleep(0.1)
        line2 = read_file("/proc/stat")
        vals2 = list(map(int, line2.split('\n')[0].split()[1:]))
        idle1, idle2 = vals1[3], vals2[3]
        total1, total2 = sum(vals1), sum(vals2)
        return 100 * (1 - (idle2 - idle1) / (total2 - total1))
    except:
        return 0

def get_memory():
    """Read memory from /proc/meminfo."""
    try:
        data = {}
        for line in read_file("/proc/meminfo").split('\n'):
            parts = line.split()
            if len(parts) >= 2:
                data[parts[0].rstrip(':')] = int(parts[1])
        total = data.get('MemTotal', 0)
        free = data.get('MemFree', 0)
        buffers = data.get('Buffers', 0)
        cached = data.get('Cached', 0)
        available = data.get('MemAvailable', free + buffers + cached)
        used = total - available
        return total * 1024, used * 1024, available * 1024
    except:
        return 0, 0, 0

def get_disk():
    """Get disk usage."""
    try:
        st = os.statvfs('/')
        total = st.f_blocks * st.f_frsize
        free = st.f_bavail * st.f_frsize
        used = total - free
        return total, used, free
    except:
        return 0, 0, 0

def get_load():
    try:
        return os.getloadavg()
    except:
        return (0, 0, 0)

def get_uptime():
    try:
        uptime_s = float(read_file("/proc/uptime").split()[0])
        h, rem = divmod(int(uptime_s), 3600)
        m, s = divmod(rem, 60)
        return f"{h}h {m}m {s}s"
    except:
        return "unknown"

def get_top_processes():
    try:
        result = subprocess.run(
            ["ps", "aux", "--sort=-%cpu"],
            capture_output=True, text=True, timeout=5
        )
        lines = result.stdout.strip().split('\n')
        procs = []
        for line in lines[1:11]:
            parts = line.split(None, 10)
            if len(parts) >= 11:
                procs.append({
                    "user": parts[0][:8],
                    "pid": parts[1],
                    "cpu": parts[2],
                    "mem": parts[3],
                    "cmd": parts[10][:35]
                })
        return procs
    except:
        return []

def format_bytes(b):
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if b < 1024: return f"{b:.1f} {unit}"
        b /= 1024
    return f"{b:.1f} PB"

def bar(pct, width=30):
    filled = int(pct / 100 * width)
    color = '\033[92m' if pct < 60 else '\033[93m' if pct < 85 else '\033[91m'
    reset = '\033[0m'
    return f"{color}{'█'*filled}{'░'*(width-filled)}{reset} {pct:5.1f}%"

def render(interval=2, iterations=None):
    count = 0
    while True:
        cpu = get_cpu_usage()
        mem_total, mem_used, mem_avail = get_memory()
        disk_total, disk_used, disk_free = get_disk()
        load = get_load()
        uptime = get_uptime()
        procs = get_top_processes()

        mem_pct = mem_used/max(mem_total,1)*100
        disk_pct = disk_used/max(disk_total,1)*100

        clear()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"\033[1m{'─'*65}\033[0m")
        print(f"  🖥️  SYSTEM MONITOR  │  {now}  │  Uptime: {uptime}")
        print(f"{'─'*65}")

        print(f"\n  CPU Usage")
        print(f"  {bar(cpu)}")
        print(f"  Load avg: {load[0]:.2f} {load[1]:.2f} {load[2]:.2f}  |  Cores: {os.cpu_count()}")

        print(f"\n  Memory")
        print(f"  {bar(mem_pct)}")
        print(f"  Used: {format_bytes(mem_used)}  │  Free: {format_bytes(mem_avail)}  │  Total: {format_bytes(mem_total)}")

        print(f"\n  Disk  (/)")
        print(f"  {bar(disk_pct)}")
        print(f"  Used: {format_bytes(disk_used)}  │  Free: {format_bytes(disk_free)}  │  Total: {format_bytes(disk_total)}")

        if procs:
            print(f"\n  Top Processes")
            print(f"  {'PID':>7} {'CPU%':>5} {'MEM%':>5}  {'Command'}")
            print(f"  {'─'*55}")
            for p in procs[:8]:
                print(f"  {p['pid']:>7} {p['cpu']:>5} {p['mem']:>5}  {p['cmd']}")

        print(f"\n\033[2m  Refreshing every {interval}s. Press Ctrl+C to exit.\033[0m")
        print(f"{'─'*65}")

        count += 1
        if iterations and count >= iterations:
            break
        time.sleep(interval)

if __name__ == "__main__":
    interval = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    iterations = int(sys.argv[2]) if len(sys.argv) > 2 else None
    try:
        render(interval, iterations)
    except KeyboardInterrupt:
        print("\n\nMonitor stopped.")
