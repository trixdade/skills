# Turn the log into a film

## Editorial pass

Build around an athlete's own surprises. A good cut can be a quiet year, a single discipline, a comeback, or a season with many sports. Keep first-person or second-person voice consistent. Pick a sentence the viewer can understand without a private backstory. The script supplies a factual draft. Rewrite weak captions using the audited facts. For a busy year, choose roughly 8–14 scenes. A small dataset can be much shorter.

- Open with an actual photo or a bold graphic and the year. Follow with the scale of the year. A large active-day number and a month chart work better than a wall of totals.
- Build a sequence with contrast. A peak month, an unusual same-day combination, a change of season, three short race stories or a new distance all work. On travel cards use sport and place together, with the local date. If location is private or unknown, use the sport alone.
- For running, put a number in context. Compare a strong month with a verified period of the same length or use the longest recorded distance and its date. Distinguish personal records from merely the best **recorded this year**. For the gym, one strong fact can carry a whole slide. Identify the date and total load in that session. Do not confuse tonnes of volume with a single lift.
- For surf, use real session counts, measured waves and distance when available. Label the app only for metrics the app really supplied. For manual estimates mark the affected facts. Avoid invented maps, tracks or speeds.
- End on a recap that works as a screenshot. Leave the strongest numbers legible on the final frame. Check that the numbers and vocabulary agree with the rest of the story.

## Editable scene library

`story.json` is the public-facing script. Rearrange, shorten or remove scene objects. `kind` selects the renderer. `label` is the small top line. `bars` controls duration. `image` is a zero-based photo index or null. To see examples of all shapes, build a fresh synthetic demo in a separate folder. Never transplant its facts into personal work.

| Layout | Fields and constraints |
|---|---|
| cover | period, optional image. The headline comes from year. |
| calendar | value, unit, tag, note, twelve months of dated-day counts, highlight index, period. |
| rank | Two title lines, two to five [sport, count] rows and two contextual lines. |
| album | Two title lines and three [date, sport and place, image index or null] cards. |
| surf | Numeric value, unit, note, two lines, two [value, label] details and optional image. |
| combo | Two title lines and two or three [sport, detail] rows from the same day, then note. |
| spot | Title, numeric value, unit, two lines and optional image. Use for any sport. |
| strength | Date, note, one formatted value and short unit. |
| streak | Numeric value, unit, dates and two lines. |
| distance | Numeric value, unit, tag, two lines and one or two [period, numeric km] rows. |
| records | Title, three [name, context, result] rows and optional photo. |
| hike | Title, numeric value, unit, note, stat and optional photo. |
| week | Seven counts from Monday to Sunday, highlight, title, numeric value, unit and note. |
| recap | Two to five [label, value] rows and up to three image indexes. |

For a race slide with supplied finish times, change a records row to race, date and result. Adapt the heading too. Replace calendar labels when translating. Keep numbers numeric unless a formatted string is specified. New images require the media manifest. Do not put paths or commentary into the public story.

## Reels Wide

Compose at 540 × 960 logical units and render at twice that resolution. The default uses Unbounded for headlines, Oswald for metrics and Golos Text for captions. Alternate dark ink, acid lime, violet, tangerine and off-white. The diagonal wipe and a soft stereo swish bridge cuts. Bars and counters animate in place. Photo cards have a date strip, slight tilt and staggered entry.

Keep backgrounds, pictures and bands at full width. Headlines can use nearly the whole upper frame. Move lower-right numbers left of the action column. On the logical stage, place large headings near x 37–503, y 128–445. Below y 453 keep values to the left of x 451. Finish essential lower copy by y 800 for a short caption. These are design choices for the bundled simulation. An app update, a different crop, social labels or expanded captions can cover more.

Compare the clean and overlaid views. For a denser layout, use a short caption and allow decoration to extend behind buttons. To protect long captions, shift only affected lines and retest. Keep the athlete's face, the main metric, labels and units readable. Verify photos, Cyrillic, number formatting and the frames immediately before and after each transition. Never bake the simulated app UI, counts or mock account into the MP4.
