#!/usr/bin/env bash
# Hourly update, run by cron on the machine that holds the Claude Code login.
# Fetches sources, writes meeting summaries, rebuilds dist/, commits new data.
set -u
export PATH="$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin"
cd "$(dirname "$0")/.."

exec 9>/tmp/pomo-digest.lock
flock -n 9 || { echo "$(date -Is) previous run still going; skipping"; exit 0; }

echo "== $(date -Is)"
.venv/bin/python -m digest run
status=$?

# Weekly email. The Buttondown key lives outside the repo; without it nothing is sent.
[ -r "$HOME/.config/pomo-digest.env" ] && { set -a; . "$HOME/.config/pomo-digest.env"; set +a; }
.venv/bin/python -m digest newsletter || echo "newsletter failed; will retry next run"

git add data
if ! git diff --cached --quiet; then
    git commit -q -m "Update data" && echo "committed data"
fi
# Pushing is best-effort: the site is built locally, GitHub is the backup.
git push -q 2>/dev/null && echo "pushed" || echo "push skipped or failed"
exit $status
