"""No network, credentials, browser, private exports or third-party packages."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(
    os.environ.get("WRAPPED_SKILL", Path(__file__).resolve().parents[1] / "skills" / "sport-wrapped")
).resolve()
sys.path.insert(0, str(ROOT / "scripts"))
sys.dont_write_bytecode = True
import ledger  # noqa: E402


class WrappedTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.dir = Path(scratch.name)
        self.p = self.dir / "Year with spaces"

    def command(self, cmd, *args, success=True):
        result = subprocess.run(
            [sys.executable, ROOT / "scripts" / "wrap.py", cmd, self.p, *args],
            cwd=self.dir,
            capture_output=True,
            text=True,
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
        return result

    def write(self, name, body):
        p = self.dir / name
        p.write_text(body, encoding="utf8")
        return p

    def read(self, name):
        return json.loads((self.p / name).read_text(encoding="utf8"))

    def test_actual_counts_and_redaction(self):
        data = self.write(
            "test.csv",
            """date,time,sport,minutes,km,source,status,note
2023-12-31,,Walk,10,1,Watch,,before
2024-02-28,20:00,Run,30,5,Watch,,private-sentinel
2024-02-28,20:00,Running,30,5,Strava,,copy
2024-02-29,10:00,Padel,40,,App,,game
2024-02-29,14:00,Swim,45,1,App,,pool
2024-03-01,,Yoga,60,,Diary,,stretch
2024-03,,Surfing,60,,User,estimate,month
2024-03-05,,Walk,3,,Watch,exclude,errand
2024-03-31,15:00,Running,40,6,Other,,after
""",
        )
        self.command(
            "prepare",
            "--input",
            data,
            "--year",
            "2024",
            "--until",
            "2024-03-30",
            "--name",
            "</script><script>test</script>",
        )
        self.command("story")
        self.command("render")
        a = self.read("audit.json")
        self.assertEqual(
            (a["sessions"], a["dated_days"], a["longest_streak"], a["month_only"]), (5, 3, 3, 1)
        )
        self.assertEqual(a["statuses"], {"include": 4, "duplicate": 1, "estimate": 1, "exclude": 1})
        self.assertEqual(sum(a["dated_days_by_month"]), 3)
        self.assertEqual(a["totals"]["Бег"]["km"], 5)
        html = (self.p / "preview.html").read_text(encoding="utf8")
        for bad in ("private-sentinel", "</script><script>test", str(self.dir), "@@DATA@@", "@@DRAW@@"):
            self.assertNotIn(bad, html)
        self.assertTrue(self.read("story.json")["disclosure"])
        self.command("story", success=False)
        self.command("prepare", "--input", data, "--year", "2024", success=False)

    def test_sources_and_clock(self):
        raw = """<HealthData><Record value="unrelated-sensitive-value"/><Workout startDate="2024-01-01 01:00:00 +0200" duration="3600" durationUnit="s" sourceName="Example Watch" workoutActivityType="HKWorkoutActivityTypeRunning"><WorkoutStatistics type="HKQuantityTypeIdentifierDistanceWalkingRunning" sum="5" unit="mi"/></Workout></HealthData>"""
        z = self.dir / "bundle.zip"
        with zipfile.ZipFile(z, "w") as dest:
            dest.writestr("apple_health_export/export.xml", raw)
        s = self.write(
            "activities.csv",
            'Activity Date,Activity Type,Moving Time,Distance,Distance\n"Dec 31, 2023, 11:00:00 PM",Run,3600,8.05,8046.72\n',
        )
        self.command("prepare", "--apple", z, "--strava", s, "--year", "2024", "--tz", "+02:00")
        data = list(ledger.canonical(self.p / "review.csv"))
        self.assertEqual(len(data), 2)
        self.assertEqual(data[1]["status"], "duplicate")
        self.assertEqual(data[0]["time"], "01:00:00")
        self.assertAlmostEqual(float(data[0]["km"]), 8.04672)
        self.assertNotIn("unrelated-sensitive-value", (self.p / "review.csv").read_text(encoding="utf8"))

    def test_two_logs_missing_time(self):
        src = self.write(
            "no_times.csv", "date,sport,source\n2024-02-14,Run,Watch\n2024-02-14,Run,Strava\n"
        )
        self.command("prepare", "--year", "2024", "--input", src)
        self.assertEqual(
            [e["status"] for e in ledger.canonical(self.p / "review.csv")], ["include", "review"]
        )

    def test_conflict_stops(self):
        src = self.write(
            "overlap.csv",
            "date,time,sport,minutes\n2024-04-21,12:00,Tennis,90\n2024-04-21,12:01,Padel,89\n",
        )
        self.command("prepare", "--year", "2024", "--input", src)
        self.command("story", success=False)
        self.assertFalse((self.p / "story.json").exists())

    def test_strong(self):
        csv_file = self.write(
            "gym.csv",
            "Date;Workout Name;Duration;Weight;Reps\n2024-05-01 08:15:00;AM;1h 2m;80;5\n2024-05-01 08:15:00;AM;1h 2m;75;6\n",
        )
        self.command("prepare", "--strong", csv_file, "--weight", "kg", "--year", "2024")
        self.command("story")
        a = self.read("audit.json")
        self.assertEqual(a["sessions"], 1)
        self.assertEqual(a["totals"]["Силовая"]["volume_kg"], 850)
        self.assertEqual(a["totals"]["Силовая"]["minutes"], 62)

    def test_demo_english(self):
        self.command("demo", "--lang", "en")
        story = self.read("story.json")
        self.assertTrue(story["demo"])
        self.assertEqual(len({s["kind"] for s in story["scenes"]}), 14)
        self.assertNotRegex(str(story), "[а-яА-ЯёЁ]")
        t = self.read("timeline.json")
        self.assertEqual(t["frames"][0], 0)
        self.assertEqual(len(t["frames"]), 15)
        for i, n in enumerate(t["frames"]):
            bars = sum(s["bars"] for s in story["scenes"][:i])
            self.assertLessEqual(abs(n - 30 * bars * 240 / story["bpm"]), 0.50001)

    def test_unknown_source_and_month(self):
        src = self.write("unknown.csv", "date,sport\n2024-03,Swim\n2024-04-05,Other\n2024-06-10,Gym\n")
        self.command("prepare", "--year", "2024", "--input", src)
        self.assertEqual(
            [e["status"] for e in ledger.canonical(self.p / "review.csv")], ["review", "review", "review"]
        )
        self.command("story", success=False)


if __name__ == "__main__":
    unittest.main()
