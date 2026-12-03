#!/usr/bin/env python3
"""Log per-program disk reads/writes.  Usage: ssdwatch.py run | report [days]"""
import datetime, glob, os, sqlite3, sys, time

DB = "/var/lib/ssdwatch/io.db"
INTERVAL = 10  # seconds


def sample():
    for d in glob.glob("/proc/[0-9]*"):
        try:
            with open(d + "/stat") as f:
                stat = f.read()
            with open(d + "/io") as f:
                io = dict(line.split(": ") for line in f.read().splitlines())
            with open(d + "/comm") as f:
                name = f.read().strip()
        except OSError:
            continue  # process exited or access denied
        fields = stat.rsplit(")", 1)[1].split()
        ppid, start = "/proc/" + fields[1], fields[19]
        yield (d, start), name, ppid, int(io["read_bytes"]), int(io["write_bytes"])


def run():
    db = sqlite3.connect(DB)
    db.execute("CREATE TABLE IF NOT EXISTS io(day TEXT, name TEXT, r INT, w INT,"
               " PRIMARY KEY(day, name))")
    last = {k: (p, r, w) for k, _, p, r, w in sample()}  # baseline
    while True:
        time.sleep(INTERVAL)
        day = datetime.date.today().isoformat()
        procs = list(sample())
        now = {k: (p, r, w) for k, _, p, r, w in procs}
        # Linux adds an exited child's totals to its parent: subtract what
        # was already logged for the child so it isn't counted twice.
        alive = {k[0]: k for k in now}
        parents = {k[0]: v[0] for k, v in last.items()}
        credit = {}
        for k, (p, r, w) in last.items():
            if k in now:
                continue
            while p not in alive and p in parents:
                p = parents.pop(p)
            if p in alive:
                cr, cw = credit.get(alive[p], (0, 0))
                credit[alive[p]] = (cr + r, cw + w)
        for k, name, _, r, w in procs:
            _, old_r, old_w = last.get(k, (None, 0, 0))  # new: count everything
            cr, cw = credit.get(k, (0, 0))
            dr, dw = max(r - old_r - cr, 0), max(w - old_w - cw, 0)
            if dr or dw:
                db.execute("INSERT INTO io VALUES(?,?,?,?) ON CONFLICT(day,name)"
                           " DO UPDATE SET r=r+excluded.r, w=w+excluded.w",
                           (day, name, dr, dw))
        db.commit()
        last = now


def report(days):
    since = (datetime.date.today() - datetime.timedelta(days=days - 1)).isoformat()
    db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    rows = db.execute("SELECT name, SUM(r), SUM(w) FROM io WHERE day>=?"
                      " GROUP BY name ORDER BY SUM(w) DESC LIMIT 20", (since,))
    print(f"Top writers, last {days} day(s)\n{'program':<18}{'written MiB':>13}{'read MiB':>12}")
    for name, r, w in rows:
        print(f"{name:<18}{w / 2**20:>13.1f}{r / 2**20:>12.1f}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["run"]:
        run()
    elif sys.argv[1:2] == ["report"]:
        report(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
    else:
        sys.exit(__doc__)
