"""Build Gus's b6-puppet/1 package (binding_version 2) from project-local painted cutouts.

All pixel landmarks were read from the actual cut art (art/cut/*.png) on a 20 px grid.
Local units: feet at y=0, x right, y down; head width ~180 local.
"""
from pathlib import Path
import hashlib, json, shutil
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
CUT = ROOT / 'art/cut'
PKG = ROOT / 'characters/gus'

HEAD_W = 180.0          # local head width
BODY_S = 0.376          # local units per body-sheet pixel
LEG_TOP = -72.0         # local y of shorts hem bottom
INK = '#2e1f22'
ARM_INK, HAND_R, LEG_INK = 5.6, 10.5, 5.6

# Landmarks in body-sheet pixels (from grid inspection of art/cut/body_*.png)
BODY = {
    'front': dict(file='body_front.png', collar_x=215.5, hem_y=497,
                  left=dict(outlet=[(8, 125), (68, 200)], normal=(-0.78, 0.62)),
                  right=dict(outlet=[(362, 195), (422, 122)], normal=(0.78, 0.62)),
                  hips=[(120, 488), (307, 488)],
                  mount=[(190, 30), (241, 30), (241, 44), (190, 44)]),
    'three_quarter': dict(file='body_tq.png', collar_x=172.0, hem_y=482,
                  left=dict(outlet=[(8, 137), (92, 195)], normal=(-0.57, 0.82)),
                  right=dict(outlet=[(288, 106), (306, 132)], normal=(0.62, 0.78)),
                  hips=[(118, 474), (262, 468)],
                  mount=[(152, 30), (200, 30), (200, 44), (152, 44)]),
}
HEADS = {
    'front': dict(default='head_front_neutral.png', heads={'nervous': 'head_front_nervous.png'}),
    'three_quarter': dict(default='head_tq_neutral.png', heads={
        'shocked': 'head_tq_shocked.png', 'smug': 'head_tq_smug.png', 'defeated': 'head_tq_defeated.png'}),
}
# Angle sets follow the installed demo package's validated geometry by image side.
ARM_POSE = {
    'left': dict(pole=-1, upper=[85, 125], bend=[5, 115],
                 poses={'rest': [96, 10], 'reach': [108, 65], 'offer': [94, 110], 'receive': [104, 95], 'retract': [100, 40]}),
    'right': dict(pole=1, upper=[55, 95], bend=[5, 115],
                  poses={'rest': [84, 10], 'reach': [72, 65], 'offer': [86, 110], 'receive': [76, 95], 'retract': [80, 40]}),
}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def mat(s, tx, ty):
    return [[s, 0, tx], [0, s, ty], [0, 0, 1]]


def alpha_bbox(im):
    a = np.asarray(im.getchannel('A')) > 32
    ys, xs = np.nonzero(a)
    return xs.min(), ys.min(), xs.max(), ys.max()


def build():
    if PKG.exists():
        shutil.rmtree(PKG)
    PKG.mkdir(parents=True)
    views = {}
    for vid, b in BODY.items():
        (PKG / vid).mkdir()
        body_im = Image.open(CUT / b['file']).convert('RGBA')
        shutil.copyfile(CUT / b['file'], PKG / vid / 'body.png')
        tx = -b['collar_x'] * BODY_S
        ty = LEG_TOP - b['hem_y'] * BODY_S
        B = np.array(mat(BODY_S, tx, ty))

        def L(p):
            return [float(B[0, 0] * p[0] + B[0, 2]), float(B[1, 1] * p[1] + B[1, 2])]

        body_top = ty
        # ---- head: bottom-centre of alpha sits overlapping the collar
        hs = HEADS[vid]
        def head_entry(fname, out):
            im = Image.open(CUT / fname).convert('RGBA')
            x0, y0, x1, y1 = alpha_bbox(im)
            s = HEAD_W / (x1 - x0)
            cx = (x0 + x1) / 2
            chin_local = body_top + 50 * BODY_S  # chin dips into the collar opening
            m = mat(s, -cx * s, chin_local - y1 * s)
            shutil.copyfile(CUT / fname, PKG / vid / out)
            return {'path': f'{vid}/{out}', 'sha256': sha(PKG / vid / out), 'image_to_local': m}, im, m
        head_cfg, head_im, hm = head_entry(hs['default'], 'head.png')
        heads = {}
        for name, f in hs['heads'].items():
            heads[name] = head_entry(f, f'head-{name}.png')[0]
        # ---- arms
        arms = {}
        balpha = np.asarray(body_im.getchannel('A'))
        for side in ('left', 'right'):
            o = b[side]
            p0, p1 = np.array(o['outlet'][0], float), np.array(o['outlet'][1], float)
            centre_px = (p0 + p1) / 2
            n = np.array(o['normal'], float); n /= np.linalg.norm(n)
            # march outward to the actual painted alpha edge of the sleeve opening
            d = 0.0
            while d < 60:
                q = np.rint(centre_px + n * (d + 1)).astype(int)
                if not (0 <= q[1] < balpha.shape[0] and 0 <= q[0] < balpha.shape[1]) or balpha[q[1], q[0]] < 128:
                    break
                d += 1
            edge = max(0.0, d - 2)
            socket_px = centre_px.copy()          # inside the painted sleeve hole
            p0, p1 = p0 + n * edge, p1 + n * edge  # true outer opening line
            centre_px = centre_px + n * edge
            # cuff: actual painted sleeve-cap alpha near the opening
            rad = 0.55 * np.linalg.norm(p1 - p0) + 8
            yy, xx = np.mgrid[0:balpha.shape[0], 0:balpha.shape[1]]
            disc = ((xx - centre_px[0]) ** 2 + (yy - centre_px[1]) ** 2) <= rad ** 2
            cuff = np.where(disc & (balpha > 200), 255, 0).astype(np.uint8)
            Image.fromarray(cuff).save(PKG / vid / f'cuff-{side}.png')
            pose = ARM_POSE[side]
            arms[side] = {
                'socket': L(socket_px), 'exit_normal': n.tolist(), 'exit_center': L(centre_px),
                'outlet_segment': [L(p0), L(p1)], 'cuff_depth': 4,
                'lengths': [54, 52], 'pole': pose['pole'],
                'upper_angle_range_deg': pose['upper'], 'elbow_bend_range_deg': pose['bend'],
                'max_ik_offset': 70, 'ink_width': ARM_INK, 'hand_radius': HAND_R,
                'layer': 'back' if (vid == 'three_quarter' and side == 'right') else 'front',
                'ink_path': {'mode': 'continuous', 'sag': 6},
                'cuff': {'path': f'{vid}/cuff-{side}.png', 'sha256': sha(PKG / vid / f'cuff-{side}.png'),
                         'image_to_local': B.tolist()},
                'poses': pose['poses'],
            }
        legs = {}
        for side, hp in zip(('left', 'right'), b['hips']):
            hip = L(hp)
            legs[side] = {'hip': hip, 'ankle': [hip[0] + (-1 if side == 'left' else 1), -9.0],
                          'ink_width': LEG_INK, 'foot_size': [24, 8.5], 'foot_forward': 1 if vid == 'three_quarter' else 0,
                          'plant_y': 0}
        mount = [L(p) for p in b['mount']]
        views[vid] = {
            'facing': 'forward' if vid == 'front' else 'right',
            'sprites': {'body': {'path': f'{vid}/body.png', 'sha256': sha(PKG / vid / 'body.png'),
                                 'image_to_local': B.tolist()},
                        'head': head_cfg, 'heads': heads},
            'arms': arms, 'legs': legs, 'ink_color': INK,
            'arm_depth_order': ['right', 'left'] if vid == 'three_quarter' else ['left', 'right'],
            'neck_attachment': {'mount_polygon': mount, 'min_overlap_fraction': 0.7, 'min_overlap_thickness': 2.0},
            'metadata': {'garment_has_baked_limbs': False, 'head_width': HEAD_W,
                         'view_authorship': 'Separately painted per-view head and garment; no x-squeeze'},
        }
    doc = {'schema': 'b6-puppet/1', 'binding_version': 2, 'character_id': 'gus', 'display_name': 'Gus Pickett',
           'coordinate_system': {'feet_origin': [0, 0], 'x': 'right', 'y': 'down', 'units': 'local painted stage pixels'},
           'views': views,
           'provenance': {'generator': 'ElevenLabs gpt-image-2.5-sunburst with B6 approved-character-v21b as style reference',
                          'sources': ['art/source/gus-heads-sheet.png', 'art/source/gus-body-sheet.png']}}
    (PKG / 'package.json').write_text(json.dumps(doc, indent=1))
    print('built', PKG)


if __name__ == '__main__':
    build()
