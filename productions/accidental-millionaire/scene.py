"""The Man Who Became a Millionaire by Accident — cold open (native 16:9, B6).

Gus is the registered painted puppet (characters/gus). Plates, mound and props are
project-local paintings generated for this story (art/layers). Camera is a uniform
2D similarity per depth layer: the painted plate moves with 0.9 parallax, the near
pavement mound and the actor with 1.0, so lateral tracks and push-ins read as depth.
All drawing scales with context.viewport so draft_frame keeps the same timeline.
"""
from pathlib import Path
import math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

NATIVE = (1280, 720)
_CACHE = {}


# ---------------------------------------------------------------- timing helpers
def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def smooth(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def ease_io(u):
    u = clamp(u)
    return 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2


def keyed(t, keys, ease=ease_io):
    """keys: [(time, value-tuple)], eased between neighbours, held outside."""
    if t <= keys[0][0]:
        return np.array(keys[0][1], float)
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = ease((t - t0) / max(1e-6, t1 - t0))
            return np.array(v0, float) * (1 - u) + np.array(v1, float) * u
    return np.array(keys[-1][1], float)


def pulse(t, start, attack=.12, hold=.0, release=.25):
    if t < start:
        return 0.0
    if t < start + attack:
        return smooth((t - start) / attack)
    if t < start + attack + hold:
        return 1.0
    return 1 - smooth((t - start - attack - hold) / release)


# ---------------------------------------------------------------- shots (match formats/landscape.json)
# cam keys: (time, (cx, cy, zoom)) in plate pixels; gus: world feet, scale, mirror, view
STREET_FEET = None  # filled in setup from the mound's painted top


def shots():
    return [
        dict(id='s01-duck-street', start=0.0, end=5.95, plate='street',
             cam=[(0.0, (430, 420, 1.24)), (1.35, (900, 405, 1.24)), (2.2, (900, 405, 1.24)), (5.95, (955, 410, 1.52))],
             gus=dict(view='front', mirror=False, scale=.55)),
        dict(id='s02-apartment-coins', start=5.95, end=9.95, plate='apartment',
             cam=[(5.95, (690, 400, 1.34)), (7.2, (640, 395, 1.38)), (8.55, (640, 395, 1.38)), (9.6, (520, 380, 1.34))],
             gus=dict(view='three_quarter', mirror=True, scale=.95, feet=(840, 648))),
        dict(id='s03-sandwich-shop', start=9.95, end=13.85, plate='shop',
             cam=[(9.95, (470, 420, 1.26)), (11.1, (760, 430, 1.26)), (12.15, (760, 430, 1.26)), (13.85, (775, 440, 1.42))],
             gus=dict(view='front', mirror=False, scale=.95, feet=(790, 655))),
        dict(id='s04-millionaire', start=13.85, end=17.25, plate='street',
             cam=[(13.85, (930, 400, 1.5)), (15.85, (950, 392, 1.62)), (16.15, (958, 388, 1.8)), (17.25, (958, 388, 1.82))],
             gus=dict(view='three_quarter', mirror=False, scale=.55)),
        dict(id='s05-no-plan', start=17.25, end=20.15, plate='street',
             cam=[(17.25, (950, 392, 1.62)), (20.15, (952, 392, 1.68))],
             gus=dict(view='front', mirror=False, scale=.55)),
        dict(id='s05b-not-one-part', start=20.15, end=21.85, plate='street',
             cam=[(20.15, (955, 390, 2.1)), (21.85, (955, 394, 2.2))],
             gus=dict(view='front', mirror=False, scale=.55)),
        dict(id='s06-duck-river', start=21.85, end=25.9, plate='street',
             cam=[(21.85, (720, 260, 1.45)), (22.4, (720, 260, 1.45)), (24.9, (880, 410, 1.42)), (25.9, (885, 412, 1.42))],
             gus=dict(view='three_quarter', mirror=True, scale=.55)),
        dict(id='s07-huge', start=25.9, end=26.95, plate='street',
             cam=[(25.9, (760, 405, 1.16)), (26.95, (765, 405, 1.19))],
             gus=dict(view='three_quarter', mirror=True, scale=.55)),
        dict(id='s08-stupid', start=26.95, end=27.6, plate='street', short='Comic stress cut on the single word "stupid"; the face reads instantly and the next cut continues the same close setup.',
             cam=[(26.95, (955, 330, 2.15)), (27.6, (955, 328, 2.2))],
             gus=dict(view='three_quarter', mirror=True, scale=.55)),
        dict(id='s09-beautiful', start=27.6, end=29.2, plate='street',
             cam=[(27.6, (952, 336, 2.05)), (29.2, (955, 330, 2.18))],
             gus=dict(view='three_quarter', mirror=False, scale=.55)),
        dict(id='s10-back-to-window', start=29.2, end=31.7, plate='street',
             cam=[(29.2, (800, 400, 1.2)), (29.6, (800, 400, 1.2)), (31.7, (735, 275, 1.45))],
             gus=dict(view='three_quarter', mirror=True, scale=.55)),
        dict(id='s11-tiny-apartment', start=31.7, end=33.0, plate='apartment',
             cam=[(31.7, (640, 380, 1.12)), (33.0, (650, 382, 1.18))],
             gus=dict(view='three_quarter', mirror=True, scale=.95, feet=(840, 648))),
        dict(id='s12-tired-man', start=33.0, end=34.45, plate='apartment',
             cam=[(33.0, (800, 330, 1.75)), (34.4, (805, 332, 1.86))],
             gus=dict(view='three_quarter', mirror=True, scale=.95, feet=(840, 648))),
        dict(id='s13-wrong-click', start=34.45, end=36.6, plate='apartment',
             cam=[(34.45, (760, 360, 1.6)), (35.4, (650, 370, 1.95)), (36.6, (640, 372, 2.05))],
             gus=dict(view='three_quarter', mirror=True, scale=.95, feet=(840, 648))),
    ]


def expression(shot_id, t):
    """(head_variant, head_angle_deg) per beat; tied to the narration words."""
    if shot_id == 's01-duck-street':
        return None, -4 * pulse(t, 5.15, .12, .1, .3)          # small reaction as the ducks tumble
    if shot_id == 's02-apartment-coins':
        return 'defeated', 7 * smooth((t - 6.2) / .5) - 7 * smooth((t - 8.6) / .5)   # looks down at coins, then up
    if shot_id == 's03-sandwich-shop':
        return ('nervous' if t >= 12.15 else None), 3 * pulse(t, 12.2, .1, .25, .3)
    if shot_id == 's04-millionaire':
        return ('smug' if t >= 15.9 else None), -5 * pulse(t, 15.95, .1, .15, .35)
    if shot_id == 's05-no-plan':
        return 'nervous', 0.0
    if shot_id == 's05b-not-one-part':     # small head shake on "Not one single part"
        return 'nervous', -6 * pulse(t, 20.3, .12, .3, .25) + 6 * pulse(t, 20.95, .12, .3, .3)
    if shot_id in ('s06-duck-river', 's07-huge', 's10-back-to-window'):
        return None, 0.0
    if shot_id == 's08-stupid':
        return 'shocked', 0.0
    if shot_id == 's09-beautiful':
        return 'smug', -5 * pulse(t, 27.7, .1, .2, .35)
    if shot_id in ('s11-tiny-apartment', 's12-tired-man'):
        return 'defeated', 4 * smooth((t - 33.2) / .6)
    if shot_id == 's13-wrong-click':
        return 'defeated', 4 + 4 * smooth((t - 35.0) / .6)
    return None, 0.0


def arm_actions(shot_id, t):
    if shot_id == 's03-sandwich-shop':   # service-counter "offer" gesture of the right hand
        ph = smooth((t - 10.55) / .55) - smooth((t - 12.9) / .6)
        return {'right': {'action': 'offer', 'phase': ph}, 'left': {'action': 'rest', 'phase': 1}}
    if shot_id == 's05-no-plan':         # shrug: both palms out on "didn't plan any of it"
        ph = smooth((t - 18.45) / .45) - smooth((t - 19.95) / .55)
        return {'right': {'action': 'offer', 'phase': ph}, 'left': {'action': 'offer', 'phase': ph}}
    return {'right': {'action': 'rest', 'phase': 1}, 'left': {'action': 'rest', 'phase': 1}}


# ---------------------------------------------------------------- setup
def _rgba(path):
    return np.asarray(Image.open(path).convert('RGBA')).astype(np.float32) / 255.0


def setup(c):
    base = Path(c.base)
    L = base / 'art/layers'
    s = {'runtime': c.puppet_runtime}
    s['plates'] = {'street': Image.open(L / 'street-dawn.png').convert('RGB'),
                   'apartment': Image.open(L / 'apartment-night.png').convert('RGB'),
                   'shop': Image.open(L / 'sandwich-shop.png').convert('RGB')}
    s['mound'] = _rgba(L / 'duck-mound.png')
    s['duck'] = _rgba(L / 'duck-side.png')
    s['duck_a'] = _rgba(L / 'duck-loose-a.png')
    s['duck_b'] = _rgba(L / 'duck-loose-b.png')
    s['tumble'] = _rgba(L / 'duck-tumble.png')
    # mound placement on the near pavement and its painted top under Gus
    mh, mw = s['mound'].shape[:2]
    ms = .5
    s['mound_m'] = np.array([[ms, 0, 960 - ms * mw / 2], [0, ms, 716 - ms * mh], [0, 0, 1]])
    alpha = s['mound'][..., 3] > .5
    cols = np.arange(int(mw * .42), int(mw * .58))
    tops = np.array([np.argmax(alpha[:, x]) for x in cols])
    cx = cols[int(np.argmin(tops))]
    top_y = tops.min()
    s['street_feet'] = (float(960 - ms * mw / 2 + ms * cx), float(716 - ms * mh + ms * top_y) + 9.0)
    s['gus'] = c.puppet_runtime.Puppet(c.character_packages['gus'], 'front', 'gus')
    s['last'] = None
    return s


# ---------------------------------------------------------------- drawing helpers
def plate_camera(cam, plate):
    cx, cy, z = cam
    zp = 1 + (z - 1) * .9
    cxp = 640 + (cx - 640) * .9
    cyp = 360 + (cy - 360) * .9
    W, H = plate.size
    zp = max(zp, 1.0)
    hx, hy = 640 / zp, 360 / zp
    cxp = clamp(cxp, hx, W - hx)
    cyp = clamp(cyp, hy, H - hy)
    return cxp, cyp, zp


def cam_matrix(cam, k):
    cx, cy, z = cam
    return np.array([[k * z, 0, k * (640 - z * cx)], [0, k * z, k * (360 - z * cy)], [0, 0, 1.]])


def draw_plate(plate, pcam, size, k):
    cxp, cyp, zp = pcam
    sc = 1 / (k * zp)
    data = (sc, 0, cxp - 640 / zp, 0, sc, cyp - 360 / zp)
    return plate.transform(size, Image.Transform.AFFINE, data, resample=Image.Resampling.BICUBIC).convert('RGBA')


def paste(canvas, sprite, M, opacity=1.0):
    """Composite float RGBA sprite through 3x3 matrix M onto float canvas (in place)."""
    h, w = canvas.shape[:2]
    pre = sprite.copy()
    pre[..., :3] *= pre[..., 3:4]
    warped = cv2.warpAffine(pre, M[:2].astype(np.float64), (w, h), flags=cv2.INTER_LINEAR,
                            borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    a = warped[..., 3:4] * opacity
    canvas[..., :3] = warped[..., :3] * opacity + canvas[..., :3] * (1 - a)
    canvas[..., 3:4] = a + canvas[..., 3:4] * (1 - a)


def soft_ellipse(size, centre, radii, color, alpha, blur):
    layer = Image.new('RGBA', size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x, y = centre
    rx, ry = radii
    d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=(*color, int(255 * alpha)))
    return layer.filter(ImageFilter.GaussianBlur(max(.5, blur)))


def sprite_matrix(sprite, centre, scale, angle=0.0, flip=False):
    h, w = sprite.shape[:2]
    c, s_ = math.cos(angle), math.sin(angle)
    f = -1 if flip else 1
    R = np.array([[c * scale * f, -s_ * scale, 0], [s_ * scale * f, c * scale, 0], [0, 0, 1]])
    T0 = np.array([[1, 0, -w / 2], [0, 1, -h / 2], [0, 0, 1]])
    T1 = np.array([[1, 0, centre[0]], [0, 1, centre[1]], [0, 0, 1]])
    return T1 @ R @ T0


SUMMIT = [  # (dx, dy, scale, sprite_a) back row first, front row last
    (-58, -14, .30, 1), (58, -16, .30, 0), (-30, -20, .28, 0), (32, -22, .28, 1),
    (-84, 4, .32, 0), (86, 2, .32, 1), (-46, 6, .34, 1), (48, 8, .34, 0),
    (-14, 12, .33, 0), (18, 14, .33, 1), (-70, 22, .36, 1), (72, 24, .36, 0),
]
RIVER = [(700, 132), (722, 190), (738, 255), (750, 320), (760, 390), (768, 455)]


def river_point(u):
    pts = np.array(RIVER, float)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    d = clamp(u) * seg.sum()
    for i, L in enumerate(seg):
        if d <= L:
            return pts[i] + (pts[i + 1] - pts[i]) * (d / L)
        d -= L
    return pts[-1]


# ---------------------------------------------------------------- environment layers
def street_layers(s, t, cam, size, k, canvas):
    plate = s['plates']['street']
    pcam = plate_camera(cam, plate)
    P = cam_matrix(pcam, k)   # plate-depth matrix
    # independent background life: ducks keep sliding down the painted duck river
    for n in range(7):
        u = ((t * .33) + n / 7) % 1.0
        p = river_point(u)
        spr = s['duck_a'] if n % 2 else s['duck_b']
        ang = math.sin(t * 3 + n) * .5
        paste(canvas, spr, P @ sprite_matrix(spr, p, .22, ang, flip=n % 3 == 0), opacity=min(1, u * 6, (1 - u) * 6))
    M = cam_matrix(cam, k)
    # near-pavement mound with its own soft contact shadow
    mw = s['mound'].shape[1] * .5
    sh = soft_ellipse(size, tuple((M @ np.array([960, 712, 1]))[:2]), (mw * .55 * cam[2] * k, 18 * cam[2] * k), (60, 40, 60), .35, 10 * k)
    canvas_img = Image.fromarray(np.uint8(np.clip(canvas, 0, 1) * 255), 'RGBA')
    canvas_img.alpha_composite(sh)
    canvas[...] = np.asarray(canvas_img).astype(np.float32) / 255
    paste(canvas, s['mound'], M @ s['mound_m'])
    fx, fy = s['street_feet']
    # broad summit: painted ducks heaped behind and around Gus's planted feet so he
    # reads as perched on top of the pile (feet stay visible and grounded on them)
    for n, (dx, dy, sc_, sp) in enumerate(SUMMIT):
        spr = s['duck_a'] if sp else s['duck_b']
        bob = 1.2 * math.sin(t * 2.3 + n * 1.7)
        paste(canvas, spr, M @ sprite_matrix(spr, (fx + dx, fy + dy + bob), sc_, .12 * math.sin(n * 2.1), flip=dx > 0))
    # loose ducks tumbling down the mound's face as "forty thousand rubber ducks" lands
    for i, (t0, dx, spr) in enumerate(((4.05, -150, s['tumble']), (4.55, 120, s['duck_a']), (5.05, -60, s['duck_b']))):
        u = clamp((t - t0) / .75)
        if t >= t0:
            x = fx + dx * u
            y = fy + 8 + (716 - fy - 30) * (u ** 1.6)
            paste(canvas, spr, M @ sprite_matrix(spr, (x, y), .16 if spr is s['tumble'] else .3, u * 5.5 * (1 if dx > 0 else -1)))
    return M


def apartment_layers(s, t, cam, size, k, canvas):
    M = cam_matrix(cam, k)
    plate = s['plates']['apartment']
    P = cam_matrix(plate_camera(cam, plate), k)
    # lamp breathing a little, plus the broken fridge light failing on "broken fridge"
    glow = .10 + .025 * math.sin(t * 2.1) + .015 * math.sin(t * 7.3)
    g = soft_ellipse(size, tuple((P @ np.array([540, 175, 1]))[:2]), (260 * k * cam[2], 200 * k * cam[2]), (255, 214, 150), glow, 60 * k)
    flick = 0.0
    if 8.6 <= t < 10.0 or 31.6 <= t < 36.6:
        flick = .22 * (1 if (math.sin(t * 37) + math.sin(t * 23.5)) > .6 else 0)
    f = soft_ellipse(size, tuple((P @ np.array([195, 300, 1]))[:2]), (40 * k * cam[2], 190 * k * cam[2]), (210, 235, 255), flick, 12 * k)
    img = Image.fromarray(np.uint8(np.clip(canvas, 0, 1) * 255), 'RGBA')
    img.alpha_composite(g); img.alpha_composite(f)
    canvas[...] = np.asarray(img).astype(np.float32) / 255
    return M


def shop_layers(s, t, cam, size, k, canvas):
    M = cam_matrix(cam, k)
    P = cam_matrix(plate_camera(cam, s['plates']['shop']), k)
    img = Image.fromarray(np.uint8(np.clip(canvas, 0, 1) * 255), 'RGBA')
    for n in range(3):   # coffee-pot steam, independent of the actor
        u = ((t * .45) + n / 3) % 1.0
        p = P @ np.array([1052 + 8 * math.sin(u * 6 + n), 318 - 70 * u, 1])
        img.alpha_composite(soft_ellipse(size, tuple(p[:2]), (9 * k * cam[2] * (1 + u), 7 * k * cam[2] * (1 + u)), (255, 255, 255), .28 * math.sin(math.pi * u), 3 * k))
    canvas[...] = np.asarray(img).astype(np.float32) / 255
    return M


# ---------------------------------------------------------------- frame
def draw(t, c, size):
    key = (str(c.base), c.fingerprint)
    if key not in _CACHE:
        _CACHE.clear()
        _CACHE[key] = setup(c)
    s = _CACHE[key]
    r = s['runtime']
    k = size[0] / NATIVE[0]
    i = int(round(t * 30))
    shot = next(sh for sh in shots() if sh['start'] <= t < sh['end'] + (1e-6 if sh['end'] >= 36.59 else 0))
    cam = tuple(keyed(t, shot['cam']))
    plate = s['plates'][shot['plate']]
    bg = draw_plate(plate, plate_camera(cam, plate), size, k)
    canvas = np.asarray(bg).astype(np.float32) / 255
    canvas = canvas.copy()
    if shot['plate'] == 'street':
        M = street_layers(s, t, cam, size, k, canvas)
        feet = s['street_feet']
    elif shot['plate'] == 'apartment':
        M = apartment_layers(s, t, cam, size, k, canvas)
        feet = shot['gus']['feet']
    else:
        M = shop_layers(s, t, cam, size, k, canvas)
        feet = shot['gus']['feet']
    g = shot['gus']
    sc = g['scale']
    f = -1 if g['mirror'] else 1
    world = np.array([[sc * f, 0, feet[0]], [0, sc, feet[1]], [0, 0, 1.]])
    placement = M @ world
    # grounded soft contact shadow under the planted feet
    fs = M @ np.array([feet[0], feet[1] + 2, 1])
    shadow = soft_ellipse(size, tuple(fs[:2]), (48 * sc * cam[2] * k * 1.7, 9 * sc * cam[2] * k * 1.7), (40, 26, 40), .42, 4 * k)
    img = Image.fromarray(np.uint8(np.clip(canvas, 0, 1) * 255), 'RGBA')
    img.alpha_composite(shadow)
    puppet = s['gus']
    cut = s['last'] != (shot['id'], g['view'], g['mirror'], size)
    if puppet.view_id != g['view']:
        puppet.set_view(g['view'], allow_cut=True)
    variant, angle = expression(shot['id'], t)
    frame = puppet.pose(action='rest', phase=1, placement=placement.tolist(), frame_index=i, allow_cut=cut,
                        arm_actions=arm_actions(shot['id'], t), head_variant=variant, head_angle_deg=float(angle))
    s['last'] = (shot['id'], g['view'], g['mirror'], size)
    result = r.render_scene(size, [frame], background=img, frame_index=i)
    r.validate_render_result(result, expected_actor_ids={'gus'})
    return result


def frame(t, context):
    return draw(t, context, NATIVE)


def draft_frame(t, context):
    return draw(t, context, tuple(context.viewport.size))
