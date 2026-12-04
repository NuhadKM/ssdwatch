# ssdwatch
Logs per-program disk reads and writes on Linux and reports daily totals.

## Install
    sudo install -m755 ssdwatch.py /usr/local/bin/ssdwatch.py
    sudo install -m644 ssdwatch.service /etc/systemd/system/
    sudo systemctl daemon-reload
    sudo systemctl enable --now ssdwatch

## Usage
Reporting:
    `ssdwatch report                   # today, sorted by writes
    ssdwatch report 7 -s read         # 7 days, sorted by reads
    ssdwatch report -s total -n 0     # all programs
    ssdwatch report -s name -r        # reverse name order
    ssdwatch report -g unit              # group by systemd unit
    ssdwatch report 7 --json`
Configuration:
    `sudo ssdwatch config --flush 120 --keep-days 180     # 0 = keep forever
    sudo ssdwatch config --alert 15GiB --exclude 'pacman,kworker*'
    ssdwatch config                      # show settings`
Database reset:
    `sudo ssdwatch reset                  # asks before deleting all history`
## Limitations
- I/O of short-lived processes may be credited to a parent process.
- Too low of an interval is not ideal unless debugging. 
- Report might be delayed by upto 1 minute due to buffering (flush). 
- There might be miscalculations in rare cases.
- Counts all block devices and groups by process name.
