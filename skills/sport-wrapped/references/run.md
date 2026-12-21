# Local workflow

Resolve `scripts/wrap.py` from the skill root. Use a private working directory outside the skill and outside public or auto-synced projects. Substitute actual paths. All examples are one-line commands. Quote paths with spaces. On macOS use `python3` and on Windows use `py -3` or the available Python 3.10+ executable.

## First run

- Python 3.10+ with the standard library handles imports, metrics, the story and a self-contained HTML player with original vector artwork. Run `python3 "SKILL/scripts/wrap.py" demo "demo-year" --lang en` in a new folder. No API key, npm or network needed for this preview. For Russian use `--lang ru`. The default is Russian.
- Photos require `ffmpeg`. Mock contact sheets and film require Node 20+, Playwright with Chromium and FFmpeg with libx264. MP4 validation also requires `ffprobe`. Prefer installed dependencies. Check `python3 "SKILL/scripts/wrap.py" doctor` and `ffmpeg -encoders`. In an authorized local environment install missing tools from trusted package managers. Do not disable OS controls. Use existing Python, Node and FFmpeg on PATH when possible.
- If Playwright is missing, run `npm install --no-save playwright` and `npx playwright install chromium` from a scratch directory, then invoke the script there with absolute paths to the skill and project. On Windows these commands can use `npm.cmd` and `npx.cmd`. If the environment already provides a compatible browser executable, set `SPORT_CHROME` to its full path. A bundled Playwright can be located via `NODE_PATH`. Avoid global version changes.
- On macOS with Homebrew, optional missing tools can be installed with `brew install ffmpeg node python`. On Windows check `winget search FFmpeg`, `winget search OpenJS.NodeJS.LTS` and `py -3 --version`. Verify the chosen package and use the user's installation rules. IANA time zones on Windows may need Python's `tzdata` package. Use a known fixed offset only if valid for the entire export.

## From workouts to the first cut

Replace the example dates and placeholder paths. Do not combine unrelated sources without reconciling them. All `--input`, `--apple`, `--strava` and `--strong` flags are optional and repeatable, with at least one required in practice.

```sh
python3 "SKILL/scripts/wrap.py" prepare "YEAR" --year 2024 --until 2024-12-31 --name Alex --lang en --input "workouts.csv"
python3 "SKILL/scripts/wrap.py" story "YEAR"
python3 "SKILL/scripts/wrap.py" render "YEAR" --proof
python3 "SKILL/scripts/wrap.py" render "YEAR" --video
```

A multi-source example for macOS uses one command.

```sh
python3 "SKILL/scripts/wrap.py" prepare "YEAR" --year 2024 --apple "health.zip" --strava "activities.csv" --tz Europe/Paris --strong "strong.csv" --weight kg --input "extra.csv" --lang ru
```

The equivalent Windows workflow can start from an iPhone export. Replace the paths. The interpreter runs the same script.

```powershell
py -3 "SKILL\scripts\wrap.py" prepare "YEAR" --year 2024 --apple "health.zip" --input "extra.csv" --lang ru
py -3 "SKILL\scripts\wrap.py" story "YEAR"
py -3 "SKILL\scripts\wrap.py" render "YEAR" --video
```

1. `prepare` creates a fresh folder with `review.csv`, `project.json`, `media.csv` and `media/`. Resolve the [review rows](data.md), verify time zone and coverage. `--until` defaults to the earlier of today and December 31. Set it explicitly if the data stops earlier. Cutoff dates are inclusive.
2. Put only approved normalized images in `media/` and fill `media.csv` before `story`. The story keeps zero-based integer indexes into the nonempty photo rows. Preserve order afterwards. Photos are optional.
3. `story` writes `audit.json` and `story.json`. Read both. Do the editorial pass in the story. Use `story "YEAR" --replace-story` only after saving any hand edits. Changing review.csv alone does not change a rendered file. Rebuild the story when totals change. Project settings are copied into the story at this step.
4. `render "YEAR"` builds the silent, offline `preview.html` and `timeline.json`. Use arrows, swipe, space and the Reels menu to check normal and three-line captions. HTML embeds only referenced images, fonts, artwork and displayed content. It can still be private. The phone mock-up is illustrative.
5. `--proof` adds `cover.jpg`, `slides.jpg`, `reels-check.jpg` and `qa.json`. `--video` includes these and checks text geometry on every frame. If QA stops, look at the named slide, shorten a label or change the composition in a local working copy, then rerender. The checker cannot judge faces, text on text or a misleading claim.
6. The default export is `sport-wrapped-sfx.mp4`. The intermediate `video-only.mp4`, `film.json` and `swishes.wav` are for editing. Preserve earlier versions in separate folders or copy the selected master to a new filename before rerendering. Never mistake a stale MP4 for a newly verified render.

## Music

Use a locally supplied or cleared track, or leave just the four alternating transition effects. No song is provided. Set `bpm` in story.json to the beat you hear, starting at a strong downbeat. Each scene uses an integer `bars` count in 4/4. Use a half-time grid when appropriate. Check the first and last cut against the recording. A fixed tempo can drift on live music. The first beat of the excerpt is `--offset` seconds into the song. A short track fails instead of silently looping.

```sh
python3 "SKILL/scripts/wrap.py" render "YEAR" --video --music "track.m4a" --offset 8.24
python3 "SKILL/scripts/wrap.py" remix "YEAR" --music "other.mp3" --offset 2.5
```

`remix` reuses the same visual timeline. For a different tempo update the story and run `render --video` again. With a song the output is `sport-wrapped.mp4`. For Reels library audio, deliver the SFX master. Audition a quiet section, two transitions and the fade. Check the MP4 at phone size. The exporter decodes the file, checks frame count, 1080 × 1920, 30 fps H.264, BT.709, stereo AAC and A/V durations. Report verification failures.

## Totals only

If only totals are known, avoid adding rows with fake dates. Make an empty private folder, add an empty `media/` folder and a `media.csv` with just its header. Write a minimal `story.json` using **only supplied values**. Then run `render` as above. No inferred streak or exercise count. Use this example solely for the structure.

```json
{"year":2024,"lang":"en","bpm":120,"demo":false,"disclosure":"","scenes":[
  {"kind":"cover","bars":2,"label":"My year","period":"2024","image":null},
  {"kind":"recap","bars":4,"label":"My training log","rows":[["Sessions","30"],["Running","80 km"]],"images":[]}
]}
```
