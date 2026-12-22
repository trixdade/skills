# skills

Agent skills with working examples, local tools and the checks I use before sharing the result.

[По-русски](README.md)

## Give your agent one link

Paste this line into Codex, Claude Code or another coding agent with GitHub and local file access.

```text
Install Sport Wrapped and start it in this chat https://github.com/trixdade/skills/tree/main/skills/sport-wrapped
```

The agent can install the [skill folder](https://github.com/trixdade/skills/tree/main/skills/sport-wrapped) directly and start by asking where you log workouts and which photos it may use. A bare URL may just open a page. Include the short request to make your intent clear. Your agent may ask before installing.

## Skills

- [**Sport Wrapped**](skills/sport-wrapped/) — turn a year of workouts and selected photos into a vertical film for Reels. Reconcile Apple Health, Strava, Strong and other logs, spot double counts and build a story around your best moments. Includes a phone preview, 14 adaptable layouts and a local MP4 exporter.

[![Sport Wrapped demo with four illustrated frames](previews/sport-wrapped/frames.jpg)](skills/sport-wrapped/)

[See the motion](previews/sport-wrapped/motion.gif) · [Check the Reels overlay](previews/sport-wrapped/overlay.jpg) · [Agent instructions](skills/sport-wrapped/SKILL.md)

**For agents** — when asked to install and start Sport Wrapped, use [the setup steps](skills/sport-wrapped/README.en.md#agent-setup) for `skills/sport-wrapped`. Read the installed `SKILL.md` in the same turn and begin the intake. For a demo request use fictional data only.

If GitHub is unavailable to the agent, [ZIP download](https://raw.githubusercontent.com/trixdade/skills/main/dist/sport-wrapped.zip) is also available.

## Tools

- [Sport Wrapped CLI](skills/sport-wrapped/scripts/wrap.py) — import a log, review totals, generate a story, render it or change the audio.
- [Package builder](tools/package.py) — rebuild the downloadable skill from an explicit list of resources. Run `python3 tools/package.py --check` to verify the archive.
- [Import and privacy checks](tests/test_sport_wrapped.py) — run `python3 -B tests/test_sport_wrapped.py` from this repository. The tests use temporary fictional data.

Keep personal exports, media and rendered projects outside this public repository.
