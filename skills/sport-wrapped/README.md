# Sport Wrapped

Turn a year of workouts into a vertical film. The agent starts with your training sources, reconciles overlapping logs, selects a handful of moments and renders a 9:16 recap with an editable story.

[Download the whole skill](https://raw.githubusercontent.com/trixdade/skills/main/dist/sport-wrapped.zip) · [На русском](https://github.com/trixdade/skills/blob/main/README.ru.md) · [Agent instructions](SKILL.md)

![Four example frames from the fictional demo](https://raw.githubusercontent.com/trixdade/skills/main/previews/sport-wrapped/frames.jpg)

## Get started

Attach the ZIP to a file-capable coding agent. Say **“Unpack Sport Wrapped, read SKILL.md and make my sports year in review. Ask me where I track workouts and which photos you can use. Show me the Reels preview before export.”**

For repeat use, extract the entire `sport-wrapped` folder into your agent's skills directory. Common locations are `~/.codex/skills/` and `~/.claude/skills/`. Keep `assets/`, `scripts/` and `references/` beside `SKILL.md`. Start a new conversation and ask for `$sport-wrapped` in Codex or `/sport-wrapped` in Claude Code.

Want to see the design first? Run this from the extracted skill folder in a private workspace. It creates a sibling directory for the demo.

```sh
python3 scripts/wrap.py demo ../wrapped-example --lang en
```

On Windows use `py -3 scripts\wrap.py demo ..\wrapped-example --lang en`. Open `preview.html` inside the example directory. Try the arrow keys, Space and the Reels menu. The example is synthetic. The HTML player is silent.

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
