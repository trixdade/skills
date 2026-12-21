"""Local readers. No sign-in, remote calls or archive extraction."""

import csv
import io
import re
import math
import zipfile
import itertools
import collections
import xml.etree.ElementTree as ET
from contextlib import contextmanager
from datetime import datetime as DT, date, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

FIELDS = "date time sport minutes km source status waves volume_kg gain_m note".split()
STATUSES = {"include", "estimate", "review", "duplicate", "exclude"}
ALIASES = {
    "Бег": "run|running|trailrun|trailrunning|virtualrun|бег|пробежка",
    "Ходьба": "walk|walking|ходьба",
    "Хайкинг": "hike|hiking|хайк|поход|хайкинг",
    "Силовая": "strength|strengthtraining|traditionalstrengthtraining|functionalstrengthtraining|weighttraining|weightlifting|силовая|силовые",
    "Велосипед": "ride|cycling|virtualride|mountainbikeride|gravelride|bike|велосипед|велоспорт|велозаезд",
    "Плавание": "swimming|swim|плавание",
    "Дайвинг": "underwaterdiving|dive|diving|дайвинг",
    "Сёрфинг": "surf|surfing|surfingsports|серфинг|сёрфинг",
    "Падел": "padel|падел",
    "Теннис": "tennis|теннис",
    "Настольный теннис": "tabletennis|настольныйтеннис",
    "Йога": "yoga|йога",
    "Сноуборд": "snowboarding|snowboard|сноуборд",
    "Лыжи": "ski|skiing|nordicski|crosscountryskiing|лыжи",
    "Горные лыжи": "alpineski|downhillskiing|горныелыжи",
    "Бокс": "boxing|бокс",
    "Гольф": "golf|гольф",
    "Футбол": "soccer|футбол",
    "Скалолазание": "rockclimbing|climbing|скалолазание",
    "Гребля": "rowing|row|гребля",
    "Пилатес": "pilates|пилатес",
    "Бадминтон": "badminton|бадминтон",
    "Зал": "gym|зал",
    "Другое": "other|другое|workout|тренировка|unknown|прочее",
}


def key(s):
    return re.sub(r"[\s_\-]+", "", s.casefold())


MAP = {key(k): s for s, aliases in ALIASES.items() for k in aliases.split("|")}


def sport(s):
    s = s.strip().removeprefix("HKWorkoutActivityType")
    return MAP.get(key(s), s)


def number(x):
    if x in ("", None):
        return None
    v = float(str(x).replace("\xa0", "").replace(" ", "").replace(",", "."))
    if not math.isfinite(v) or v < 0:
        raise ValueError("Expected a finite non-negative number")
    return v


def duration(s):
    if not s:
        return None
    s = s.strip()
    if ":" in s:
        a = s.split(":")
        if len(a) != 3:
            raise ValueError("Use HH:MM:SS")
        return int(a[0]) * 60 + int(a[1]) + float(a[2]) / 60
    if any(c.isalpha() for c in s):
        parts = re.findall(r"(\d+(?:\.\d+)?)\s*([hmsчмс])", s.lower())
        if not parts or re.sub(r"(\d+(?:\.\d+)?)\s*([hmsчмс])", "", s.lower()).strip():
            raise ValueError("Unknown duration format")
        return sum(
            float(n) * {"h": 60, "m": 1, "s": 1 / 60, "ч": 60, "м": 1, "с": 1 / 60}[u] for n, u in parts
        )
    return number(s)


def tz_for(s):
    if not s:
        return None
    if s == "UTC":
        return timezone.utc
    if re.fullmatch(r"[+-]\d\d:\d\d", s):
        return timezone((1 if s[0] == "+" else -1) * timedelta(hours=int(s[1:3]), minutes=int(s[4:])))
    return ZoneInfo(s)


def instant(s):
    try:
        return DT.fromisoformat(s.strip().replace("Z", "+00:00"))
    except ValueError:
        pass
    for fmt in (
        "%b %d, %Y, %I:%M:%S %p",
        "%b %d, %Y, %H:%M:%S",
        "%d %b %Y, %H:%M:%S",
        "%d.%m.%Y %H:%M:%S",
        "%Y-%m-%d %H:%M:%S %z",
    ):
        try:
            return DT.strptime(s.strip(), fmt)
        except ValueError:
            pass
    raise ValueError("Unrecognized date. Convert to ISO 8601.")


def iso(d):
    return d.strftime("%Y-%m-%d")


def event(start, kind, source, **kw):
    return dict(date=iso(start), time=start.strftime("%H:%M:%S"), sport=sport(kind), source=source, **kw)


@contextmanager
def stream(path, name):
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            candidates = [
                i
                for i in z.infolist()
                if Path(i.filename).name.lower() == name and "__MACOSX" not in i.filename
            ]
            if len(candidates) != 1:
                raise ValueError("Need exactly one " + name + " inside this zip")
            with z.open(candidates[0]) as fd:
                yield fd
    else:
        with open(path, "rb") as fd:
            yield fd


def rows(path, member="activities.csv"):
    with stream(path, member) as buf, io.TextIOWrapper(buf, encoding="utf-8-sig", newline="") as f:
        first = f.readline()
        delim = max(",;\t", key=first.count)
        rd = csv.reader(itertools.chain([first], f), delimiter=delim)
        fields = [s.strip() for s in next(rd)]
        if len(fields) < 2:
            raise ValueError("CSV needs a header and comma, semicolon or tab separator")
        for values in rd:
            if not any(v.strip() for v in values):
                continue
            if len(values) != len(fields):
                raise ValueError(f"CSV line {rd.line_num} has the wrong column count")
            yield fields, [v.strip() for v in values]


def apple(path):
    with stream(path, "export.xml") as f:
        events = ET.iterparse(f, events=("start", "end"))
        _, root = next(events)
        depth = 0
        for ev, el in events:
            if ev == "start":
                depth += 1
                continue
            if el.tag == "Workout":
                a = el.attrib
                st = instant(a["startDate"])
                mins = number(a.get("duration"))
                if mins is not None:
                    mins *= {"min": 1, "s": 1 / 60, "hr": 60, "h": 60}[a["durationUnit"]]
                elif a.get("endDate"):
                    mins = (instant(a["endDate"]) - st).total_seconds() / 60
                unit = a.get("totalDistanceUnit")
                km = number(a.get("totalDistance"))
                if not km:
                    for stat in el.findall("WorkoutStatistics"):
                        if stat.get("type", "").startswith(
                            "HKQuantityTypeIdentifierDistance"
                        ) and stat.get("sum"):
                            km = number(stat.get("sum"))
                            unit = stat.get("unit")
                            break
                if km:
                    km *= {"km": 1, "mi": 1.609344, "m": 0.001, "yd": 0.0009144, "ft": 0.0003048}[unit]
                label = next(
                    (
                        s
                        for s in ["Strava", "Strong", "Dawn Patrol", "Pacero", "Garmin", "Watch"]
                        if s.lower() in a.get("sourceName", "").lower()
                    ),
                    "",
                )
                yield event(
                    st,
                    a["workoutActivityType"],
                    "Health" + ("/" + label if label else ""),
                    minutes=mins,
                    km=km or None,
                )
            if depth == 1:
                root.clear()
            depth -= 1


def strava(path, zone):
    for fields, vals in rows(path):
        m = dict(zip(fields, vals))
        d = instant(m["Activity Date"])
        if d.tzinfo is None:
            d = d.replace(tzinfo=timezone.utc)
        d = d.astimezone(zone)
        ds = [number(v) for f, v in zip(fields, vals) if f == "Distance"]
        km = number(m.get("Distance (km)"))
        if km is None and len(ds) > 1 and ds[-1] is not None:
            km = ds[-1] / 1000
        if km is None and m.get("Distance (m)"):
            km = number(m["Distance (m)"]) / 1000
        if km is None and any(ds):
            raise ValueError("Ambiguous Strava distance. Name the column Distance (m) or Distance (km).")
        sec = next(
            (v for f, v in zip(fields, vals) if f == "Moving Time" and v and v != "0"),
            m.get("Elapsed Time", ""),
        )
        minutes = duration(sec)
        if minutes is not None and ":" not in sec:
            minutes /= 60
        yield event(
            d,
            m["Activity Type"],
            "Strava",
            minutes=minutes,
            km=km or None,
            gain_m=m.get("Elevation Gain", ""),
        )


def strong(path, weight):
    groups = {}
    for fields, vals in rows(path, "strong.csv"):
        m = {key(k): v for k, v in zip(fields, vals)}
        d = instant(m["date"])
        k = (d, m.get("workoutname", ""))
        if k not in groups:
            groups[k] = event(d, "Силовая", "Strong", minutes=duration(m.get("duration")), volume_kg=None)
        amount = m.get("weight(kg)", m.get("weight", ""))
        unit = "kg" if "weight(kg)" in m else weight
        if m.get("weight(lbs)"):
            amount, unit = m["weight(lbs)"], "lb"
        if unit and amount and m.get("reps"):
            load = number(amount) * number(m["reps"]) * (0.45359237 if unit == "lb" else 1)
            groups[k]["volume_kg"] = (groups[k]["volume_kg"] or 0) + load
    yield from groups.values()


def canonical(path):
    for keys, values in rows(path, "workouts.csv"):
        m = dict(zip(keys, values))
        if len(keys) != len(m):
            raise ValueError("Duplicate normalized CSV header")
        if not {"date", "sport"} <= set(keys):
            raise ValueError("Normalized CSV needs date,sport")
        if set(keys) - set(FIELDS):
            raise ValueError("Unknown columns: " + ", ".join(set(keys) - set(FIELDS)))
        yield m


def check(raw, year, until):
    ev = {k: raw.get(k) for k in FIELDS}
    d = ev["date"] or ""
    partial = len(d) == 7
    dt = date.fromisoformat(d + "-01" if partial else d)
    if dt.year != year or dt > until:
        return None
    ev["date"] = dt.isoformat()[: 7 if partial else 10]
    if ev["time"] and not re.fullmatch(r"([01][0-9]|2[0-3]):[0-5][0-9](:[0-5][0-9])?", ev["time"]):
        raise ValueError("Use local HH:MM or HH:MM:SS")
    ev["time"] = time.fromisoformat(ev["time"]).strftime("%H:%M:%S") if ev["time"] else ""
    if partial and ev["time"]:
        raise ValueError("Month-only session cannot have a start time")
    ev["sport"] = sport(ev["sport"] or "")
    ev["source"] = ev["source"] or "Manual"
    ev["status"] = ev["status"] or ("review" if partial or ev["sport"] in ("Другое", "Зал") else "include")
    if ev["status"] not in STATUSES:
        raise ValueError("Invalid status " + ev["status"])
    if not ev["sport"]:
        raise ValueError("Missing sport")
    for field in ("sport", "source", "note"):
        val = ev[field] or ""
        if val.startswith(("=", "+", "-", "@")) or not val.isprintable():
            raise ValueError("Unsafe CSV cell in " + field)
    for k in ("km", "minutes", "volume_kg", "waves", "gain_m"):
        v = number(ev[k])
        if k == "waves" and v is not None and int(v) != v:
            raise ValueError("Expected whole waves")
        ev[k] = v
    return ev


def dedup(events):
    byday = collections.defaultdict(list)
    dates = collections.defaultdict(list)
    for i, e in enumerate(events, 2):
        if e["status"] in ("exclude", "duplicate"):
            continue
        if len(e["date"]) == 10:
            candidates = dates[e["date"], e["sport"]]
            for row, previous in candidates:
                if not e["time"] or not previous["time"]:
                    e["status"] = "review"
                    e["note"] = f"Missing time, compare row {row}. " + (e["note"] or "")
                    break
            candidates.append((i, e))
        if not e["time"]:
            continue
        dt = DT.fromisoformat(e["date"] + "T" + e["time"])
        for n, other, t in byday[e["date"]]:
            if other["status"] == "duplicate":
                continue
            delta = abs((dt - t).total_seconds())
            a, b = e["minutes"], other["minutes"]
            if delta > 180 and (
                not a
                or not b
                or min(t + timedelta(minutes=b), dt + timedelta(minutes=a)) - max(dt, t)
                < timedelta(minutes=0.75 * min(a, b))
            ):
                continue
            same = delta <= 1 and e["sport"] == other["sport"] and a and b and abs(a - b) < 0.05
            compatible = all(
                e[k] is None or other[k] is not None and abs(e[k] - other[k]) < 0.001
                for k in ("km", "waves", "volume_kg", "gain_m")
            )
            if e["status"] == "include":
                e["status"] = (
                    "duplicate" if same and compatible and other["status"] == "include" else "review"
                )
            e["note"] = f"Compare row {n}. " + (e["note"] or "")
            break
        byday[e["date"]].append((i, e, dt))
    return events


def save_csv(path, events, fields=FIELDS):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(events)
