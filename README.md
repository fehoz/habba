# habba
*A week on one screen, a row for every habit you are trying to keep, and a number that tells you how many days in a row you have shown up.*

habba is a desktop app for people who want a habit tracker without an account, a phone, or a subscription. It is a grid. Habits run down the left, the seven days of a week run across, and a click on a square marks that day done.

---

## Why a grid

Most tracking apps bury the one thing you care about, which is whether you did the thing today, under charts, badges and reminders. habba shows a single Monday-to-Sunday week and nothing more. You see at a glance which days you missed and how long the current run is. If you want to look further back, the arrow buttons walk you week by week.

## Using it

Press **Add habit** (or Ctrl+N), type a name such as "Read 20 pages" or "Stretch", and a new row appears. Click any square in the row to mark that day. Click it again to take the mark away. Squares for days that have not happened yet are greyed out, so you cannot tick Thursday on Monday.

Two numbers sit at the end of each row:

- **Streak** is the count of consecutive checked days ending today. If today is still empty, the count is taken from yesterday backwards, so a streak that is alive but not yet ticked for the day does not show as zero in the morning. Miss a full day and it drops to zero.
- **Best** is the longest run ever recorded for that habit, wherever it falls in the calendar.

Both numbers are computed from the complete history, not just the week on screen.

### Moving around

The `<` and `>` buttons move one week back or forward, and **This week** jumps home. Weeks always start on Monday. Going forward past the current week is allowed, but you will only see disabled squares there.

### Managing habits

Click a habit's name to select it; the selected name turns bold. Then:

- **Rename** changes the label and keeps the history.
- **Delete** asks first, then removes the habit and every check mark it ever had.

Names are limited to 40 characters, and two habits cannot share a name (case is ignored).

## Keys

| Key | Does |
|---|---|
| Ctrl+N | New habit |
| Left / Right | Previous / next week |
| Home | Back to the current week |
| Up / Down | Move the selection through the habits (wraps around) |
| Space | Toggle today for the selected habit |
| F2 | Rename the selected habit |
| Delete | Delete the selected habit (asks first) |
| Ctrl+Q | Save and quit |

A reasonable daily routine with only the keyboard: open habba, press Down to select the first habit, press Space, press Down, press Space, and so on.

## Installing

Python 3.8 or later and tkinter are the only requirements. Then:

```
python3 app.py
```

From the release bundle it is `python3 habba.pyz`. Nothing else to install.

## Your data

Everything is saved in `habits.json`, rewritten after each change:

- Linux and macOS: `~/.config/habba/habits.json`
- Windows: `%APPDATA%\habba\habits.json`

The format is easy to read. It is a list of objects, each with a `name` and a `days` list of ISO dates such as `"2026-12-17"`. If you want to backfill history from an old notebook, you can add dates there by hand while the app is closed. Entries that are not valid dates are ignored when computing best streaks. A corrupted file is treated as empty, so back it up if the history matters to you.

## A sample week

To give the numbers some context, imagine a habit called "Walk 30 min" that has check marks on Monday, Tuesday and Wednesday of this week, plus the previous Friday, Saturday and Sunday. If today is Wednesday and you have ticked it, the streak reads 6, because six consecutive days end today. If Wednesday is still empty, the streak reads 5 until you tick it. Suppose you then skip Thursday entirely: on Friday morning the streak shows 0, since neither today nor yesterday is checked. The Best column will still read 6, which is the longest run you have ever had for that habit.

Because every habit carries its own list of dates, one habit never affects another. A very strong streak on "Drink water" has no bearing on "Floss".

## Tips for sticking with it

- Keep the list short. Three to five habits are easier to look at every day than fifteen.
- Name habits as actions you can finish, not as intentions. "Write 100 words" is easier to tick honestly than "Be creative".
- Leave habba open in a corner of the screen or pin it to your startup items so the grid is always in view.

## Honest limits

- Daily habits only. There is no "three times a week" target and no skip-day concept, so a day off breaks the streak.
- No reminders or notifications. The app does nothing when it is closed.
- Weeks start on Monday and that cannot be changed.
- Dates come from the computer's clock and local time zone. Travelling across zones near midnight can make "today" shift.
- Nothing is synced. If you use two machines, you will have two histories.
- Habit order is the order you created them; there is no drag-and-drop reordering.
- Notes per day are not supported.

## Frequently asked

**I forgot to tick yesterday. Can I fix it?**
Yes. Past days in the current or earlier weeks can be clicked, and the streak recalculates immediately.

**Why does my streak show 5 when I have not ticked today?**
Because the run through yesterday is still intact and you have until midnight to extend it.

**Does it work offline?**
It never touches the network.

**Can I export my history?**
Copy `habits.json`. It is plain JSON that a spreadsheet import or a short script can read.

## What might come next

1. Reordering habits.
2. Weekly targets (for example, "4 of 7").
3. A month view.
4. CSV export.
5. A setting for the first day of the week.

## License

MIT, see LICENSE.
