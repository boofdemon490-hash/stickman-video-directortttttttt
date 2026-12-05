"""Write captions.json, story.json and the native 16:9 plan from actual word timings + scene shots."""
import json, sys, importlib.util
from pathlib import Path
from PIL import ImageFont
R = Path(__file__).resolve().parents[1]
words = json.loads((R/'audio/cold-open-words.json').read_text())['words']
DUR = 36.6
# semantic phrase groups: (first word index, last word index inclusive)
groups = [(0,3),(4,8),(9,13),(14,15),(16,18),(19,22),(23,25),(26,30),(31,37),
          (38,43),(44,47),(48,51),(52,57),(58,61),(62,68),(69,74),(75,76),(77,77),(78,79),
          (80,83),(84,88),(89,91),(92,95),(96,99)]
assert groups[-1][1] == len(words)-1
font = ImageFont.truetype(str(R/'fonts/ArchivoBlack.ttf'), 47)
cues = []
for gi,(a,b) in enumerate(groups):
    text = ' '.join(w['text'] for w in words[a:b+1])
    start = words[a]['start'] if gi else 0.0
    nxt = words[groups[gi+1][0]]['start'] if gi+1 < len(groups) else DUR
    end = words[b]['end']
    # keep continuous speech continuous; real pauses (>0.35 s) keep a short hold then gap
    end = nxt if nxt - end <= .35 else min(nxt, end + .3)
    width = font.getlength(text)
    assert width <= 1280 - 2*44 - 20, (text, width)
    cues.append({'start': round(start,3), 'end': round(min(end, DUR),3), 'text': text})
for i in range(1,len(cues)):
    cues[i]['start'] = max(cues[i]['start'], cues[i-1]['end'])
(R/'captions.json').write_text(json.dumps(cues, indent=1))
narr = ' '.join(c['text'] for c in cues)
spec = importlib.util.spec_from_file_location('scene', R/'scene.py'); sc = importlib.util.module_from_spec(spec); spec.loader.exec_module(sc)
S = sc.shots()
desc = {
 's01-duck-street': ('Dawn street, wide: laundromat/bus stop left, duck river spilling from the 2nd-floor window down the stoop centre, near-pavement duck mound right with Gus planted on top (front, deadpan). Independent ducks keep sliding down the facade.',
                     'Gus stands on the mound; on "forty thousand rubber ducks" three loose ducks tumble down the mound face and he gives a small deadpan reaction.',
                     'Lateral track left→right from the bus stop across the duck river, landing on Gus as his name is said (1.35 s), short settle, then slow push-in to a medium-wide.',
                     'Cut on "Two months ago" into the flashback apartment.'),
 's02-apartment-coins': ('Night studio apartment: fridge left, table with coins and laptop centre, Gus (three-quarter, mirrored to face the table) standing right of it.',
                         'Defeated Gus lowers his head to the tiny pile of coins on "forty-three dollars", then lifts it as the camera finds the dead fridge whose light flickers.',
                         'Gentle push onto the table/coins, hold, then motivated pan left to the fridge on "a broken fridge".',
                         'Cut on "and a job" to the sandwich shop.'),
 's03-sandwich-shop': ('Sandwich shop from the customer side: door with brass bell left, counter centre, coffee machine steam right; Gus front, in front of the counter.',
                       'Gus offers a service hand gesture, then on "never said thank you" switches to a forced nervous grin with a small head tilt.',
                       'Lateral track from the empty doorway to Gus, hold, slow push-in on the forced smile.',
                       'Cut back to the duck street on "By the end of this story".'),
 's04-millionaire': ('Back on the dawn street; Gus three-quarter on the mound, van and street end behind.',
                     'Neutral Gus turns smug exactly on "millionaire" with a small proud nod.',
                     'Push-in that accelerates into a landing on "millionaire" (16.15 s) and holds.',
                     'Cut on "And here\'s the thing".'),
 's05-no-plan': ('Medium on Gus (front) on the mound, duck river behind left.',
                 'Nervous Gus shrugs both palms out on "didn\'t plan any of it", then lowers them.',
                 'Near-static hold with a very slow push for reading the shrug.',
                 'Cut on the stress line "Not one single part".'),
 's05b-not-one-part': ('Face close-up of nervous Gus, duck river soft behind.',
                 'Gus shakes his head left then right on "Not one single part".',
                 'Close hold with a slight creep-in so the head shake carries the beat.',
                 'Cut to the duck river on "Every good thing".'),
 's06-duck-river': ('Environment-led: the open 2nd-floor window with ducks pouring out; Gus appears small on the mound only as the tilt lands.',
                    'Ducks keep flowing down the facade; Gus (mirrored three-quarter) looks back toward the window.',
                    'Hold on the window, then tilt/track down the duck river to the mound, landing with Gus.',
                    'Cut on "A huge".'),
 's07-huge': ('Widest geography: stoop heap, duck river and Gus on the mound in one frame.', 'Gus stands looking toward the window.', 'Wide hold with a tiny drift.', 'Cut on "stupid".'),
 's08-stupid': ('Close on Gus\'s face (mirrored three-quarter).', 'Shocked face.', 'Close hold.', 'Cut on "beautiful".'),
 's09-beautiful': ('Close on Gus (three-quarter facing right).', 'Smug face with a small proud nod.', 'Slow push-in.', 'Cut on "So let\'s go back".'),
 's10-back-to-window': ('Street wide, Gus on mound, open window above.', 'Gus looks toward the window.', 'Depth dolly up into the open window — the transition back in time.', 'Cut on "A tiny apartment".'),
 's11-tiny-apartment': ('Apartment wide: fridge, table, window, bed; Gus standing by the table.', 'Defeated Gus stands still.', 'Slow push.', 'Cut on "A very tired man".'),
 's12-tired-man': ('Medium close on Gus by the table.', 'Defeated face sinking slightly lower.', 'Slow push.', 'Cut on "And one wrong click".'),
 's13-wrong-click': ('Table with the cracked laptop beside Gus.', 'Gus droops further, looking at the laptop.', 'Push from Gus across to the laptop and land on it.', 'End of cold open.'),
}
plan = json.loads((R/'formats/landscape.json').read_text())
plan['shots'] = []
for sh in S:
    comp, act, cam, tr = desc[sh['id']]
    row = {'id': sh['id'], 'start': sh['start'], 'end': sh['end'], 'composition': comp, 'action': act, 'camera': cam, 'transition': tr,
           'protagonist': 'present', 'asset_inputs': []}
    if sh.get('short'): row['short_cut_reason'] = sh['short']
    plan['shots'].append(row)
plan['cast_inventory'] = [{'id': 'gus', 'role': 'Gus Pickett, protagonist', 'shot_ids': [s['id'] for s in S]}]
plan['caption']['native_layout_reason'] = ('Landscape needs its own band: baseline 620 sits in the lower ground/pavement zone. Faces, props and every '
                                         'gesturing hand (shop offer, shrug) are staged above the band; as in the V44 portrait standard, the band may cross '
                                         'the lower torso, legs or resting hands. Side margin 44, same Archivo Black profile as the portrait standard.')
(R/'formats/landscape.json').write_text(json.dumps(plan, indent=1))
beats = [{'start': sh['start'], 'end': sh['end'], 'shot': sh['id'], 'action': desc[sh['id']][1]} for sh in S]
(R/'story.json').write_text(json.dumps({'title': 'The Man Who Became a Millionaire by Accident — cold open', 'narration': narr, 'status': 'authored', 'beats': beats}, indent=1))
print(len(cues), 'cues'); [print(c) for c in cues]
