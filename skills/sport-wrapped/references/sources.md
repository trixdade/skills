# Choose the shortest route to the person's data

First ask where **all** sports live. A runner might use a watch for runs, a gym app for lifts, a surf app for waves and a calendar for padel. Ask which source is preferred per metric. Inventory connected tools only within the user's scope. There is no background sync, API key requirement or automatic photo permission in this skill.

## Computer and phone

| Setup | Workouts | Photos the person selects or explicitly authorizes |
|---|---|---|
| Mac and iPhone | Save a Health export to the Mac, for example via AirDrop. Add specialist exports as needed. If the person requests it and the devices support it, use [iPhone Mirroring](https://support.apple.com/en-us/120421) for missing app screens. | Use the approved album in Photos and export the selected frames to a private folder. Alternatives include AirDrop of selected items and [USB import](https://support.apple.com/en-us/120267). |
| Windows and iPhone | Save the Health ZIP via Files to an already approved location accessible from Windows or copy it by a method the person chooses. A USB photo import does not export Health. | Use an existing iCloud Photos folder or [Apple Devices and Microsoft Photos over USB](https://support.apple.com/en-us/120267). Have the owner unlock and trust the computer if prompted. With optimized storage, obtain full originals before import. Do not rely on iPhone Mirroring or AirDrop on Windows. |
| Windows and Android | Use the fitness app's activity archive, a web export or a local CSV. | [USB file transfer](https://support.google.com/android/answer/9064445?hl=en) from DCIM/Camera or an approved album download. |
| Mac and Android | Use an activity archive, local CSV or an authorized app session. | Download selected items from [Google Photos](https://support.google.com/photos/answer/7652919?co=GENIE.Platform%3DDesktop&hl=en) or use an existing local folder. |
| Agent on a different computer or no native tools | Ask for a minimized activity CSV. Avoid sending a full Health archive to a remote runtime. | Ask for a small approved album or render the graphic-only design. When the project must stay local, give local commands. |

If an access prompt appears, specify which app needs it and why. Respect a refusal. Never change privacy settings, enable cloud sync, browse unrelated files or read a Photos library database behind the UI. If a single album suffices, use it. Device control is optional. When possible, guide the user through one selection step and then take over the remaining import and editing.

## Workout routes

- **Apple Health**. On the iPhone use Health → profile photo → Export All Health Data. [Apple describes the XML export](https://support.apple.com/guide/iphone/share-your-health-data-iph5ede58c3d/ios). Use `--apple` on the local ZIP or export.xml. The archive contains unrelated sensitive information. The reader retains workout fields only. An imported Strava or watch row can be a mirror of the very same session.
- **Strava**. Use a connected read tool if available or [request the account archive](https://support.strava.com/en-us/articles/15401919-how-do-i-export-my-strava-data) on the website. Use `--strava` for an English activities.csv or ZIP and set `--tz`. Work on other sources while the archive arrives. Verify local start times against sample activities, especially in travel months.
- **Strong**. Use its CSV export when available. Verify the unit, set rows and workout totals against the summary screen. `--strong` aggregates by start time and workout name. If the source is already a summary, use one normalized row per workout.
- **Garmin, Polar, Fitbit, Suunto, Coros, Pacero, Dawn Patrol, other apps**. Use the person's existing export or connector, or review explicitly authorized history screens. Normalize into [workouts.csv](data.md) when no native reader applies. Record actual waves, distances and duration separately. Per-wave distances are different from GPS paddling distance. Keep specialist details on the matched row. A Strava workout and a Dawn Patrol detail should not become two surf outings.
- **No tracker**. Accept the person's own dated log, even if duration and distance are missing. A month-level entry needs confirmation. If only aggregate totals exist, create a clearly attributed summary from the supplied numbers using the manual-story route in [run.md](run.md). Never reverse-engineer individual workouts from a total.

## Photos and missing days

1. Separate permission to **look for evidence** from permission to **show a photo**. Ask about children, bystanders, faces, race bibs, precise locations and other exclusions. Select a handful of sharp, different frames that show the athlete in action. Match them by local date and activity. Prefer a face clear of the upper headline and the lower-right buttons. Allow a graphic cover.
2. If authorized to search the camera roll, look for sports, events, trophies and gear within the period, including dates absent from the log. Use a small, local contact sheet of potentially relevant days. Avoid unrelated photos. Present a date, candidate sport and reason. A screenshot, spectator photo or photo of another person can be misleading.
3. Only if explicitly authorized, cross-check a narrow date window against an appointment or message. Keep private conversation text out of exports. Classify a booking or high step count as a clue. Ask whether the activity happened. Ordinary sightseeing can stay excluded.
4. Normalize selected copies to upright JPG, PNG or WebP. Decode HEIC or a Live Photo using a local tool first. Fill `media.csv`. Use a short location only if approved. Inspect the crop at the beginning and end of motion. If the person declines photos, use the built-in artwork.
