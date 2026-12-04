# ssdwatch
Logs per-program disk reads and writes on Linux and reports daily totals.

## Install
    sudo install -m755 ssdwatch.py /usr/local/bin/ssdwatch.py
    sudo install -m644 ssdwatch.service /etc/systemd/system/
    sudo systemctl daemon-reload
    sudo systemctl enable --now ssdwatch

## Usage
ssdwatch                                    # today's report
ssdwatch status
ssdwatch history librewolf 14               # per day, default 7 days
ssdwatch report --since 2026-12-01 --until 2026-12-04
sudo ssdwatch config --interval 5s --flush 500ms
sudo ssdwatch config --exclude-add pacman
sudo ssdwatch config --exclude-remove pacman
## Limitations
- I/O of short-lived processes may be credited to a parent process.
- Too low of an interval is not ideal unless debugging. 
- Report might be delayed by upto 1 minute due to buffering (flush). 
- There might be miscalculations in rare cases.
- Counts all block devices and groups by process name.
