"""Translate the default generated story. All fields remain editable after generation."""

import re
from story import MONTHS, GEN

SPORTS = dict(
    zip(
        "Бег|Ходьба|Хайкинг|Силовая|Велосипед|Плавание|Дайвинг|Сёрфинг|Падел|Теннис|Настольный теннис|Йога|Сноуборд|Лыжи|Горные лыжи|Бокс|Гольф|Футбол|Скалолазание|Гребля|Пилатес|Бадминтон|Зал|Другое".split(
            "|"
        ),
        "Running|Walking|Hiking|Strength|Cycling|Swimming|Diving|Surfing|Padel|Tennis|Table tennis|Yoga|Snowboarding|Skiing|Alpine skiing|Boxing|Golf|Soccer|Climbing|Rowing|Pilates|Badminton|Gym|Other".split(
            "|"
        ),
    )
)
EN = "January February March April May June July August September October November December".split()


def plural(n, what):
    return str(n) + " " + what + ("s" if n != 1 else "")


def part(s):
    if s in SPORTS:
        return SPORTS[s]
    for i, k in enumerate(GEN):
        s = re.sub(r"(\d+) " + k + r"\b", lambda m: EN[i][:3] + " " + m[1], s)
    for i, k in enumerate(MONTHS):
        s = re.sub(k + r"\b", EN[i], s, flags=re.I)
    s = re.sub(r"(?<=\d),(?=\d)", ".", s)
    s = s.replace(" мин", " min").replace(" ч", " h").replace(" км", " km").replace(" м", " m")
    return re.sub(r"(\d+) заняти[еяй]", lambda m: plural(int(m[1]), "session"), s)


def localize(scenes, tally, n, partial, timed, months, weekday, primary):
    for s in scenes:
        kind = s["kind"]
        if kind == "cover":
            continue
        if kind == "calendar":
            i = s["highlight"]
            s.update(
                label="Known dates" if partial else "Year in motion",
                labels="JFMAMJJASOND",
                unit="day" if s["value"] == 1 else "days",
                tag="of sport",
                note=EN[i] + "  /  " + plural(months[i], "active day"),
            )
        if kind == "rank":
            top = s["rows"]
            s.update(
                label="By session count",
                title=["YOUR", "TOP " + str(len(top))],
                rows=[[part(k), v] for k, v in top],
                lines=[
                    plural(len(tally), "sport") + " this year",
                    f"Top two sports made up {round(100 * (top[0][1] + top[1][1]) / n)}% of sessions"
                    if len(tally) > 2
                    else plural(n, "session") + " this year",
                ],
            )
        if kind == "album":
            s.update(
                label="Dates to remember",
                title=["ALWAYS", "IN MOTION"],
                cards=[[d, " · ".join(map(part, k.split(" · "))), p] for d, k, p in s["cards"]],
            )
        if kind == "surf":
            r, total = map(int, re.findall(r"\d+", s["note"]))
            s.update(
                label="Surfing",
                unit="wave" if s["value"] == 1 else "waves",
                note=f"Wave data for {r} of {total} sessions",
                lines=[
                    plural(total, "session"),
                    part(s["lines"][1].replace(" учтено", " logged").replace("На воде", "On the water")),
                ],
                details=[
                    [
                        part(s["details"][0][0]),
                        "km recorded" if "км" in s["details"][0][1] else "best session",
                    ],
                    [s["details"][1][0], "most in a session"],
                ],
            )
        if kind == "combo":
            v = int(re.search(r"\d+", s["note"])[0])
            s.update(
                label=part(s["label"]),
                title=["ALL IN", "ONE DAY"],
                rows=[[part(a), part(b)] for a, b in s["rows"]],
                note=plural(v, "more sport")
                if s["note"].startswith("Ещё")
                else plural(v, "session") + " in one day",
            )
        if kind == "spot":
            s.update(
                label=part(s["label"]),
                title=part(s["title"]),
                unit="session" if s["value"] == 1 else "sessions",
                lines=[
                    part(x.replace(" по записям", " logged").replace("Первая запись", "First session"))
                    for x in s["lines"]
                ],
            )
        if kind == "strength":
            s.update(
                label="Strength  /  volume",
                date=part(s["date"]),
                note="Total load in one session",
                value=part(s["value"]),
                unit="KG" if s["unit"] == "кг" else "TONNE" if s["value"] == "1" else "TONNES",
            )
        if kind == "streak":
            s.update(
                label="Longest streak",
                unit="days in a row",
                dates=part(s["dates"]),
                lines=[
                    plural(int(s["lines"][0].split()[0]), "session") + " during this streak",
                    "At least one workout every day",
                ],
            )
        if kind == "distance":
            s.update(
                label=part(primary) + "  /  logged distance",
                unit="KILOMETRE" if s["value"] == 1 else "KILOMETRES",
                tag=part(primary),
                suffix="km",
                lines=["Longest distance", part(s["lines"][1])],
                rows=[[part(k), v] for k, v in s["rows"]],
            )
        if kind == "records":
            s.update(
                label=part(primary) + "  /  distance",
                title="TOP DISTANCES",
                rows=[[part(x) for x in row] for row in s["rows"]],
            )
        if kind == "hike":
            s.update(
                label="Hiking",
                title=plural(int(s["title"].split()[0]), "hike"),
                unit="KM",
                note="Elevation gain" if s["note"] == "Набор высоты" else "Longest hike",
                stat=part(s["stat"]),
            )
        if kind == "week":
            s.update(
                label="By weekday",
                labels="MO TU WE TH FR SA SU".split(),
                unit="time" if s["value"] == 1 else "times",
                title="Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()[s["highlight"]],
                note="Active on this weekday",
            )
        if kind == "recap":
            names = {
                "Известных дней": "Dated days",
                "Дней со спортом": "Active days",
                "Занятий": "Sessions",
                "Видов спорта": "Sports",
                "Время тренировок": "Training time",
                "Время по записям": "Logged time",
            }
            s.update(rows=[[names.get(k, part(k)), part(v)] for k, v in s["rows"]])
