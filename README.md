# ssdwatch
Logs per-program disk reads and writes on Linux and reports daily totals.

## Install
    sudo install -m755 ssdwatch.py /usr/local/bin/ssdwatch.py
    sudo install -m644 ssdwatch.service /etc/systemd/system/
    sudo systemctl daemon-reload
    sudo systemctl enable --now ssdwatch

## Usage
    ssdwatch.py report      # today
    ssdwatch.py report 7    # last 7 days

## Limitations
- I/O of short-lived processes may be credited to a parent process.
- If a parent exits before its child within one interval, totals can be misattributed or double counted.
- Counts all block devices and groups by process name.
