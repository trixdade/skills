"""Build a small public story from a private, reviewed log. Never publish source rows."""

from collections import Counter, defaultdict
from datetime import date, timedelta
import json
import math
import random
from ledger import canonical, check, rows

MONTHS = "январь февраль март апрель май июнь июль август сентябрь октябрь ноябрь декабрь".split()
GEN = "января февраля марта апреля мая июня июля августа сентября октября ноября декабря".split()
DAYS = "понедельник вторник среда четверг пятница суббота воскресенье".split()


def fmt(v, n=1):
    return (
        f"{v:,.{n}f}".rstrip("0").rstrip(".").replace(",", " ").replace(".", ",")
        if n
        else f"{round(v):,}".replace(",", " ")
    )


def word(n, s):
    return s.split()[2 if 11 <= n % 100 <= 14 or n % 10 not in (1, 2, 3, 4) else 0 if n % 10 == 1 else 1]


def count(n, s):
    return f"{n} {word(n, s)}"


def day(d):
    if len(d) < 10:
        return MONTHS[int(d[5:7]) - 1]
    v = date.fromisoformat(d)
    return str(v.day) + " " + GEN[v.month - 1]


def stamp(d):
    return ".".join(reversed(d[5:].split("-"))) if len(d) == 10 else MONTHS[int(d[-2:]) - 1][:3]


def clock(m):
    h, m = divmod(math.floor(m + 0.5), 60)
    return (
        (str(h) + " ч" if h else "")
        + (" " if h and m else "")
        + (str(m) + " мин" if m else "" if h else "<1 мин")
    )


def write(p, data):
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf8")


def read(p):
    return json.loads(p.read_text(encoding="utf8"))


def media_list(folder):
    out = []
    for keys, vals in rows(folder / "media.csv"):
        m = dict(zip(keys, vals))
        if not m.get("file"):
            continue
        if any(x in m["file"] for x in ["/", "\\", ":"]) or m["file"].startswith("."):
            raise ValueError("media.csv requires a simple filename inside media/")
        if not (folder / "media" / m["file"]).is_file():
            raise ValueError("Missing photo " + m["file"])
        if m.get("date"):
            date.fromisoformat(m["date"])
        out.append(m)
    return out


def build(folder, replace=False):
    if not replace and (folder / "story.json").exists():
        raise ValueError("Save your edited story first or explicitly pass --replace-story")
    config = read(folder / "project.json")
    until = date.fromisoformat(config["until"])
    year = config["year"]
    raw = list(canonical(folder / "review.csv"))
    data = [check(x, year, until) for x in raw]
    if None in data:
        raise ValueError("Review contains rows outside the requested period")
    status = Counter(e["status"] for e in data)
    if status["review"]:
        raise ValueError(
            f"{status['review']} unresolved rows in review.csv. Verify or explicitly exclude them first."
        )
    ev = sorted(
        [e for e in data if e["status"] in ("include", "estimate")], key=lambda a: (a["date"], a["time"])
    )
    if not ev:
        raise ValueError("No included sessions. Do not use demo data for a real person.")
    media = media_list(folder)

    def img(kind=None, role=None):
        return next(
            (
                i
                for i, m in enumerate(media)
                if (role and m.get("role") == role) or (kind and m.get("sport") == kind)
            ),
            None,
        )

    byday = defaultdict(list)
    bykind = defaultdict(list)
    for e in ev:
        bykind[e["sport"]].append(e)
        if len(e["date"]) == 10:
            byday[e["date"]].append(e)
    days = sorted(byday)
    n = len(ev)
    partial = n - sum(map(len, byday.values()))
    est = status["estimate"]
    tally = Counter(e["sport"] for e in ev)
    ranked = sorted(tally.items(), key=lambda v: (-v[1], v[0]))
    months = [sum(int(d[5:7]) == i for d in days) for i in range(1, 13)]
    weekday = [sum(date.fromisoformat(d).weekday() == i for d in days) for i in range(7)]
    best = curr = 0
    prev = None
    spans = []
    for d in days:
        dt = date.fromisoformat(d)
        curr = curr + 1 if prev and (dt - prev).days == 1 else 1
        if curr > best:
            best = curr
            spans = [days[days.index(d) - curr + 1], d]
        prev = dt

    def total(k, ls=ev):
        return sum(e[k] or 0 for e in ls)

    def known(k, ls=ev):
        return sum(e[k] is not None for e in ls)

    def approx(ls=ev):
        return "≈ " if any(e["status"] == "estimate" for e in ls) else ""

    audit = dict(
        year=year,
        until=str(until),
        statuses=status,
        sessions=n,
        dated_days=len(days),
        month_only=partial,
        dated_days_by_month=months,
        longest_streak=best,
        streak_range=spans,
        weekday=weekday,
        totals={
            k: dict(
                sessions=len(v),
                minutes=total("minutes", v),
                timed=known("minutes", v),
                km=total("km", v),
                measured=known("km", v),
                waves=total("waves", v),
                volume_kg=total("volume_kg", v),
                gain_m=total("gain_m", v),
            )
            for k, v in bykind.items()
        },
    )
    write(folder / "audit.json", audit)
    scenes = []

    def add(kind, label, bars=3, **kw):
        scenes.append(dict(kind=kind, label=label, bars=bars, **kw))

    period = "01.01 — " + until.strftime("%d.%m")
    name = config["name"].strip() or ("My year" if config.get("lang") == "en" else "Мой год")
    cover = img(role="cover")
    if cover is None and media:
        cover = 0
    add("cover", name, 2, period=period, image=cover)
    if days:
        m = months.index(max(months))
        descr = MONTHS[m].capitalize() + "  /  " + count(months[m], "день дня дней") + " со спортом"
        add(
            "calendar",
            "По известным датам" if partial else "Ритм года",
            3,
            value=len(days),
            unit=word(len(days), "день дня дней"),
            tag="со спортом",
            note=descr,
            months=months,
            highlight=m,
            period=period,
        )
    if len(tally) >= 2:
        top = ranked[:5]
        note1 = count(len(tally), "вид вида видов") + " спорта за год"
        note2 = (
            f"Два главных вида — {round(100 * (top[0][1] + top[1][1]) / n)}% занятий"
            if len(tally) > 2
            else count(n, "тренировка тренировки тренировок") + " за год"
        )
        add(
            "rank",
            "По числу занятий",
            3,
            title=["ТВОЙ", "ТОП " + str(len(top))],
            rows=top,
            lines=[note1, note2],
        )
    cards = []
    for i, m in enumerate(media):
        if (
            m.get("sport")
            and m.get("date")
            and any(e["sport"] == m["sport"] for e in byday.get(m["date"], []))
        ):
            cards.append(
                [stamp(m["date"]), m["sport"] + (" · " + m["place"] if m.get("place") else ""), i]
            )
    if len(cards) < 3:
        cards = []
        for e in ev:
            if len(e["date"]) == 10 and not any(e["sport"] == c[1] for c in cards):
                exact = next(
                    (
                        i
                        for i, m in enumerate(media)
                        if m.get("date") == e["date"] and m.get("sport") == e["sport"]
                    ),
                    None,
                )
                cards.append([stamp(e["date"]), e["sport"], exact])
    if len(cards) >= 3:
        add(
            "album",
            "Памятные даты",
            3,
            title=["ВРЕМЯ", "СПОРТА"],
            cards=[cards[0], cards[len(cards) // 2], cards[-1]],
        )
    surf = bykind.get("Сёрфинг", [])
    if surf and total("waves", surf):
        w = [e for e in surf if e["waves"] is not None]
        key = max(w, key=lambda e: e["waves"])
        add(
            "surf",
            "Сёрфинг  /  по записям",
            4,
            image=img("Сёрфинг"),
            value=int(total("waves", surf)),
            unit=word(int(total("waves", surf)), "волна волны волн"),
            note=f"Данные для {len(w)} из {len(surf)} сессий",
            lines=[
                count(len(surf), "сессия сессии сессий"),
                approx(surf) + clock(total("minutes", surf)) + " учтено"
                if known("minutes", surf)
                else "На воде",
            ],
            details=[
                [approx(surf) + fmt(total("km", surf), 2), "км по записям"]
                if total("km", surf)
                else [stamp(key["date"]), "дата лучшей сессии"],
                [str(int(key["waves"])), "волн за сессию"],
            ],
        )
    group = sorted(byday.items(), key=lambda p: -len({e["sport"] for e in p[1]}))
    if group and len(set(x["sport"] for x in group[0][1])) >= 2:
        d, acts = group[0]
        items = []
        for k in dict.fromkeys(e["sport"] for e in acts):
            parts = [e for e in acts if e["sport"] == k]
            sub = (
                clock(total("minutes", parts))
                if known("minutes", parts) == len(parts)
                else fmt(total("km", parts), 2) + " км"
                if total("km", parts)
                else count(len(parts), "занятие занятия занятий")
            )
            items.append([k, approx(parts) + sub])
        extra = len(items) - 3
        add(
            "combo",
            day(d),
            3,
            title=["ВСЁ ЗА", "ОДИН ДЕНЬ"],
            rows=items[:3],
            note=count(len(acts), "тренировка тренировки тренировок") + " за сутки"
            if extra <= 0
            else "Ещё " + count(extra, "вид вида видов") + " спорта в этот день",
        )
    distances = [(k, v) for k, v in ranked if total("km", bykind[k]) > 0]
    primary = "Бег" if any(k == "Бег" for k, _ in distances) else distances[0][0] if distances else None
    other = next((k for k, _ in ranked if k not in (primary, "Сёрфинг", "Силовая", "Хайкинг")), None)
    if other:
        ls = bykind[other]
        month = Counter(int(e["date"][5:7]) - 1 for e in ls).most_common(1)[0]
        add(
            "spot",
            other,
            3,
            value=len(ls),
            unit=word(len(ls), "занятие занятия занятий"),
            title=other,
            image=img(other),
            lines=[
                MONTHS[month[0]].capitalize() + "  /  " + count(month[1], "занятие занятия занятий"),
                approx(ls) + clock(total("minutes", ls)) + " по записям"
                if known("minutes", ls)
                else "Первая запись — " + day(ls[0]["date"]),
            ],
        )
    weights = [e for e in ev if e["volume_kg"]]
    if weights:
        lift = max(weights, key=lambda e: e["volume_kg"])
        kg = lift["volume_kg"]
        add(
            "strength",
            "Силовая  /  объём",
            3,
            date=day(lift["date"]),
            note="Суммарно за одну тренировку",
            value=fmt(kg / 1000, 2) if kg >= 1000 else fmt(kg),
            unit=("тонны" if kg % 1000 else word(int(kg / 1000), "тонна тонны тонн"))
            if kg >= 1000
            else "кг",
        )
    if best >= 2:
        add(
            "streak",
            "Самая длинная серия",
            3,
            value=best,
            unit=word(best, "день дня дней") + " подряд",
            dates=day(spans[0]) + " — " + day(spans[1]),
            lines=[
                count(
                    sum(len(v) for d, v in byday.items() if spans[0] <= d <= spans[1]),
                    "занятие занятия занятий",
                )
                + " за эту серию",
                "Без выходных от спорта",
            ],
        )
    if primary:
        ls = [e for e in bykind[primary] if e["km"]]
        dist = total("km", ls)
        monthly = [sum(e["km"] for e in ls if int(e["date"][5:7]) == i) for i in range(1, 13)]
        leaders = sorted((i for i, v in enumerate(monthly) if v), key=lambda i: -monthly[i])[:2]
        longest = max(ls, key=lambda e: e["km"])
        add(
            "distance",
            primary + "  /  по записям",
            4,
            value=round(dist, 2),
            unit=(
                "КИЛОМЕТРА" if round(dist, 2) % 1 else word(round(dist), "километр километра километров")
            ),
            tag=primary,
            lines=[
                "Самая длинная дистанция",
                day(longest["date"]) + "  /  " + fmt(longest["km"], 2) + " км",
            ],
            rows=[[MONTHS[i], round(monthly[i], 2)] for i in leaders],
        )
        if len(ls) >= 3:
            best3 = sorted(ls, key=lambda e: -e["km"])[:3]
            add(
                "records",
                primary + "  /  по дистанции",
                4,
                image=img(primary),
                title="ТОП ДИСТАНЦИЙ",
                rows=[
                    [
                        day(e["date"]),
                        clock(e["minutes"]) if e["minutes"] else primary,
                        fmt(e["km"], 2) + " км",
                    ]
                    for e in best3
                ],
            )
    trail = [e for e in bykind.get("Хайкинг", []) if e["km"]]
    if trail and primary != "Хайкинг":
        gain = total("gain_m", trail)
        add(
            "hike",
            "Хайкинг  /  по трекам",
            4,
            title=count(len(trail), "поход похода походов"),
            image=img("Хайкинг"),
            value=round(total("km", trail), 2),
            unit="КМ",
            note="Набор высоты" if gain else "Длиннейший маршрут",
            stat=fmt(gain, 0) + " м" if gain else fmt(max(e["km"] for e in trail), 2) + " км",
        )
    if len(days) >= 4 and max(weekday) > min(weekday):
        j = weekday.index(max(weekday))
        add(
            "week",
            "Дни недели",
            3,
            value=weekday[j],
            title=DAYS[j],
            unit=word(weekday[j], "раз раза раз"),
            counts=weekday,
            highlight=j,
            note="В этот день недели был спорт",
        )
    items = [["Дней со спортом" if not partial else "Известных дней", str(len(days))]] if days else []
    items.extend([["Занятий", str(n)], ["Видов спорта", str(len(tally))]])
    if known("minutes"):
        items.append(
            [
                "Время тренировок" if known("minutes") == n else "Время по записям",
                approx() + clock(total("minutes")),
            ]
        )
    if primary:
        items.append([primary, approx(bykind[primary]) + fmt(dist, 2) + " км"])
    add("recap", name + "  /  " + period, 4, images=list(range(min(3, len(media)))), rows=items)
    lang = config.get("lang", "ru")
    if lang == "en":
        from english import localize

        localize(scenes, tally, n, partial, known("minutes"), months, weekday, primary)
    write(
        folder / "story.json",
        dict(
            year=year,
            lang=lang,
            bpm=config["bpm"],
            demo=config.get("demo", False),
            disclosure=("ESTIMATES" if lang == "en" else "Есть оценки") if est else "",
            scenes=scenes,
        ),
    )
    print(
        f"{n} sessions, {len(days)} known days, {partial} month-only, {est} estimates. {len(scenes)} scenes."
    )


def example(year):
    """Deterministic fiction for offline testing, deliberately not a real athlete."""
    rng = random.Random(7524)
    day0 = date(year, 1, 1)
    for i in range(365):
        d = day0 + timedelta(days=i)
        sports = []
        if i == 102:
            sports = ["Йога", "Бег", "Велосипед"]
        elif i % 41 == 3:
            sports = ["Хайкинг"]
        elif i % 5 == 0:
            sports = ["Бег"]
        elif i % 7 == 1:
            sports = ["Силовая"]
        elif i % 9 == 2:
            sports = ["Велосипед"]
        elif 145 < i < 200 and i % 3 == 1:
            sports = ["Сёрфинг"]
        elif i % 14 == 4:
            sports = ["Йога"]
        for j, s in enumerate(sports):
            e = dict(
                date=d.isoformat(),
                time=f"{7 + j * 5:02}:10",
                sport=s,
                minutes=rng.randrange(36, 93),
                source="Demo",
            )
            if s == "Силовая":
                e["volume_kg"] = 50 * rng.randrange(94, 280)
            if s == "Хайкинг":
                e.update(
                    km=rng.randrange(8, 23),
                    gain_m=rng.randrange(240, 900),
                    minutes=rng.randrange(180, 360),
                )
            if s == "Бег":
                e.update(km=round(e["minutes"] / rng.uniform(5.2, 6.3), 1))
            if s == "Велосипед":
                e["km"] = round(e["minutes"] * 0.28, 1)
            if s == "Сёрфинг":
                e.update(waves=rng.randrange(2, 11), km=round(rng.random() + 0.25, 2))
            yield e
