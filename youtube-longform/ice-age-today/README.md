# Project: What If the Ice Age Came Today? (started — continue from here)
19-minute illustrated explainer, 16:9. Source: the user's production pack (Dec 5, 2026).

| Piece | Status | Detail |
|---|---|---|
| Script | Done | 15 chapters, ~3,100 words, fact-checked → `script-from-pack.txt`, `sources-from-pack.txt` |
| Narration | Done — in `vo/` | 15 chapter takes `vo/chNN.mp3` (ElevenLabs v4, voice 3H55HGnNE1XjYxigHSAS, 18 min 27 s) pulled from the ElevenLabs flow "Ice Age full video narration"; `vo/full.mp3` = all takes placed at the chapter timestamps, 19:12 (raw, -28 LUFS — master to -14 at the end) |
| Captions | Rebuilt — `captions.srt` | 334 cues rebuilt from the script and the real pauses in each take (timing estimated, like the original); YouTube auto-sync with the script is the fallback |
| Animated templates | Done | Title, chapter card, time stamp, rule card, year counter, big stat, NO stamp, rules recap, end card |
| Image prompt pack | Done | `image-prompts.csv`: 77 prompts, 74 to generate |
| Style sheet + test images | Done — in `images/` | `style-sheet.png` (attach to every batch), `P01.png`, `R01.png`, `S00a.png` (Higgsfield, Nano Banana) |
| Images | To do | Generate in Gemini with the style sheet attached (rules/LONGFORM-BIBLE.md §4) |
| Final edit and render | To do | Key out magenta, animate per chapter, render 1920x1080, concatenate, mix, mux |

Hero (verbatim in every Hero prompt): large round white head with a thin dark outline, small black oval dot eyes, simple mouth, thin dark stick-line body, mustard-yellow knit beanie with a folded cuff, short teal knitted scarf.
Palette: dusty lavender, warm peach, cream, navy blue, icy blue.

## Next steps (PIPELINE-CHECKLIST from step 7)
1. (Done) Narration, captions, style sheet and test images are in this folder.
2. Generate the 74 images in batches of ~10 (`status` column = todo), name each by ID, check each for text artefacts and an off-model hero.
3. Per chapter: edit plan keyed to the narration, render, send for review.
4. Concatenate, master at -14 LUFS (`audio-studio/master.sh vo/full.wav sfx.wav mix.wav 1152` with `vo/full.mp3`), mux, upload with `packaging.md` + `chapters.txt`.
5. Optional: 3 Shorts spin-offs (SCRIPT-MASTER-PROMPT Stage 7) — strongest picks: 1816 Year Without a Summer (ch. 3), Chicago under a kilometer of ice (ch. 6), sea level −120 m / Doggerland (ch. 7).
