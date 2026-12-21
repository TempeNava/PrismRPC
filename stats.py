"""Play statistics: one record per game session, kept in stats.json.

Each record is {"k": instance folder, "n": instance name, "s": start, "e": last
time seen running}. The running presence bumps "e" about once a minute, so a
crash or a pulled plug still leaves an accurate length (to within a minute).
Only the newest KEEP records are stored; the session counter keeps counting.
"""
import time
from collections import Counter
from datetime import datetime, timedelta

from settings import _read_json, _write_json, data_dir

KEEP = 2000
LOTR_SECONDS = 686 * 60      # the extended Lord of the Rings trilogy, for the fun line
WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
RANKS = ((0, "Newcomer"), (10, "Regular"), (50, "Veteran"), (100, "Centurion"),
         (250, "Legend"), (500, "Mythic"), (1000, "Eternal"))   # hours played
SESSION_MILESTONES = (10, 25, 50, 100, 250, 500, 1000)
STREAK_MILESTONES = (3, 7, 14, 30, 60, 100, 365)


def _path():
    return data_dir() / "stats.json"


def _ok(r):
    return (isinstance(r, dict) and isinstance(r.get("s"), (int, float))
            and isinstance(r.get("e"), (int, float)))


def read():
    """(records, total session count). Bad data in the file is ignored."""
    data = _read_json(_path())
    rows = data.get("sessions")
    rows = [r for r in rows if _ok(r)] if isinstance(rows, list) else []
    count = data.get("count")
    return rows, (count if isinstance(count, int) and count >= len(rows) else len(rows))


def _write(rows, count):
    _write_json(_path(), {"count": count, "sessions": rows[-KEEP:]})


# shortcut: read-modify-write without a lock, so two games closing in the very
# same instant could drop one minute bump; upgrade if that ever shows up.
def begin(key, name, start):
    """Record a new session. Returns (count, first_session_today)."""
    rows, count = read()
    day = datetime.fromtimestamp(start).date()
    first_today = not any(datetime.fromtimestamp(r["s"]).date() == day for r in rows)
    rows.append({"k": key, "n": name, "s": start, "e": start})
    _write(rows, count + 1)
    return count + 1, first_today


def touch(key, start):
    """Say 'still running now' for the session that began at `start`."""
    rows, count = read()
    for r in reversed(rows):
        if r.get("k") == key and r["s"] == start:
            r["e"] = time.time()
            _write(rows, count)
            return


def _streaks(days, today):
    """(current, best) runs of consecutive days. The current run may end yesterday."""
    best = run = 0
    prev = None
    for d in sorted(days):
        run = run + 1 if prev and d - prev == timedelta(1) else 1
        best, prev = max(best, run), d
    cur, d = 0, (today if today in days else today - timedelta(1))
    while d in days:
        cur, d = cur + 1, d - timedelta(1)
    return cur, best


def summary(rows, count=None, now=None):
    now = now or time.time()
    today = datetime.fromtimestamp(now).date()
    dur = lambda r: max(r["e"] - r["s"], 0)
    days, by_weekday, by_hour, by_instance = set(), [0.0] * 7, Counter(), Counter()
    today_s = week_s = 0.0
    midnight = datetime(today.year, today.month, today.day).timestamp()
    for r in rows:
        start = datetime.fromtimestamp(r["s"])
        d, last = start.date(), min(datetime.fromtimestamp(max(r["e"], r["s"])).date(), today)
        while d <= last:  # a session past midnight counts both days
            days.add(d)
            d += timedelta(1)
        by_weekday[start.weekday()] += dur(r)
        by_hour[start.hour] += 1
        by_instance[r.get("n") or r.get("k") or "?"] += dur(r)
        today_s += max(r["e"] - max(r["s"], midnight), 0)
        week_s += dur(r) if r["s"] >= now - 7 * 86400 else 0
    total = sum(dur(r) for r in rows)
    real = [dur(r) for r in rows if dur(r) >= 60]  # launches that died at once don't drag the average down
    cur, best = _streaks(days, today)
    return {
        "sessions": count or len(rows),
        "total": total,
        "average": sum(real) / len(real) if real else 0,
        "longest": max((dur(r) for r in rows), default=0),
        "today": today_s,
        "week": week_s,
        "streak": cur,
        "best_streak": best,
        "days_played": len(days),
        "first": datetime.fromtimestamp(min(r["s"] for r in rows)).date() if rows else None,
        "by_weekday": by_weekday,
        "usual_hour": by_hour.most_common(1)[0][0] if by_hour else None,
        "by_instance": by_instance.most_common(),
    }


def milestone(number, streak, first_today):
    """A cheer for round session numbers and streaks, or ''."""
    notes = []
    if number in SESSION_MILESTONES:
        notes.append(f"Session #{number}!")
    if first_today and streak in STREAK_MILESTONES:
        notes.append(f"{streak}-day streak!")
    return " ".join(notes)


def rank(seconds):
    return [name for hours, name in RANKS if seconds >= hours * 3600][-1]


def fmt(seconds):
    minutes = round(seconds / 60)
    return f"{minutes // 60} h {minutes % 60:02d} min" if minutes >= 60 else f"{minutes} min"


def _bar(value, top, width=10):
    full = round(width * value / top) if top else 0
    return "█" * full + "░" * (width - full)


def render(sm):
    """The report as lines of text (the Stats tab and --stats show this)."""
    if not sm["first"]:
        return ["No sessions recorded yet. Launch a game and come back!"]
    days = sm["total"] / 86400
    top = max(sm["by_weekday"])
    busiest = WEEKDAYS[sm["by_weekday"].index(top)]
    lines = [
        f"Since {sm['first']}",
        f"  Sessions     {sm['sessions']}",
        f"  Play time    {fmt(sm['total'])}",
        f"               = {days:.2f} days = {sm['total'] / LOTR_SECONDS:.1f} extended LOTR trilogies",
        f"  Average      {fmt(sm['average'])}   Longest {fmt(sm['longest'])}",
        f"  Today        {fmt(sm['today'])}",
        f"  Last 7 days  {fmt(sm['week'])}",
        f"  Days played  {sm['days_played']}   Streak {sm['streak']} (best {sm['best_streak']})",
        f"  Busiest day  {busiest}   Usual start {sm['usual_hour']:02d}:00",
        "",
        "By weekday",
    ]
    lines += [f"  {n} {_bar(v, top)} {fmt(v):>10}" for n, v in zip(WEEKDAYS, sm["by_weekday"])]
    lines += ["", "By instance"]
    for i, (name, secs) in enumerate(sm["by_instance"][:5], 1):
        share = 100 * secs / sm["total"] if sm["total"] else 0
        lines.append(f"  {i}. {name[:24]:<24} {share:3.0f}%  {fmt(secs):>10}")
    return lines


def text():
    rows, count = read()
    return "\n".join(render(summary(rows, count)))
