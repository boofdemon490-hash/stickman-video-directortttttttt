"""Mix original-speed narration + ducked music + story-timed SFX into audio/cold-open-mix.wav (36.6 s)."""
import json, shutil, subprocess, hashlib
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[1]
LIB = Path('/tmp/claude-0/s/682596844226/scratchpad/skill/assets/b-audio-library')
SR = 48000; DUR = 36.6; N = int(round(DUR * SR))
cat = {a['path']: a for a in json.loads((LIB/'catalog.json').read_text())['assets']}

def load(path):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'])
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

used = []
def sfx(rel):
    src = LIB/rel; dst = R/'audio/sfx'/Path(rel).name.replace(' ', '_')
    if not dst.exists(): shutil.copyfile(src, dst)
    if rel not in [u['path'] for u in used]:
        a = cat.get(rel, {}); used.append({'path': rel, 'id': a.get('id'), 'license': a.get('license'), 'title': a.get('title'), 'local': str(dst.relative_to(R))})
    return load(dst)

mix = np.zeros((N, 2), np.float32)
def place(x, t, gain_db=0.0, fade_out=None, max_len=None):
    g = 10 ** (gain_db / 20); s = int(t * SR)
    if max_len: x = x[:int(max_len * SR)].copy()
    if fade_out: 
        f = int(fade_out * SR); x[-f:] *= np.linspace(1, 0, min(f, len(x)))[:, None]
    e = min(N, s + len(x)); mix[s:e] += x[:e - s] * g

voice = load(R/'audio/cold-open-pharaoh3.mp3')[:N]
v = np.zeros((N, 2), np.float32); v[:len(voice)] = voice

# --- music: Fluffing a Duck, ducked by the actual voice envelope
music = load(LIB/'audio/music/bgm-fluffing-a-duck.mp3'); used.append({'path': 'audio/music/bgm-fluffing-a-duck.mp3', 'id': 'bgm-fluffing-a-duck', 'license': 'CC-BY-4.0', 'title': 'Fluffing a Duck', 'local': '(library, not copied)'})
m = np.zeros((N, 2), np.float32); m[:min(N, len(music))] = music[:N]
env = np.abs(v).mean(axis=1)
win = int(.25 * SR); k = np.ones(win) / win
env = np.convolve(env, k, mode='same'); env = env / (env.max() + 1e-9)
duck = np.clip(env * 3, 0, 1)
mgain = 10 ** ((-20 - 6 * duck) / 20)          # -20 dB bed, down to -26 dB under speech
fade = np.ones(N); fade[:int(.4 * SR)] = np.linspace(0, 1, int(.4 * SR)); fade[-int(1.2 * SR):] = np.linspace(1, 0, int(1.2 * SR))
# drop the music out for the record-scratch beat, back in on "He didn't plan"
gap = np.ones(N); a, b = int(17.25 * SR), int(18.45 * SR); gap[a:b] = 0.08; gap[b:b + int(.3 * SR)] = np.linspace(.08, 1, int(.3 * SR))
mix += m * (mgain * fade * gap)[:, None]

# --- ambience per location
street = sfx('audio/kresiek-amb-outside/amb_outdoor1_loop.ogg')
fridge = sfx('audio/the-shop/TheShopCollection_convenience_store_drinks_fridge_drone.wav')
def bed(x, t0, t1, db, fi=.15, fo=.15):
    L = int((t1 - t0) * SR); rep = np.tile(x, (L // len(x) + 1, 1))[:L].copy()
    rep[:int(fi * SR)] *= np.linspace(0, 1, int(fi * SR))[:, None]; rep[-int(fo * SR):] *= np.linspace(1, 0, int(fo * SR))[:, None]
    place(rep, t0, db)
for t0, t1 in ((0, 5.95), (13.85, 31.7)): bed(street, t0, t1, -24)
bed(fridge, 5.95, 8.75, -30); 
# fridge sputters out on "a broken fridge"
sp = np.tile(fridge, (3, 1))[:int(1.1 * SR)].copy(); envs = (np.sin(np.linspace(0, 40, len(sp))) > .2).astype(np.float32)
envs *= np.linspace(1, 0, len(sp)); sp *= envs[:, None]; place(sp, 8.75, -24)
bed(fridge, 31.7, 36.6, -34)

# --- hits tied to on-screen events
place(sfx('audio/artisticdude-swishes/swish-3.wav'), 0.0, -14)
sq = ['audio/bart-squeak-toys/squeak toy/squeak toy - squeak1.wav', 'audio/bart-squeak-toys/squeak toy/squeak toy - squeak2.wav', 'audio/bart-squeak-toys/squeak toy/squeak toy - squeak3.wav']
for t, f in ((4.55, sq[0]), (5.1, sq[1]), (5.55, sq[2])): place(sfx(f), t, -12)
place(sfx('audio/kenney-rpg/handleCoins.ogg'), 7.35, -10)
# shop door bell: small synthesized brass "ding" (no suitable library bell)
tt = np.arange(int(1.4 * SR)) / SR
bell = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, a, d in ((1568, .5, 3.2), (3136, .22, 5), (2350, .15, 4.2), (4700, .06, 7)))
place(np.stack([bell, bell], 1).astype(np.float32), 10.0, -16)
place(sfx('audio/kenney-jingles/jingles_PIZZI05.ogg'), 15.95, -11)
place(sfx('audio/kenney-rpg/handleCoins2.ogg'), 16.0, -13)
place(sfx('audio/record-scratch/160909__raccoonanimator__scratch-speed.wav'), 17.2, -12, fade_out=.2, max_len=1.0)
place(sfx('audio/artisticdude-swishes/swish-7.wav'), 18.45, -18)
place(sfx('audio/joedeshon-slide-whistle/79671__joedeshon__slide-whistle-down-01.wav'), 24.95, -15)
place(sfx(sq[1]), 26.05, -11); place(sfx(sq[0]), 26.98, -9)
place(sfx('audio/kenney-jingles/jingles_PIZZI09.ogg'), 27.65, -13)
place(sfx('audio/artisticdude-swishes/swish-10.wav'), 29.7, -14)
place(sfx('audio/kenney-interface/click_002.ogg'), 35.3, -8)

mix += v
peak = np.abs(mix).max()
if peak > .97: mix *= .97 / peak
out = R/'audio/cold-open-mix.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', str(out)], input=mix.astype(np.float32).tobytes(), check=True)
(R/'audio/sound-credits.json').write_text(json.dumps({'mix': str(out.relative_to(R)), 'narration': 'ElevenLabs The Pharaoh 3 (Qziuou6kCJ2R3w53L2Zs), original speed', 'used': used,
  'changes': 'Excerpted, looped (ambience), gain-staged, faded, music ducked under narration, synchronized to animation events. Door bell is a synthesized tone.'}, indent=1))
print(out, hashlib.sha256(out.read_bytes()).hexdigest(), 'peak', peak)
