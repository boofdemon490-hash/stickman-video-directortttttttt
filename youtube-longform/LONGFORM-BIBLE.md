# LONG-FORM BIBLE — 12–20 minute 16:9 YouTube videos
Reference video: `projects/ice-age-today/` ("What If the Ice Age Came Today?", 19 min 12 s, 15 chapters, ~3,100 words, 77 pictures, 5 rule cards).

## 1. Structure (the shape that works)
| Part | Length | Job |
|---|---|---|
| 0. Cold open | 40–60 s | Hero inside one impossible moment, 2nd person. Time-stamp card. One stakes number. TITLE CARD read as a question. Promise of the journey. Honest "we're cheating" line for hypotheticals. |
| 1–9. Escalation chapters | 60–150 s each | One ladder step each (Day 1 → Week 1 → Month 1 → Winter 1 → Year 1 → Year 10–100 → Year 1,000…). Each: time-stamp card, a new problem, a real fact or precedent, a pull line at the end. |
| "Meanwhile" chapter(s) | 45–90 s | Widen the map: other places, other people, the other side. |
| Honest chapter | 90–120 s | "So let's be honest. Could this really happen?" NO/YES stamp + the real science. Builds trust; viewers comment on it. |
| Outro | 40–60 s | Callback to the cold-open image, rules recap card, one theme line, comment question, subscribe card. |

Pacing: ~150 words/min. 18 min ≈ 2,800–3,100 words. 1 picture per 15–20 s of narration. Never more than 25 s on one picture without a move, overlay or cut-in.

## 2. Retention devices (use every one)
- Hook before title: no channel intro, no "today we'll talk about".
- Open loops every 2–3 min ("Hold that thought. We'll come back to it.") and pay them off.
- Re-hook at every chapter start: new time stamp + new problem + new number.
- Pattern interrupts every 60–90 s: stat card, map, cross-section, year counter, NO stamp, hero reaction pose.
- Rule cards: 3–5 numbered, short, memorable; read aloud; recapped at the end.
- Visual variety: never the same visual type three times in a row (room → map → diagram → street).
- One mid-video "you" moment where the hero makes a personal decision (the map on the kitchen table).

## 3. On-screen cards (animated templates)
Title card · chapter card · time stamp · rule card · big stat · year counter · NO/YES stamp · rules recap · end card. Style: white heavy sans with dark outline, one red or gold accent word, slides/pops in 8–12 frames, holds ≥ 2 s, never covers the hero's face. Chapter cards double as the YouTube chapter markers.

## 4. Illustrated route — image prompt pack
- A style sheet image (hero + palette) is attached to every generation. Generate in batches of ~10 per chat.
- IDs: `P01…` hero poses, `R01…` props, `S<chapter><letter>` scenes (`S03b`). File name = ID (`S03b.png`).
- One hero line, used verbatim in every "Hero:" prompt (new hero per video; keep him identical within the video).
- Scene ending: clean 2D cartoon illustration, soft flat shading, subtle gradients, paper grain, crisp dark outlines, muted palette of 4–5 named colours, soft ambient light, 16:9 wide frame, no text/letters/logos/watermarks.
- Hero/Prop ending: centred, flat solid magenta #FF00FF background, no gradient/shadow/floor, no text → keyed out (`ffmpeg colorkey=0xFF00FF:0.3:0.1` or PIL) and animated separately.
- Maps and diagrams: "No labels" — text is added as animated cards (spelling stays correct, translatable).
- Budget: ~55–60 scenes, 12–16 hero poses, 3–6 props for 18 min; each reused with zoom/crop/overlay.

## 5. Animating the illustrated route
- Every shot moves: slow push/pull (Ken Burns 3–8 %), parallax between background, hero cut-out and foreground props, hero walk-in with a 2-frame bob, breath puffs, snow/dust particles, map elements growing (ice spreading, arrows drawing on).
- Transitions: dissolve while moving, match cut on a shape (window → window), or a chapter card. No plain hard cuts mid-chapter.
- Cards land on the word they show (use `words.json` timings).

## 6. Facts & trust
- Every claim is in the sources table (claim → source). Estimates are worded as estimates ("by many estimates", "about"). Hypothetical premises say they are hypothetical, once, early.
- No real brand logos, no real people's likeness, no real landmark depicted as destroyed without "-like" wording (a "Chicago-like skyline").

## 7. YouTube packaging (part of the deliverable)
- 5 titles (lead + A/B), under 60 characters, question or timeline form ("What If the Ice Age Came Back Tomorrow?").
- 3 thumbnails: hero reaction + one huge picture + 3–4 words (one accent word), readable at 160 px wide.
- Description (3–4 sentences, hook first), chapters list (0:00 first, every chapter ≥ 10 s), 10–15 tags, pinned comment = the outro question, sources.
- Captions: .srt from the recorded script; if timing drifts, upload the script text and let YouTube auto-sync.

## 8. Shorts spin-offs
3 Shorts per long video, each one chapter re-cut 9:16 (`FMT=portrait`), 800–900 character script, burned 2-word captions, end card "Full video on the channel".
