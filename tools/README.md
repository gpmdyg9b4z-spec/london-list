# Planner data for “Where next?”

“Where next?” (the ✦ Next button) suggests half-day outings. On its own it uses the
places still on your list. With planner data loaded it also weighs:

- **Getty shoots**: where and when you've photographed, and at what time of day
  (shoot folder names on the T7 and Samsung Backup drives, the Getty notes and
  sessions archive, times from the Lightroom catalogue)
- **On Foot posts**: walks you've already written up (the blog's GitHub copy)
- **Sales**: a 0–1 score for each area, from a sales CSV that Sergio exports by
  hand. Amounts and customer names never leave the Mac.

The planner file is private. It goes to iCloud Drive and from there into Safari
on the iPhone. It is never part of this repository or the website.

## Refresh it

London List says so when the planner data is more than 30 days old.

1. **Sales** (Sergio, by hand, now and then). Export the sales from DeepMeta and
   save the file in `~/Downloads` as `dm-sales-YYYY-MM-DD.csv`. The newest date in
   a file name wins. With no such file the planner builds without sales.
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

## Places

`places.json` maps place names to London List areas, and lists places outside
London with a centre point. A name starting with `!` (such as `!victoria`) only
counts when the text also says London. Add names here when a shoot or post isn't
being picked up.
