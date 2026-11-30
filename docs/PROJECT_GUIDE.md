# Sage's Lesson Den: project guide

This is the full explanation of how the Lesson Den works, why it is built the way it is, and how to make another one (for example, a second Den for another child). It is written so that a person, or a future Claude Code session, can pick the project up cold.

If you are a Claude Code session starting new work on this repo or building a copy: read this whole file first, then `AGENTS.md`.

Contents

1. [What the app does](#1-what-the-app-does)
2. [How it was made (history)](#2-how-it-was-made-history)
3. [Tech stack and file map](#3-tech-stack-and-file-map)
4. [The plan data](#4-the-plan-data-libschedulejson)
5. [Ids: the one rule you must not break](#5-ids-the-one-rule-you-must-not-break)
6. [Saving and syncing check-offs](#6-saving-and-syncing-check-offs)
7. [The screens](#7-the-screens-componentsdentsx)
8. [Look and feel](#8-look-and-feel)
9. [The plan generator](#9-the-plan-generator-handoffscripts)
10. [Running, deploying, and hosting](#10-running-deploying-and-hosting)
11. [Building a Den for another child](#11-building-a-den-for-another-child)
12. [Prompt to start a future Claude session](#12-prompt-to-start-a-future-claude-session)
13. [Checklist before calling a change done](#13-checklist-before-calling-a-change-done)
14. [Gotchas and lessons learned](#14-gotchas-and-lessons-learned)

---

## 1. What the app does

The Lesson Den is a small website that tells one homeschool student (Sage, 4th grade) exactly what to do each school day and lets them tick each item off. Ticks are saved online, so the tablet and the MacBook always show the same thing.

Each school day lists, in five coloured sections:

| Section | Where the items come from | Example |
|---|---|---|
| Math | IXL Arizona Grade 4 math skill plan | "Add mixed numbers with like denominators" (IXL L9M) |
| Language Arts | IXL Arizona Grade 4 ELA skill plan | "Spell multisyllabic words" (IXL VZF) |
| Science | All of IXL Grade 4 science (126 skills, includes the 19 in the Arizona plan; switched Nov 30, 2026) | "Identify magnets that attract or repel" (IXL RBM) |
| Social Studies | IXL Grade 4 social studies (IXL has no Arizona plan) | "Region profile: the Southwest" |
| Reading & Writing | Made-up tasks, not IXL | Read Warrior Cats 30 min; weekly writing prompt; monthly book report |

The plan for 2026-27:

- **Calendar:** Mesa Public Schools 2026-27. 112 school days, Mon Nov 23, 2026 to Thu May 27, 2027. No school on Nov 11, Nov 25-27, Dec 18 to Jan 1, Jan 18, Feb 15, Mar 8-12, Mar 26 and May 31. Early-release days count as school days.
- **Only unfinished skills.** Sage's IXL account on Nov 22, 2026 showed 64 math and 48 ELA skills already done, so the plan holds 186 math + 152 ELA + 126 science + 123 social studies = **587 IXL lessons**, about 5.2 per day (6 on Mon/Tue/Fri, 4-5 on Wed/Thu). Science was the 19 Arizona plan skills until Nov 30, 2026, when it became all of Grade 4 science; the days up to then were kept as they were (see "Frozen days" in section 9).
- **Reading & Writing:** 112 daily reading items, 24 weekly writing prompts (last school day of each week), 6 monthly book reports (last school day of Dec through May). 142 in all.

Three tabs:

- **Today:** greeting, cat mascot, progress bar with a little cat walking along it, the day's five sections, and a "Work ahead" fold-out with the next school day. On a day off it says why ("Winter break") and shows the next school day.
- **Catch-up:** every unticked item from earlier days, oldest first, with "Mark all done" per day. The tab shows a badge with the count.
- **Week:** Mon-Fri cards for any week (Back / This week / Next), each with its items, a Done / N missed / Today tag, and "Mark all done".

There is no sign-in. Anyone with the web address can see and tick items, so keep the address private.

A picture of the target look is in `handoff/reference/today-screenshot.png`.

## 2. How it was made (history)

Knowing the history explains why some files exist.

1. **Claude chat artifact.** The design and the first plan (450 lessons, Oct 2026 to Mar 2027) were worked out in a claude.ai chat as a single HTML page (an "artifact"). The chat also scraped the IXL skill lists and wrote the Python that spreads lessons over the calendar.
2. **Ported to Next.js** (first commit). The artifact became this Next.js app so it could be hosted on Vercel with a real database. Commit `f22feef` (PR #1) added the iOS home-screen icon.
3. **Second plan from the chat** (PR #2). Back in the chat, the plan was rebuilt: switched to the Mesa calendar, removed skills Sage had already finished, added Science, Social Studies and Reading & Writing. The chat produced a "handoff" zip with the new data, a working reference artifact, a screenshot and the generator scripts. A Claude Code session applied it to this repo. The zip's contents live in `handoff/`.

The pattern that worked well: **design and plan in a claude.ai chat with an artifact, then hand off to Claude Code** with a `HANDOFF.md` that says "where the repo was / where it is now / tasks / constraints". `handoff/HANDOFF.md` is a good model to copy.

## 3. Tech stack and file map

- **Next.js 16** (App Router) with **React 19** and **TypeScript**. Note: Next 16 differs from older versions. `AGENTS.md` asks agents to read `node_modules/next/dist/docs/` before writing Next-specific code.
- **Upstash Redis** (through the Vercel Marketplace) stores check-offs. In local development, a JSON file is used instead.
- **Vercel** hosts it.
- No CSS framework, no UI library, no auth. Fonts: Fredoka (headings) and Nunito (body) from Google Fonts.

```
app/
  layout.tsx            Page shell: <title>, description, theme colour, Google Fonts
  page.tsx              Renders <Den />
  globals.css           All styles and colour tokens (light + dark)
  api/progress/route.ts GET / POST check-offs; rejects ids not in the plan
  manifest.ts           Web app manifest (name, icon) for "Add to Home Screen"
  icon.svg              Browser tab / Android icon (the cat)
  apple-icon.tsx        180x180 PNG icon generated for iOS home screen
components/
  Den.tsx               The whole UI: tabs, Today / Catch-up / Week views, rows, hero
  Cat.tsx               The cat mascot SVG; moods: open, happy, sleepy
lib/
  schedule.json         THE PLAN: one entry per school day (generated, see section 9)
  schedule.ts           Types, SUBJECTS table, lessonsOf(), ALL_IDS, codeLabel(), focusOf()
  dates.ts              Date helpers (local time), mondayOf(), offLabel() day-off names
  store.ts              Server-side storage: Upstash Redis set, or .data/done.json in dev
  useProgress.ts        Client hook: optimistic ticks, offline queue, 20 s polling
handoff/
  HANDOFF.md            The chat-to-Code handoff brief used for PR #2
  data/                 Source lists from IXL + what Sage had finished + generated schedule
  scripts/build2.py     The plan generator
  scripts/schedule_old.py  Holds IXL category order lists (read by build2.py)
  reference/            Single-file artifact version of the UI + target screenshot
docs/PROJECT_GUIDE.md   This file
```

How a tick travels:

```
tap paw box ─► Den.onToggle ─► useProgress.toggleMany
                                  │  1. update screen right away (optimistic)
                                  │  2. remember in localStorage "pending" queue
                                  ▼
                          POST /api/progress { ops: [{ id, on }] }
                                  │  route.ts checks every id is in ALL_IDS
                                  ▼
                          store.applyOps ─► Redis SADD / SREM on "sage-den:done"
                                  │
                                  ▼  returns full done list; client clears queue
```

## 4. The plan data (`lib/schedule.json`)

An array with one object per **school day** (days off are simply absent):

```jsonc
{
  "d": "2027-02-26",      // date, YYYY-MM-DD (local)
  "n": 54,                // school-day number, 1..112 (shown as "Day 54 of 112")
  "w": "Fri",             // weekday, for reference only
  "m": [["L9M", "Add mixed numbers with like denominators", "Mixed Numbers & Fraction Word Problems"]],
  "e": [["VZF", "Spell multisyllabic words", "Spelling: Common Words, Affixes & Sight Words"]],
  "s": [],                // science, same shape; empty on days with none
  "h": [["region-profile-the-southwest", "Region profile: the Southwest", "Regions of the United States"]],
  "r": [                  // reading & writing: [id, text, tag]
    ["read-2027-02-26", "Read your Warrior Cats book for 30 minutes", "Daily reading"],
    ["write-2027-02-26", "Weekly writing: ... Describe your favorite scene ...", "Weekly writing"],
    ["report-2027-02", "Submit your February book report", "Monthly book report"]
  ]
}
```

- `m`, `e`, `s`, `h` rows are `[code, lesson name, IXL category, IXL path]`. The path (for example `/math/grade-4/place-value-word-problems`) makes the "Open in IXL" link and is optional; it comes from `handoff/data/ixl_paths.json` (section 9). Math/ELA/science codes are IXL "permacodes" (3 characters). Social studies has no permacode on IXL, so the code is the skill's URL slug.
- The category is shown as the "focus" line next to each section title (for example "Regions of the United States").
- `r` rows are `[id, text, tag]`. The tag is shown under the text.

`lib/schedule.ts` turns a day into a flat list of `Lesson` objects `{ id, subj, code, name, cat }` with `lessonsOf(day)`, driven by the `SUBJECTS` table:

```ts
export const SUBJECTS = [
  { key: 'm', subj: 'Math',    prefix: 'm-', title: 'Math',              cls: 'math' },
  { key: 'e', subj: 'ELA',     prefix: 'e-', title: 'Language Arts',     cls: 'ela'  },
  { key: 's', subj: 'Science', prefix: 's-', title: 'Science',           cls: 'sci'  },
  { key: 'h', subj: 'Social',  prefix: 'h-', title: 'Social Studies',    cls: 'soc'  },
  { key: 'r', subj: 'Read',    prefix: '',   title: 'Reading & Writing', cls: 'read' },
];
```

Every view loops over `SUBJECTS`, so **adding or removing a subject is: add a key to the JSON, add a row here, add CSS colours** (section 8). Nothing else hard-codes subject names, apart from two small special cases: Reading & Writing hides the focus line, and `codeLabel()` picks the small grey text under each row (`IXL <code>`, `IXL social studies`, or the reading/writing tag).

## 5. Ids: the one rule you must not break

Every tickable item has a string id, and **the saved progress is nothing but a set of these ids**:

| Kind | Id | Example |
|---|---|---|
| Math | `m-<IXL code>` | `m-L9M` |
| Language Arts | `e-<IXL code>` | `e-VZF` |
| Science | `s-<IXL code>` | `s-RBM` |
| Social Studies | `h-<IXL slug>` | `h-region-profile-the-southwest` |
| Daily reading | `read-YYYY-MM-DD` | `read-2027-02-26` |
| Weekly writing | `write-YYYY-MM-DD` | `write-2027-02-26` |
| Monthly report | `report-YYYY-MM` | `report-2027-02` |

Rules:

- **Never rename an existing id format.** If you do, every tick already saved silently disappears from the screen. This is why math/ELA kept the `m-`/`e-` ids from the first plan when the second plan was made.
- Lesson ids are tied to the IXL skill, not the date. So when the plan is re-spread over new dates, ticks follow the lesson. Reading/writing ids are tied to the date, because "read today" is a different task each day.
- `ALL_IDS` (in `schedule.ts`) is built from every day in `schedule.json`. The API refuses any id not in it (HTTP 400 "Unknown lesson."), so random junk can't be written to the database. A consequence: an id that was saved but is no longer in the plan stays in Redis harmlessly and is just not shown.

## 6. Saving and syncing check-offs

**Server (`lib/store.ts`, `app/api/progress/route.ts`)**

- Storage is one Redis set, key `sage-den:done`. Ticking = `SADD`, unticking = `SREM`.
- Credentials come from environment variables. Either pair works:
  - `KV_REST_API_URL` + `KV_REST_API_TOKEN` (added automatically by Vercel's Upstash integration), or
  - `UPSTASH_REDIS_REST_URL` + `UPSTASH_REDIS_REST_TOKEN` (manual Upstash setup).
- With no Redis configured and `NODE_ENV` not production (that is, `npm run dev`), it uses `.data/done.json` (git-ignored). In production without Redis it refuses with a clear error. This is deliberate, so a misconfigured deploy fails loudly instead of losing ticks.
- `GET /api/progress` returns `{ done: string[] }`.
- `POST /api/progress` takes `{ ops: [{ id, on }] }` (1 to 500 ops) and returns the new `{ done }`. Responses are `no-store` so nothing is cached.

**Client (`lib/useProgress.ts`)**

- A tick shows instantly, then is sent. If sending fails, it waits in a queue in `localStorage` (`sage-den-pending-v2`) and is retried when the page regains focus, becomes visible, comes back online, or on the 20-second timer.
- The last known list is cached in `localStorage` (`sage-den-done-v2`) so the page draws immediately.
- The footer shows status: saved online / Saving... / can't reach (kept on this device).
- Every 20 seconds while visible, it re-reads the server so a tick on the tablet shows on the MacBook.

## 7. The screens (`components/Den.tsx`)

All in one client component. Main pieces:

- `LessonRow`: a `.lrow` wrapper holding a `<label>` (a visually hidden checkbox and the paw box, so the whole label is clickable, the checkbox is keyboard-operable, and screen readers read the lesson name) and, for IXL lessons, an "Open in IXL" link to that skill in a new tab. The link sits outside the label, so tapping it never ticks the lesson. Ticked rows get a green paw and strike-through.
- `SubjectSection`: coloured heading, focus line (categories in order), "n of m" count.
- `DaySections`: loops `SUBJECTS` for one day. `onlyOpen` hides ticked items (used by Catch-up).
- `Hero`: greeting, sub-line, progress bar with walking cat, "n of m checked off", "Purr-fect!" at 100%. When the last item of today is ticked, the cat does a little hop (`cheer`), skipped if the device asks for reduced motion.
- `TodayView`, `CatchupView`, `WeekView`: the three tabs.
- "Today" is the device's **local** date (`todayKey()`), read on the client after the page loads and again when the page becomes visible, so leaving the tablet open overnight rolls over correctly. On Saturday/Sunday the Week tab opens on the coming Monday.
- `offLabel(date)` in `lib/dates.ts` names days off (Veterans Day, Thanksgiving break, Winter break, MLK Day, Presidents Day, Spring break, Spring holiday, Memorial Day; "Starts ..." before the first day; "School year complete" after the last; otherwise "No school"). These dates are typed in by hand and must match the calendar used in the generator.
- Footer: sync status and links to the four IXL plans.

## 8. Look and feel

- Everything is in `app/globals.css`. Colours are CSS variables on `:root` with a dark set applied when the device is in dark mode (unless `data-theme="light"`) or when `data-theme="dark"` is set.
- Subject colours (text / soft background):

| Subject | Light | Dark |
|---|---|---|
| Math `--math` | `#3B4FC4` / `#E3E8FD` | `#9EAEFF` / `#2B3366` |
| Language Arts `--ela` | `#A82D63` / `#F9DFEA` | `#FF9AC1` / `#4A2540` |
| Science `--sci` | `#0B6E78` / `#D6F0F2` | `#6FD6DF` / `#1B4448` |
| Social Studies `--soc` | `#8A5200` / `#FBE9C6` | `#F2C26B` / `#4A3A18` |
| Reading `--read` | `#6A3FA3` / `#EADCF9` | `#C9A6F5` / `#3E2D5E` |

- Each subject needs two CSS rules, using its `cls` from `SUBJECTS`: `.subj.<cls> h3 { background: var(--x-soft); color: var(--x); }` and `.sublabel.<cls> { color: var(--x); }`.
- Theme: lavender background (`--bg #F4EFFA`), orange accent (`--accent #E9803A`), green for done (`--done #2E9E78`), orange tabby cat (`--fur`, `--fur-dark`, `--ear`).
- Accessibility kept throughout: real checkboxes, visible focus rings (`:focus-visible`), `role="tablist"`, `aria-live` on the main area, progress bar with `role="progressbar"`, reduced-motion support, layout works down to phone width.

## 9. The plan generator (`handoff/scripts/`)

The website never computes the plan. It only reads `lib/schedule.json`, which is made by `handoff/scripts/build2.py`. Re-running the script with the same inputs reproduces the current file exactly (checked Nov 30, 2026).

**Inputs** (`handoff/data/`):

| File | Format | What it is |
|---|---|---|
| `lessons.json` | `[{subject, category, code, name}]` | All 450 IXL Grade 4 math (250) and ELA (200) skills |
| `lessons_raw.txt` | `## Subject\|Category` then `CODE\|Name` lines | Same list in text form, as scraped |
| `sci_raw.txt` | `## Category` then `CODE\|Name` | All 126 IXL Grade 4 science skills, in the Grade 4 page's order (the 19 Arizona plan skills until Nov 30, 2026) |
| `ss_raw.txt` | `## A. Category` then `slug\|Name` | 124 IXL Grade 4 social studies skills |
| `done_math.txt`, `done_ela.txt` | comma-separated codes | Skills already finished (score + medal on IXL), as of Nov 22, 2026 |

Finished social studies skills are listed in `SS_DONE` inside `build2.py` itself (one as of Nov 22). Nothing in science was finished (checked again on Nov 30, 2026 from her Grade 4 science page), so there is no science done list.

**Frozen days.** `FREEZE_THROUGH` and `handoff/data/frozen_days.json` keep days already lived exactly as they were: their lessons are taken out of the streams and only the rest is spread after that date (set up Nov 30, 2026 when science grew to 126, so Nov 23, 24 and 30 did not change). To re-spread later, copy the newly past days from `lib/schedule.json` into `frozen_days.json` and move `FREEZE_THROUGH`.

**What the script does:**

1. Builds four ordered "streams" of remaining lessons. Math and ELA follow IXL's category order (`MATH_ORDER` / `ELA_ORDER`, taken from the **second** pair of lists in `schedule_old.py`), minus finished skills. Science and social studies follow the order in their raw files. Categories stay together.
2. Lists the school days from Nov 23, 2026 to May 27, 2027: weekdays minus the hard-coded days off.
3. Decides how many lessons each day gets. Weights are Mon/Tue/Fri = 10 and Wed/Thu = 7. A running total is rounded each day (cumulative rounding), so the totals add up exactly with no lumps.
4. Fills each day's slots one at a time, always from the subject that is **furthest behind its fair share** so far. All four subjects progress together and finish together.
5. Adds Reading & Writing: a daily reading task; on the last school day of each week, a writing prompt cycling through 8 prompts; on the last school day of each month (except November), a book report.
6. Adds each lesson's IXL path from `../data/ixl_paths.json` (made by `ixl_paths.py` from saved IXL Grade 4 pages and Arizona Grade 4 plans; see the top of that script). Codes without a path just get no link.
7. Writes `../data/schedule.json` and prints a summary (lessons per weekday, task counts, report dates, average per day).

**To re-run it** (for example, when Sage falls behind and the rest of the year needs re-spreading):

1. On IXL, note which skills are now finished. Update `done_math.txt` and `done_ela.txt`, and `SS_DONE` in `build2.py`. Add a science done list the same way if needed.
2. Change the start date (`dt.date(2026,11,23)`) to the next school day, and the calendar if needed.
3. Run it from the scripts folder (it uses relative paths) and copy the result in:

```bash
cd handoff/scripts && python3 build2.py && cp ../data/schedule.json ../../lib/schedule.json
```

4. If the calendar changed, update `offLabel()` in `lib/dates.ts` to match.
5. Run the checks in section 13 and deploy.

Re-spreading from a later start date means earlier days drop out of the plan. Ticks on lessons stay valid because lesson ids follow the skill. Reading/writing items for removed dates vanish, which is fine for past days.

## 10. Running, deploying, and hosting

Local:

```bash
npm install
```

```bash
npm run dev
```

Open http://localhost:3000. Ticks go to `.data/done.json`.

Production build check:

```bash
npm run build
```

Deploying (first time):

1. Push the repo to GitHub.
2. Vercel: **Add New > Project**, pick the repo, **Deploy**.
3. Vercel project **Storage** tab: add **Upstash Redis** (Marketplace), create a free database, connect it to the project. This sets `KV_REST_API_URL` / `KV_REST_API_TOKEN`.
4. **Redeploy** so the app sees the database.
5. On the tablet: Share > **Add to Home Screen**.

After that, every merge to `main` deploys automatically (if the Vercel project is linked to `main`).

GitHub access for Claude Code: the repo belongs to the `chrisjannenga` account. Claude can push only when the Claude GitHub App is installed on that account with access to the repo, and the person working in the session has accepted their collaborator invite. A pending invite caused a 403 on push in the PR #2 session.

## 11. Building a Den for another child

The cleanest path is a **separate copy**: its own GitHub repo, its own Vercel project, its own Redis database. Then the two children's ticks can never mix, and each plan can change on its own.

### Step 1: gather the facts first (in a claude.ai chat is easiest)

Write these down before touching code. Every later step depends on them.

- Child's name, grade, and state (IXL skill plans are per state and grade).
- School calendar to follow: first day, last day, every day off with its name.
- Which subjects. For each, the IXL page that lists its skills (state skill plan if IXL has one, otherwise the general grade list). Example URLs for Arizona Grade 4: `https://www.ixl.com/math/skill-plans/arizona-mathematics-standards-grade-4`, `https://www.ixl.com/ela/skill-plans/arizona-english-language-arts-standards-grade-4`, `https://www.ixl.com/science/skill-plans/arizona-science-standards-grade-4`, `https://www.ixl.com/social-studies/grade-4`.
- The full skill list for each subject: code (or slug), name, category, in IXL's order. Save in the same text formats as `handoff/data/*_raw.txt`.
- Which skills are already finished on the child's IXL account.
- Daily load: lessons per day, and whether some weekdays are lighter.
- Non-IXL tasks: daily reading (which book), weekly writing prompts, monthly projects, anything else.
- Theme: the mascot/animal, colours, the app's name (for example "Max's Lesson Lair").

### Step 2: make the new repo

1. Create a new GitHub repo (for example `max-lesson-den`) and copy this repo's files into it (everything except `node_modules`, `.next`, `.data`).
2. Install the Claude GitHub App on the account that owns the new repo with access to it, so a Claude Code session can push.

### Step 3: change everything that is specific to Sage

| What | Where |
|---|---|
| Greeting "Good morning, Sage" | `components/Den.tsx` `greeting()` |
| Title "Sage's Lesson Den" | `components/Den.tsx` header `<h1>`, `app/layout.tsx` `metadata`, `app/manifest.ts` `name` / `description` |
| IXL footer links (state, grade) | `components/Den.tsx` footer |
| **Redis key** `sage-den:done` | `lib/store.ts` `KEY`. Must change if two Dens ever share one database |
| localStorage keys `sage-den-done-v2`, `sage-den-pending-v2` | `lib/useProgress.ts`. Change so the two apps never confuse each other on a shared browser |
| Package name | `package.json` `name` |
| Days off names and dates | `lib/dates.ts` `offLabel()` |
| Calendar, start/end, days off | `handoff/scripts/build2.py` |
| Book in the reading task, writing prompts, report rule | `handoff/scripts/build2.py` (`PROMPTS`, reading text, `lastofmonth` rule that skips the first month) |
| Subject list, ids, titles | `lib/schedule.ts` `SUBJECTS`, plus `build2.py` streams |
| Colours / mascot | `app/globals.css` tokens, `components/Cat.tsx`, `app/icon.svg`, `app/apple-icon.tsx` |
| Docs | `README.md`, this guide |

Useful search to find stragglers:

```bash
grep -rn -i "sage\|warrior\|arizona\|grade-4\|mesa" --exclude-dir=node_modules --exclude-dir=.next .
```

### Step 4: make the plan

1. Put the new skill lists and done lists in `handoff/data/` (same formats as section 9).
2. Update `build2.py`: calendar, start/end dates, `SS_DONE`, weights, streams for the chosen subjects, reading/writing tasks. If the subject categories differ, update `MATH_ORDER` / `ELA_ORDER` in `schedule_old.py`, or put the category order lists directly into `build2.py`. Every category in the data must appear in the order list, or its lessons are silently dropped. The final `assert` in `build2.py` only checks that all of each stream was scheduled.
3. Run it, copy `schedule.json` into `lib/`, and read the printed summary: total lessons, per-weekday counts, report dates.
4. If the subjects changed, update `SUBJECTS`, `codeLabel()`, CSS tokens, and the footer links to match.

### Step 5: verify and deploy

Run the checklist in section 13, then deploy as in section 10 with a **new** Vercel project and a **new** Upstash database.

### If one app for both children is ever wanted instead

That is a bigger change: a child picker, a schedule per child, and the child's name in every id or Redis key (for example `den:<child>:done`). Two separate copies are simpler and safer.

## 12. Prompt to start a future Claude session

Paste this into a new Claude Code session opened on the new repo (fill in the brackets). Attach or commit the skill lists and a filled-in "facts" list from step 1 of section 11.

```
This repo is a copy of Sage's Lesson Den, a daily IXL lesson tracker. Read docs/PROJECT_GUIDE.md fully, then AGENTS.md, before changing anything.

Turn it into [CHILD]'s Lesson Den for [GRADE] grade in [STATE]:
- Follow section 11 of the guide. Change every Sage-specific item in the step 3 table, including the Redis key and localStorage keys.
- Calendar: [first day] to [last day]. Days off: [list with names].
- Subjects and IXL sources: [list with URLs]. Skill lists are in handoff/data/ [file names]. Already finished: [files].
- Load: about [N] lessons/day, lighter on [days].
- Reading & writing: [book], weekly prompts [yes/no], monthly report [rule].
- Theme: [animal/mascot, colours, app name].
Regenerate lib/schedule.json with handoff/scripts/build2.py, update offLabel(), keep the id scheme from section 5, then run every check in section 13 and show me a screenshot of Today for a day with all sections.
```

## 13. Checklist before calling a change done

1. `npx tsc --noEmit` and `npm run build` both pass.
2. `npm run dev`, then check the API:

```bash
curl -s localhost:3000/api/progress
```

```bash
curl -s -X POST localhost:3000/api/progress -H 'content-type: application/json' -d '{"ops":[{"id":"m-L9M","on":true}]}'
```

   Post one id of each kind (`m-`, `e-`, `s-`, `h-`, `read-`, `write-`, `report-`) and expect 200. Post a made-up id and expect 400 "Unknown lesson.".
3. Look at the screens on a chosen date. The page uses the device clock, so in Playwright fake it:

```js
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 980, height: 900 } });
  await p.clock.setFixedTime(new Date('2027-02-26T09:30:00'));
  await p.goto('http://localhost:3000/');
  await p.waitForSelector('.subj');
  await p.screenshot({ path: 'today.png', fullPage: true });
  await b.close();
})();
```

   Check Today, Week and Catch-up: all sections present, catch-up badge counts, "Mark all done" works, Work ahead opens, a day off shows the right name.
4. Delete `.data/done.json` afterwards so test ticks don't linger (it is git-ignored anyway).
5. Python sanity check of a new `schedule.json`: number of days, lessons per subject, and that all ids are unique.

## 14. Gotchas and lessons learned

- **Ids are forever** (section 5). Plan changes are safe; id format changes are not.
- **Days off live in two places:** the generator (which days have lessons) and `offLabel()` (the names shown). Keep them in sync.
- **"Today" is the device's clock**, not the server's. A tablet set to the wrong date shows the wrong day.
- **The production build refuses to run without Redis**, on purpose. "Can't reach the saved list right now" in the footer on the live site means the database isn't connected, or the project wasn't redeployed after connecting it.
- **Run `build2.py` from `handoff/scripts/`.** It uses relative paths. `schedule_old.py` is not run on its own: `build2.py` reads its category lists. Its first lines point at a path from the original chat and would fail if run directly.
- **Old saved ids are harmless.** Ids no longer in the plan stay in Redis but are ignored.
- **Social studies has no IXL code**, so its id is the URL slug and its row says "IXL social studies".
- **Next.js 16 is newer than most training data.** Check `node_modules/next/dist/docs/` for anything framework-specific (`AGENTS.md` says the same).
- **Claude-chat artifact vs. this app:** the artifact in `handoff/reference/` saves ticks with the claude.ai artifact database, not Redis. Copy its rendering and styling, never its storage code.
- **Pushing from Claude Code** needs the Claude GitHub App on the repo owner's account and an accepted collaborator invite.
