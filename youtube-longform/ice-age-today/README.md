# Project: What If the Ice Age Came Today? (started — continue from here)
19-minute illustrated explainer, 16:9. Source: the user's production pack (Dec 5, 2026).

| Piece | Status | Detail |
|---|---|---|
| Script | Done | 15 chapters, ~3,100 words, fact-checked → `script-from-pack.txt`, `sources-from-pack.txt` |
| Narration | Done | Marcus (ElevenLabs), 15 chapter takes, 18 min 27 s of voice; full track with gaps 19 min 12 s (audio files are with the user — add them to `vo/`) |
| Captions | Done | 487 lines .srt (with the user — add to this folder) |
| Animated templates | Done | Title, chapter card, time stamp, rule card, year counter, big stat, NO stamp, rules recap, end card |
| Image prompt pack | Done | `image-prompts.csv`: 77 prompts (3 done in the test scene: P01, R01, S00a), 74 to generate |
| Images | To do | Generate in Gemini with the style sheet attached (rules/LONGFORM-BIBLE.md §4) |
| Final edit and render | To do | Key out magenta, animate per chapter, render 1920x1080, concatenate, mix, mux |

Hero (verbatim in every Hero prompt): large round white head with a thin dark outline, small black oval dot eyes, simple mouth, thin dark stick-line body, mustard-yellow knit beanie with a folded cuff, short teal knitted scarf.
Palette: dusty lavender, warm peach, cream, navy blue, icy blue.

## Next steps (PIPELINE-CHECKLIST from step 7)
1. Put the 3 existing images, the style sheet, `vo/full.wav` (or the 15 chapter takes) and the .srt in this folder.
2. Generate the 74 images in batches of ~10 (`status` column = todo), name each by ID, check each for text artefacts and an off-model hero.
3. Per chapter: edit plan keyed to the narration, render, send for review.
4. Concatenate, master at -14 LUFS (`audio-studio/master.sh vo/full.wav sfx.wav mix.wav 1152`), mux, upload with `packaging.md` + `chapters.txt`.
5. Optional: 3 Shorts spin-offs (SCRIPT-MASTER-PROMPT Stage 7) — strongest picks: 1816 Year Without a Summer (ch. 3), Chicago under a kilometer of ice (ch. 6), sea level −120 m / Doggerland (ch. 7).
