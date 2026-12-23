# Planner data for “Where next?”

“Where next?” (the ✦ Next button) suggests half-day outings. On its own it uses the
places still on your list. With planner data loaded it also weighs:

- **Getty shoots**: where and when you've photographed, and at what time of day
  (shoot folder names on the T7 and Samsung Backup drives, the Getty notes and
  sessions archive, times from the Lightroom catalogue)
- **On Foot posts**: walks you've already written up (the blog's GitHub copy)
- **Sales**: a 0–1 score for each area, from a sales CSV that Sergio exports by
  hand. Amounts and customer names never leave the Mac.
- **Your own pictures**: how many live Getty pictures you have from each area, from
  a portfolio CSV exported the same way. With it, the sales score goes by earnings
  per picture, so an area isn't ahead just because you've shot it more.

Upcoming events are not weighed: London List holds no events data.

The planner file is private. It goes to iCloud Drive and from there into Safari
on the iPhone. It is never part of this repository or the website.

## Refresh it

London List says so when the planner data is more than 30 days old.

1. **Sales and portfolio** (Sergio, by hand, now and then). Export both from
   DeepMeta and save them in `~/Downloads` as `dm-sales-YYYY-MM-DD.csv` and
   `dm-portfolio-YYYY-MM-DD.csv`. The newest date in each file name wins. The
   planner builds without either or both.
2. **Build**, one command, with the T7 plugged in and Lightroom closed:
   ```bash
   python3 tools/build_planner.py
   ```
   It updates the Lightroom times if the catalogue has changed (from a temporary
   copy, about 5.5 GB, deleted afterwards), reads the shoots, the blog and the
   sales file, and writes `iCloud Drive › London List › planner.json`. If the
   catalogue can't be copied it says why and uses the times saved last time.
   `--skip-lightroom` leaves that step out.
3. On the iPhone: London List → ⇅ Backup → **Load planner data** → choose that file.

**Nothing here needs Claude to open DeepMeta or Getty, and it must not**: not in
any browser, not signed in by Sergio, not just to look. DeepMeta's terms rule out
scripts, AI agents and browser automation on the account. Claude only reads files
Sergio has exported, and never prints, quotes or commits the amounts or customer
names in them.

After changing the script, run its tests (made-up data only):
```bash
python3 tools/test_build_planner.py
```

## How places are ranked

Each suggestion adds up these parts, and its card says why in words:

| Part | Most it adds |
|---|---|
| Places still on your list, on one short walk | 1.2 |
| Long since the last shoot, more so where pictures sell; or never shot | 1.0 |
| Pictures from there sell well | 0.4 |
| Few of your own pictures from there | 0.4 |
| Never shot in this season | 0.25 |

A recent On Foot post, a day trip and distance (with Near me) take a little off.
The weights are in `makeCandidate` in `index.html`.

## Places

`places.json` maps place names to London List areas, and lists places outside
London with a centre point. A name starting with `!` (such as `!victoria`) only
counts when the text also says London. Add names here when a shoot or post isn't
being picked up.
