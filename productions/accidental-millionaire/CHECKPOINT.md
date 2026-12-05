# Checkpoint — The Man Who Became a Millionaire by Accident (B6)

## Locked choices (from user, 2026-12-05)
- Style: B6 · Dynamic Meme Animation, strict Sample 1 (Eiffel portrait V44) drawing/animation standard + 35-item matrix
- Topic: a guy who accidentally became a millionaire (original story, protagonist Gus Pickett)
- Voice: ElevenLabs "The Pharaoh 3" — account lists it as "The Pharaoh 3 - Youthful, fresh and dynamic", voice_id Qziuou6kCJ2R3w53L2Zs (the skill's name for it is "Energetic, Lively & Cheerful"; same Pharaoh 3 voice)
- Ratio: 16:9 landscape (YouTube long-form); captions Archivo Black, landscape layout needs its own native design + review
- Duration: ~20 min

## Done
- Environment: npm deps installed, Python venv (numpy/Pillow/OpenCV) at scratchpad venv, `doctor --style B6` all true
- Asset packs assembled (scratchpad/skill); project initialized here with `init --style B6 --ratio 16:9`
- script.md draft: 11 sections, ~2,870 spoken words / ~15,350 characters

## Costs measured (estimate_only, nothing charged)
- ElevenLabs balance: 29,235 credits left (starter plan, 31,615/month)
- Narration: 1 credit/character → full script ≈ 15,350 credits
- Images: gpt-image-2.5-sunburst ≈ 190 credits each (gemini-3.1-flash ≈ 406)
- After narration ≈ 13,900 credits left ≈ ~70 images at most, no retries
- Higgsfield: 10 credits (free plan) — not usable for this

## Progress (option B approved: preview first, full film after credit top-up)
- Script approved (script.md, ~2,870 words)
- Cold open narrated with Pharaoh 3: audio/cold-open-pharaoh3.mp3 (36.6 s), mixed to audio/cold-open-mix.wav (music Fluffing a Duck CC-BY, SFX, ambience; credits in audio/sound-credits.json)
- Gus painted (6 heads, 2 bodies) and bound as characters/gus (tools/build_gus.py); street/apartment/shop plates + duck props in art/layers
- scene.py: 13 shots for 0–36.6 s; draft-01 (0.5 scale) passes all 1,098 frames technically
- Repairs after draft review: s10 window push reframed (arm was clipped); duck summit so Gus sits ON the pile; shop offer gesture and s04 hands staged above caption band
- Limb weight vs V44 at matched head width: V44 arm ≈0.023×head, hand r ≈0.05×head; Gus 0.031 / 0.058 (slightly heavier, as standard wants)
- Native preview outputs/preview-01 (0–21.85 s) rendering

## Pending
1. Review preview-01 against the 35-item matrix, then show the user
2. User tops up ElevenLabs credits → narrate chapters 1–9 + closing (~14.8k chars), paint remaining cast/sets
3. Workflow tip: run with PYTHONPYCACHEPREFIX outside the project (run.py rejects __pycache__ reads)
