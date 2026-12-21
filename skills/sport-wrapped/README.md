# Sport Wrapped

Turn a year of workouts into a vertical film. The agent starts with your training sources, reconciles overlapping logs, selects a handful of moments and renders a 9:16 recap with an editable story.

[По-русски](https://github.com/trixdade/skills/blob/main/README.ru.md) · [Agent instructions](SKILL.md) · [See the motion](https://github.com/trixdade/skills/blob/main/previews/sport-wrapped/motion.gif)

## Send one line to your agent

```text
Install Sport Wrapped and start it in this chat https://github.com/trixdade/skills/tree/main/skills/sport-wrapped
```

```text
Установи и сразу запусти Sport Wrapped в этом чате https://github.com/trixdade/skills/tree/main/skills/sport-wrapped
```

Use a coding agent with GitHub and local file access. It can start by asking for your year, devices, training sources and photo preferences. Add “show me a fictional demo first” to try it without personal data. No manual download is needed. Installation permissions depend on the agent.

![Four example frames from the fictional demo](https://raw.githubusercontent.com/trixdade/skills/main/previews/sport-wrapped/frames.jpg)

## Agent setup

When the user requests installation, install **only** `skills/sport-wrapped` from `trixdade/skills` on `main`. A link by itself is a reference. Respect the host's permission prompts. If the skill is already installed, reuse it and preserve local edits.

1. **Codex** — give the folder URL above to `$skill-installer`. For a direct Git checkout the helper accepts `--method git --url https://github.com/trixdade/skills/tree/main/skills/sport-wrapped`. Use the returned install path.
2. **Other agents** — use the agent's native GitHub skill installer when available. For a Git fallback, clone `https://github.com/trixdade/skills.git` at `main` with depth 1 into a fresh temporary directory. Copy only `skills/sport-wrapped` into the agent's skill directory as `sport-wrapped`. Claude Code uses `~/.claude/skills/sport-wrapped` for a personal install. Keep all scripts, references, fonts and sounds together. If persistent installation is unavailable, use the checked-out folder for this session and tell the user.
3. **Verify** that the chosen folder has [SKILL.md](SKILL.md), [the entry point](scripts/wrap.py), [the player](assets/player.html), [layouts](assets/scenes.js), fonts, audio and [the source guide](references/sources.md). If something is missing, repair the installation before claiming success.
4. **Start now when requested.** Open the local `SKILL.md` directly and follow “Start with the person” in the current chat, even when automatic skill discovery refreshes on a later turn. Ask only missing intake questions. Defer access to photos, workouts and accounts until the user selects the sources. The intake itself needs no video dependencies.

## Optional demo

From a private directory, replace `SKILL` with the installed folder's absolute path and use a new output folder.

```sh
python3 "SKILL/scripts/wrap.py" demo "wrapped-example" --lang en
```

On Windows use `py -3 "SKILL/scripts/wrap.py" demo "wrapped-example" --lang en`. Open `wrapped-example/preview.html`. Try the arrow keys, Space and the Reels menu. The example is synthetic. The HTML player is silent.

If your agent cannot access GitHub, attach the [complete ZIP](https://raw.githubusercontent.com/trixdade/skills/main/dist/sport-wrapped.zip) instead.

## Bring what you already have

| Input | What the agent does |
|---|---|
| Apple Health XML/ZIP, Strava activity CSV/ZIP, Strong CSV, or a simple CSV | Imports workout fields locally and highlights possible double counts. |
| Garmin, Pacero, Dawn Patrol, other exports or manual records | Converts selected fields to [the common table](references/data.md). These services are not connected automatically. |
| A folder, selected photos or an authorized album | Pairs sports with dates and optional places. Without photos, the film uses the included artwork. |
| A track you can use | Times cuts to the tempo and mixes transition sounds. Without a song you can add one later in Reels. |

One source is enough. You decide what counts, what to show and what stays private. No account or full-library access is required to run a local demo. There are [separate paths](references/sources.md) for Mac, Windows, iPhone and Android.

## What comes out

- An offline preview, a mock Reels overlay with two caption lengths, an editable story and a private review ledger.
- A 1080 × 1920 H.264 video at 30 fps with stereo AAC, animated counters and soft transitions. Available when the agent can run the [video tools](references/run.md).
- Up to 14 built-in scene layouts, including an activity calendar, top sports, a photo album, strength volume, surfing, outdoor elevation, distances and a final summary. Edit the order and captions using the [scene guide](references/design.md).

The script uses Python 3.10+ for the graphic preview. Photos use FFmpeg. Video also needs Node 20+, Playwright, Chromium and ffprobe. Russian and English are built in. Automated checks measure text and verify the export. The overlay approximates a phone screen. Check the result in your own posting preview.

Keep your personal project outside this folder and outside public repositories. The renderer uses local files. A hosted agent or connector has its own data handling. Do not share an entire health archive when a small workout export will do.

## Included resources

The typefaces are [Unbounded](assets/fonts/Unbounded-OFL.txt), [Oswald](assets/fonts/Oswald-OFL.txt) and [Golos Text](assets/fonts/GolosText-OFL.txt), each bundled with its SIL Open Font License. The four transition sounds are original synthetic effects. No personal training history, photos, login credentials or commercial music are included.
