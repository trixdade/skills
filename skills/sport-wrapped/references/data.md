# What counts

## Portable CSV

Use UTF-8, headers, comma, semicolon or tab delimiter. Only `date` and `sport` are required. One row is one workout. Blank means unknown. Keep original source records separately.

```csv
date,time,sport,minutes,km,source,status,waves,volume_kg,gain_m,note
2024-02-29,08:05,Running,32,5.2,Watch,include,,,,
2024-02-29,08:06,Running,32,5.2,Strava,duplicate,,,,Same run
2024-03-01,,Padel,75,,Manual,include,,,,Confirmed
2024-04,,Surfing,90,,Manual,estimate,3,,,Duration and waves estimated
```

- `date` is the activity's local ISO date. Use `YYYY-MM` for a confirmed session with an unknown day. Use `HH:MM` or `HH:MM:SS` local wall time if known. Correct travel and daylight-saving shifts before merging sources. Avoid invented midnight starts.
- `minutes` is decimal minutes. `km` is kilometres. `gain_m` is ascent in metres. `volume_kg` is workout volume in kg, not the heaviest rep. `waves` is a nonnegative integer. Convert source units once. Make a deliberate decision about elapsed versus moving time. Never compare an unofficial moving time to a chip time without a label.
- `source` and `note` stay private. Use short, single-line evidence labels. Do not paste messages, signed URLs, identifiers or formulas. The CSV reader rejects formula-like cells. The log normalizes common sport aliases into Russian internally. The English display maps recognized categories back. Verify custom labels and unknown types. A gym visit alone stays unclassified until reviewed.
- `include` counts a confirmed workout. `estimate` counts a user-confirmed workout with approximate metrics and marks the story. `review` blocks story generation. `duplicate` and `exclude` stay out of totals. For confirmed month-only sessions, manually choose include or estimate. Without specific dates, they never extend a streak or change the number of dated days.
- Estimate disclosure should also be clear on the relevant scene, especially when mixing device measurements and manual recollections. If only the month is known, do not count an outing within a partial month unless the user confirms it occurred before the cutoff.

## Review before building

1. Read counts by source. Compare first and last dates and monthly distribution. Confirm the scope for walking, brief sessions, warm-ups, diving versus swimming and indoor versus outdoor variants. Preserve distinctions unless the user wants a merge. Keep separate workouts on the same day.
2. Sort by local start. The importer marks a later compatible same-sport record as a duplicate only with matching start, duration and compatible metrics. Near starts and significant time overlaps become candidates. Recheck even automatic duplicates. Same-day matching sports without a time are flagged. Check importer aliases, gaps and time shifts manually.
3. Prefer a primary source per metric. For the same workout keep a single included row and transfer only verified details, such as Strong volume or Dawn Patrol waves. Retain the secondary row as duplicate. An entire triathlon and its legs are another common double-count. A second session is distinct if the evidence supports it. Review cross-sport overlaps too.
4. **Apple Health** reads Workout elements, not steps or exercise rings. The reader uses workout duration and total distance or the first available distance statistic. Verify multisport legs. **Strava** reads common English activity exports and treats timestamps without offsets as UTC, converting to `--tz`. Compare one row with the app. The last of repeated Distance columns is treated as metres. Ambiguous single Distance columns must be named `Distance (m)` or `Distance (km)`. Prefer the moving-time field if populated. Localized or unusual exports need normalization.
5. **Strong** groups dated sets by workout start and name. One session contributes its duration once. Known external loads are summed as reps × weight with lb conversion if selected. Verify whether warm-ups, assisted or bodyweight sets and unilateral reps match the app. Omit a misleading volume. Check unsupported CSV variants and totals against the original. If a reader fails, convert just the necessary columns to the portable CSV and disclose any limits.
6. If a photo, calendar entry or message suggests an unlogged day, ask a specific question with a reason. For example, “The watch says tennis and the booking says padel at the same time. Which should this be?” An unanswered candidate stays unresolved or explicitly excluded from a clearly labelled draft. Never silently round up a session count.

## Photos

Use the header `file,date,sport,place,role,x,y` in `media.csv`. Only approved local copies go in `media/`. Example rows follow.

```csv
file,date,sport,place,role,x,y
finish.jpg,2024-02-29,Бег,,cover,0.56,0.42
court.jpg,2024-03-01,Падел,Porto,,0.48,0.52
```

Use the normalized sport label from review.csv. Use only filenames, never URLs or nested paths. `role=cover` selects the cover. The default is the first photo. Change the image index to null for a graphic. `x` and `y` in [0, 1] set the horizontal and vertical crop offsets. The renderer re-encodes photos without copying input metadata. Check for visible names, street signs and faces. Use consistent photo dates and a separate sanitized display location. An album slide can show three sports and places. Avoid implying that an unrelated picture documents a specific day.

## Reconcile the output

Count included and estimated sessions, unique known dates, sport counts, longest consecutive local calendar streak and per-sport metrics. Check `sum(months) = known days` and `sum(sport counts) = sessions`. Report missing measurements as partial. Rank ties consistently or share places in captions. Do not sum distance across unrelated sports for a running headline. When facts change, recheck every slide that cites them.
