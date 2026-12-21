# skills

Agent skills with working examples, local tools and the checks I use before sharing the result.

[По-русски](README.ru.md)

## Skills

- [**Sport Wrapped**](skills/sport-wrapped/SKILL.md) — turn a year of workouts and selected photos into a vertical film for Reels. Reconcile Apple Health, Strava, Strong and other logs, spot double counts, then cut a story around the athlete's best moments. Includes a phone preview, 14 adaptable layouts and a local MP4 exporter. [Quick start](skills/sport-wrapped/) · [Download ZIP](https://raw.githubusercontent.com/trixdade/skills/main/dist/sport-wrapped.zip)

[![Sport Wrapped demo with four illustrated frames](previews/sport-wrapped/frames.jpg)](skills/sport-wrapped/)

[See the motion](previews/sport-wrapped/motion.gif) · [Check the Reels overlay](previews/sport-wrapped/overlay.jpg)

## Give it to your agent

Attach the [ZIP](https://raw.githubusercontent.com/trixdade/skills/main/dist/sport-wrapped.zip) in a chat that can open files and run local code. Send this message.

> Unpack Sport Wrapped and follow SKILL.md. Make my year in sport into a Reels video. First ask where I record workouts and where you can get photos. Show the preview with the controls over it.

For a dry run, ask for the fictional demo. The demo includes no personal files. The [setup guide](skills/sport-wrapped/README.md) covers permanent installation, supported sources and video dependencies.

## Tools

- [Sport Wrapped CLI](skills/sport-wrapped/scripts/wrap.py) — import a log, review totals, generate a story, render it or change the audio.
- [Package builder](tools/package.py) — rebuild the downloadable skill from an explicit list of resources. Run `python3 tools/package.py --check` to verify the archive.
- [Import and privacy checks](tests/test_sport_wrapped.py) — run `python3 -B tests/test_sport_wrapped.py` from this repository. The tests use temporary fictional data.

Keep personal exports, media and rendered projects outside this public repository.
