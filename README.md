# SSDwatch

A small Linux logger that shows which programs read from and write to your disks, with daily history. The command is `ssdwatch`.

> Early software. Developed for Arch Linux and still being tested.

## Features

- Daily read and write totals per program or systemd unit
- Sorting, date ranges, per-program history and JSON output
- Whole-drive totals for comparison
- Desktop alerts with custom limits and exclusions
- Configurable sampling, saving and history retention

## Requirements

- Linux with `/proc` and systemd
- Python 3
- `libnotify` and a notification daemon (alerts only)

## Install

    sudo install -m755 ssdwatch /usr/local/bin/ssdwatch
    sudo install -m644 ssdwatch.service /etc/systemd/system/
    sudo systemctl daemon-reload
    sudo systemctl enable --now ssdwatch

Optional desktop alerts:

    sudo install -Dm644 ssdwatch-notify.service /etc/systemd/user/ssdwatch-notify.service
    systemctl --user daemon-reload
    systemctl --user enable --now ssdwatch-notify

## Usage

    ssdwatch                          # today's report
    ssdwatch report 7 -s total        # last 7 days, sorted by total
    ssdwatch report -g unit -n 0      # all systemd units
    ssdwatch report --since 2026-12-01 --until 2026-12-04
    ssdwatch report --json
    ssdwatch history librewolf 14     # per day (default: 7 days)
    ssdwatch status
    sudo ssdwatch reset               # delete all history

Sort with `-s write|read|total|name`; reverse with `-r`.

## Configuration

`ssdwatch config` shows settings. Use `sudo` to change them:

    sudo ssdwatch config --interval 5s --flush 2m
    sudo ssdwatch config --alert 15GiB
    sudo ssdwatch config --exclude-add pacman

| Option | Default | Meaning |
|---|---|---|
| `--interval` | `10s` | sampling interval, minimum 100ms |
| `--flush` | `60s` | time between database saves |
| `--keep-days` | `365` | history retention, `0` keeps everything |
| `--alert` | `0` (off) | limit per program name |
| `--alert-days` | `1` | calendar days added up for alerts |
| `--alert-on` | `write` | `write`, `read` or `total` |
| `--exclude` | empty | replace the exclusion list (comma separated, wildcards allowed) |
| `--exclude-add`, `--exclude-remove` | | change one exclusion |

Settings are stored in `/etc/ssdwatch.conf`, data in `/var/lib/ssdwatch/io.db`.

## How it works

The service samples `/proc/<pid>/io`, records the growth since the previous sample, and stores daily totals in SQLite. Drive totals come from `/sys/block`, and unit totals use cgroup `io.stat` where available.

## Limitations

- Figures are estimates. I/O of short-lived processes may be credited to a parent or other ancestor.
- A day is a calendar day in system local time.
- Reports and alerts lag by up to the flush time (plus one interval).
- Unsaved data is lost on a crash or power failure.
- Program totals and drive totals will not match exactly.
- Activity while the service is not running is not recorded.

## Uninstall

    systemctl --user disable --now ssdwatch-notify
    sudo systemctl disable --now ssdwatch
    sudo rm -f /usr/local/bin/ssdwatch /etc/systemd/system/ssdwatch.service /etc/systemd/user/ssdwatch-notify.service
    sudo systemctl daemon-reload
    systemctl --user daemon-reload

To also delete settings and history:

    sudo rm -rf /etc/ssdwatch.conf /var/lib/ssdwatch
    rm -f ~/.local/state/ssdwatch-alerts.json

## License

Copyright (C) 2026 Nuhad Kamal Mozumder ([NuhadKM](https://github.com/NuhadKM))

ssdwatch is free software, licensed under the GNU General Public License,
version 3 or later. See [LICENSE](LICENSE).
