# Full-screen Shorts (the style that replaced the template reels, Dec 2026)

Why: the template reels lost 86% of viewers in the first seconds (logo, web address, tiny web page). These open on the action.

## Rules
1. **The payoff is on screen at 0.0 s.** Mate landing, queen gone, a surprising fact. No logo, link, "free tool" or intro.
2. **Teach one thing** in 22-32 seconds. 9-13 captions. Short spoken sentences, one idea each.
3. Shape: hook -> rewind/why -> the key moment -> the fix or the twist -> one closing line.
   **Closing line for CHESS Shorts (James, 18 Dec 2026: the first one had 1,600 views and no follows): it asks for the follow.** Don't say "Drill the ... free, on my site" any more; the end card already shows the free trainer and the address. The older jobs (caro-kann-mate, legals-mate) still have the old line: don't copy it.
   English, last caption: say "Follow me for a new trap every day." / show `Follow for a new<br><b>trap every day</b>` (if the topic isn't a trap: "a new chess idea every day"). James changed "every week" to "every day" on 18 Dec 2026, when the English chess Shorts went daily. jobs/short-legals-mate.json keeps "every week": don't copy that line.
   Other languages don't come out daily, so never promise "every day" or "every week" there: the natural equivalent of "Follow me for more chess traps." (two short lines on screen, second one gold).
   Classroom Shorts keep their own closing line.
4. Logo and web address only on the end card (last caption).
5. On-screen text is the caption ("show"): at most 2 short lines, one word or phrase coloured. `<b>` gold = key, `<i>` red = danger, `<u>` green = the fix. It may be shorter than what is said.
6. Title for YouTube: the trap or the question, under 60 characters. Never "Free ... interactive tool" or #Shorts.
7. Facts and moves must be right. Chess lines come from the site's own pages, are replayed by the builder (an illegal move or false # stops the build) and the "fix" is engine-checked.

## Making one
`jobs/short-<topic>.json` (English) or `jobs/short-<topic>-es|fr|el.json`, with `"format": "short"`. Pushing it builds the video like any other job
(only the jobs in the LAST commit of a push are built). Test first, silent, with a contact sheet:

    python3 shorts/make_short.py jobs/short-x.json --silent --sheet /tmp/sheet.jpg      (add --out /tmp/x.mp4 for a film, or --at 3.5,12.9 for frames at those caption times)

Common fields: slug, format, scene, lang, voice_id, captions `[{"say","show"}]`, pauses (caption numbers followed by a 0.3 s breath), endcard.
**Timing:** `"cap": 3.5` means halfway through caption 3 (from 0); `"plus"` adds seconds. Nothing is in fixed seconds, so other languages re-time themselves.

### Scene "chess" (see jobs/short-caro-kann-mate.json and jobs/short-legals-mate.json)
- `lines`: named move lists in SAN from the start; add ! ? ?? to a move to show it. `orient`: white or black at the bottom (the side being taught).
- `play`: `{"cap","to":"main:11"}` = position after 11 half-moves. `"from"` when jumping between lines or for the opening shot; `"run":"main:1:7","step":0.2` plays several quickly; `"hit":true` = boom and shake (the mate); `"quiet":true` = no knock (rewinds).
- First `play` item: the key move itself, `"plus":-0.12`, `"hit":true`, so frame 0 is mid-move.
- `"quake": 2.4` on a `hit` play item = a full earthquake for that many seconds: cracks run out from the square, the frame shakes, the pieces rattle, low rumble. For the one or two biggest moments only.
- `evals` (optional): `{"main": [start, after move 1, ...]}`, numbers from White's side or "M5" for mate in 5. Shows an evaluation bar above the board and the score beside the move. See jobs/short-dragon-queen-f6.json (one of James's own games: never put the opponent's or club's name in a job, caption or title).
- `marks`: arrow (from, to, color), badge (sq, text, color), glow (red king), square (sq, color), shake (sq); each with `cap` and `end`.
- `cam`: `{"cap","on":"e7","zoom":1.4}`. Zoom 1 = whole board. Zoom for the key moment only, and keep every piece being talked about in view.
- `endcard`: `{"cap": <last caption>.15, "title": "Free ...<br>trainer"}`

### Scene "seasons"
Captions must keep the same 11-part order as jobs/short-seasons.json. Text on the picture is in `labels`.

### Scene "electrons"
Captions must keep the same 10-part order as jobs/short-slow-electrons.json (snail, one hour, bulb, full wire, switch, marbles, push, speed, crawl, close). Text on the picture is in `labels`. Figures: 1 A in 1 mm² copper = 0.075 mm/s = about 26 cm an hour; the signal goes at 50-99% of light speed.

## Old template reels are paused (James, 19 Dec 2026)
The new Shorts got 4,600-7,200 Instagram views each; the old template reels got about 115. Every unposted old one (video file name WITHOUT "short-") is on hold: Status "Paused" in the Social Post Queue and "Draft" in Manual posts. Never approve, release, schedule or make one, in any language, unless James asks. The daily release below is only for rows whose video file name contains "short-".

## Stagger between languages (James, 18 Dec 2026)
All languages share the same accounts, so a translation posted straight after the English looks like a repeat to followers. Each topic therefore goes out one language at a time, at least a week apart: English first, then Spanish, then French, then Greek.

**Earliest date** for a translation, counted from the English row's Run date in the Social Post Queue: Spanish +8 days, French +15, Greek +22 (the extra day is because English goes out the day after it is made). Never earlier than tomorrow. A language that doesn't exist for the topic leaves its week empty; don't pull the next one forward.
- Social Post Queue: Run date = the earliest date. Make's foreign-language slots ignore an Approved row until its Run date arrives. English rows keep Run date = today.
- Manual posts (TikTok and Pinterest): Post date = the earliest date and Status "Draft", NOT "Ready". The TikTok and Pinterest task takes every Ready row at once, whatever its date. English rows are "Ready" as before.

**Daily release** (done by the Chess Shorts task, for classroom and chess): turn Draft translations into Ready two days before their Post date, after checking that the English has really gone out.

## Other languages
Copy the English job, translate say/show (same number of captions, same order, same colours), labels and endcard title, set lang and voice_id.
Spanish Beatriz lGu3I0dvQCUf83ah6SoC · French Lucie YxrwjAKoUKULGd0g8K9Y · Greek Christina TaxceJVmw8PImjbbbz3w · English: Daniel onwK4e9ZLuTAKqWW03F9 (temporary, James, 29 Dec 2026: the James voice uf4Zsx78fMgPxfa98cUf is a professional voice and ElevenLabs blocks it on the Starter plan, so use Daniel in every new English job until James says otherwise, even though the older jobs still carry the James ID; Daniel reads more slowly, about 11 characters a second, so keep all the "say" text of a Short under about 350 characters to stay inside 32 seconds).
Moves on the board stay in English letters (Nf3), as on the website; say piece names in the language. English voice spellings: say "Nighdorf", "Rooie Lopez" (spell them normally in "show").

## Making a new classroom scene
Each classroom topic gets its own animation: `shorts/scenes/<topic>.html`. Copy seasons.html's skeleton. It must:
- load short.css and lib.js, have `#cap` (the caption area, top 92-228 px) and an `#end` card, and work at 540 x 960 (drawn at double size);
- define `init(job, times)` -> `{sounds: [[seconds, "knock"|"pop"|"whoosh"|"boom", loudness 0.15-0.4], ...]}` and `seek(t)`, which draws the whole frame for time t from scratch (no timers, no CSS animation, no randomness that changes between frames);
- time everything with `cue(caption number + fraction, extra seconds)`, never fixed seconds, so translations re-time themselves;
- keep every word on the picture in `job.labels`, so it can be translated, with room for text 40% longer than the English;
- keep the action between y = 240 and y = 770 (YouTube covers the bottom, and the right edge below the middle);
- be one big, real-looking thing that moves, filling the width. Never a web page, a frame, a wall of text or a tiny diagram. Draw it in canvas or SVG; no AI pictures, no stock photos, no characters.
- For Greek, set the end card font to Inter (Baloo 2 has no Greek letters).
Fact-check every claim and every picture (angles, sizes, which side is lit). Choose the surprising true thing about the topic as the hook, not "What is ...?".
Watch translated captions for changed meaning: the first Spanish draft said the north "moves away from" the Sun, which was the myth the video was correcting.
