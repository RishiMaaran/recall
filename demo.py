#!/usr/bin/env python3
"""Try recall without omp: writes a few made-up sessions to a temporary home
folder and runs recall there.

    python3 demo.py --recent 3
    python3 demo.py nginx timeout
"""
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

# days ago, id, folder, title, then (who, text) in order; a tool is (name, command)
SESSIONS = [
    (1, "7c1e02", "api", "Fix 504s behind nginx", [
        ("user", "uploads over 60 seconds die with a 504, can you find out why"),
        ("bash", "grep -rn proxy_read_timeout /etc/nginx"),
        ("assistant", "nginx gives up first: proxy_read_timeout is still the default 60s. "
                      "I set it to 300s for /upload only, so a stuck request elsewhere still fails fast.")]),
    (4, "3b90aa", "api", "Auth refactor", [
        ("user", "move the session check out of every route and into one middleware"),
        ("edit", "src/middleware/session.ts"),
        ("assistant", "All 14 routes now go through requireSession. The webhook route is excluded "
                      "because it checks a signature instead.")]),
    (9, "e4417d", "shop", "Slow orders page", [
        ("user", "the orders page takes 4 seconds, postgres looks busy"),
        ("bash", "psql -c 'explain analyze select * from orders where user_id = 7'"),
        ("assistant", "Postgres was scanning the whole table. An index on orders(user_id, created_at) "
                      "takes the query from 3.8 s to 12 ms.")]),
    (16, "a05f63", "dotfiles", "Backup timer", [
        ("user", "run the backup every night even if the laptop was asleep"),
        ("write", "~/.config/systemd/user/backup.timer"),
        ("assistant", "Added a systemd timer with Persistent=true, so a missed run happens at the next boot.")]),
]


def write(home):
    for days, sid, folder, title, turns in SESSIONS:
        start = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)
        rows = [{"type": "session", "cwd": f"/home/you/{folder}"}, {"type": "title", "title": title}]
        for who, text in turns:
            if who in ("user", "assistant"):
                msg = {"role": who, "content": [{"type": "text", "text": text}]}
            else:
                key = "command" if who == "bash" else "path"
                msg = {"role": "assistant", "content": [{"type": "toolCall", "name": who, "arguments": {key: text}}]}
            rows.append({"type": "message", "message": msg})
        out = home / ".omp/agent/sessions" / folder / f"{start:%Y%m%d}_{sid}.jsonl"
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w") as f:
            for i, row in enumerate(rows):
                row["timestamp"] = (start + dt.timedelta(minutes=2 * i)).isoformat()
                f.write(json.dumps(row) + "\n")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        write(Path(tmp))
        env = {k: v for k, v in os.environ.items() if k not in ("XDG_DATA_HOME", "RECALL_DB")}
        cmd = [sys.executable, str(Path(__file__).with_name("recall")), *(sys.argv[1:] or ["--recent"])]
        sys.exit(subprocess.run(cmd, env={**env, "HOME": tmp}).returncode)
