"""Writes story.json for 'Every Door Opens Somewhere Else'. Run from the studio folder: python3 projects/whistle/make_story.py"""
import json, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
shots = []

# ---------------------------------------------------------------- looks
BLUE_SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5}
FOG = {"sky": BLUE_SKY, "fog": {"color": "#cfdcf2", "density": 0.0026},
       "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 0.95}, "key": {"color": "#fff0d8", "intensity": 3.2, "from": [0.55, 0.62, 0.6], "shadow": True}}}
PLAZA_L = {"sky": BLUE_SKY, "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 1.0}, "key": {"color": "#fff0d8", "intensity": 2.8, "from": [0.5, 0.62, 0.62], "shadow": True}}}
DUSK = {"sky": {"top": "#7f5f96", "horizon": "#e8a0a0", "gradientHeight": 0.55, "haze": "#eab0a8", "hazeHeight": 0.06, "cloudLight": "#f6c8c0", "cloudDark": "#8f6488", "cloudCover": 0.5, "cloudScale": 1.2, "cloudSeed": 4},
        "lights": {"hemi": {"sky": "#c79ab4", "ground": "#4a2a30", "intensity": 1.0}, "key": {"color": "#ffc4a4", "intensity": 2.2, "from": [0.4, 0.5, 0.8], "shadow": True}}}
NIGHT_POST = {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.3, "radius": 0.8, "threshold": 0.92}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.0, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.03, 0.98, 0.94], "gamma": 1, "vignette": 0}}
NIGHT_L = {"post": NIGHT_POST, "lights": {"hemi": {"sky": "#8a7a8a", "ground": "#3a2a2a", "intensity": 1.6}, "key": {"color": "#ffe0d0", "intensity": 2.6, "from": [0.35, 0.6, 0.8], "shadow": True}}}
LATE_POST = {"toneMapping": "none", "exposure": 0.85, "bloom": {"strength": 0.25, "radius": 0.6, "threshold": 0.95}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.03, 0.99, 0.94], "gamma": 1, "vignette": 0}}
KITCH_L = {"lights": {"hemi": {"sky": "#e6ddd2", "ground": "#8a7a6a", "intensity": 1.55}, "key": {"color": "#ffe6c0", "intensity": 2.5, "from": [-0.55, 0.6, 0.6], "shadow": True}}}
LATE_IN = {"lights": {"hemi": {"sky": "#e6cfb8", "ground": "#8a6a54", "intensity": 1.5}, "key": {"color": "#ffe2c4", "intensity": 1.8, "from": [0.5, 0.6, 0.7], "shadow": True}}, "post": LATE_POST}
SIGN_AWAY = {"sign": {"x": -9.55, "y": -80, "z": -18, "w": 4, "h": 7, "panel": "#786a92", "trim": "#847690", "glyph": "#8f8068", "yaw": 0}}
SCENES = {
    "street":  dict(set="fireStreet", setParams={"bowls": None}, look="DAY_SUN", lookOverrides=FOG, shadow={"focus": [0, 0, -8], "extent": 44}),
    "plaza":   dict(set="tabletPlaza", setParams=SIGN_AWAY, look="DAY_COOL", lookOverrides=PLAZA_L, shadow={"focus": [0, 0, -4], "extent": 30}),
    "kitchen": dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides=KITCH_L, shadow={"focus": [-4, 3, -3], "extent": 26}),
    "hall":    dict(set="kitchen", setParams={"chairs": [], "table": None}, look="INTERIOR_NEUTRAL", lookOverrides=LATE_IN, shadow={"focus": [-2, 3, -3], "extent": 26}),
    "dusk":    dict(set="nightField", setParams={"houses": {"count": 0}}, look="DUSK_MAGENTA", lookOverrides=DUSK, shadow={"focus": [0, 0, -6], "extent": 36}),
    "night":   dict(set="nightField", setParams={"houses": {"count": 0}}, look="NIGHT_EMBER", lookOverrides=NIGHT_L, shadow={"focus": [0, 0, -6], "extent": 36}),
}

# ---------------------------------------------------------------- helpers (from the studio's example generator)
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": c, "word": w} if isinstance(w, int) and w >= 0 else {"clip": c, "at": -w - 1000}) for c, w in clips]
    a.update(kw); return a
TALKERS = {"neutralTalk", "bigHappy", "smug", "angryTalk", "dotSmile", "worried", "deadpan", "happyArcs", "angryFrown", "nervous", "laugh", "eyesClosedTalk"}
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "grittedAngry": "angryTalk", "disgust": "deadpan"}
HELD = lambda clip: (clip, -990)

def cam(target, frm, push=0.2, whip=None, out=None, shake=None, fov=47, rise=0, pan=None, to=None):
    t = list(target); p0 = list(frm)
    near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.05) if near else push * 1.3) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += 0.9 * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)
    keys = []
    if whip: keys += [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}]
    else: keys += [{"u": 0, "pos": p0, "target": t}]
    t1 = pan if pan else t
    if out: keys += [{"u": 0.9, "pos": p1, "target": t1, "ease": "linear"}, {"u": 1.07, "pos": p1, "target": [t1[0] + out, t1[1], t1[2]], "ease": "easeInQuart"}]
    else: keys += [{"u": 1, "pos": p1, "target": t1, "ease": "linear"}]
    c = {"fov": fov, "keys": keys}
    if shake: c["shake"] = shake
    return c
def med(x, z, side=3.0, dist=11.5, h=4.4, ty=3.9, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def close(x, z, side=1.6, dist=8.0, h=4.8, ty=4.7, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def wide(x, z, side=7, dist=30, h=8, ty=5, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
IMPACT = lambda f=0: [{"f0": f, "f1": f + 10, "ampDeg": [0.5, 0.5], "mode": "alt", "decay": 0.75}]
RUMBLE = lambda f=0, n=50: [{"f0": f, "f1": f + n, "ampDeg": [0.04, 0.5], "mode": "alt", "bursts": 2}]
CUE = [0]
def props(*items): return {"type": "props", "items": [dict(i) for i in items]}
def crowd(area, n, pal="water", facing=0, cheer=0.0, seed=1, **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": cheer, "seed": seed, **kw}
def TOWN(seed=1, mood="calm", walk=0.4):
    w = dict(mood=mood, walk=walk, walkDir=0, bothWays=True)
    return [crowd([-8, -70, 12, -14], 30, "water", 0, 0, seed, **w), crowd([-8, -70, 12, -14], 24, "fire", 0, 0, seed + 7, **w), crowd([-8, -140, 14, -74], 24, "water", 0, 0, seed + 3, **w)]
def CLASS(area=(-12, -16, 12, -5), n=31, mood="worried", seed=5, **kw):
    return [crowd(list(area), n, "water", 0, 0, seed, mood=mood, **kw)]

# ---------------------------------------------------------------- props: doors and what is behind them
DOORCOL = ["#c8382c", "#2f8f83", "#e8b83a", "#7a4fd0", "#d8742a", "#3a6fc0", "#8a5a3a"]
def DOOR(x, z, col="#8a5a3a", w=3.2, h=6.4, dz=0.0):
    """a freestanding door facing +Z: dark frame, coloured panel, brass knob"""
    return [dict(shape="box", pos=[x, h / 2 + 0.1, z], size=[w + 0.7, h + 0.3, 0.4], color="#3a2a22"),
            dict(shape="box", pos=[x, h / 2 + 0.05, z + 0.22 + dz], size=[w, h, 0.22], color=col),
            dict(shape="box", pos=[x, h * 0.62, z + 0.36 + dz], size=[w * 0.62, h * 0.3, 0.06], color="#000000" if False else col),
            dict(shape="cyl", pos=[x + w * 0.34, h * 0.48, z + 0.5 + dz], size=[0.2, 0.34], color="#e8c050", rotX=90, glow=0.3)]
def DOORWAY(x, z, w=3.2, h=6.4):
    """an empty door frame (the door is open): a view into somewhere else is placed just behind it"""
    return [dict(shape="box", pos=[x - w / 2 - 0.2, h / 2 + 0.1, z], size=[0.5, h + 0.3, 0.5], color="#3a2a22"), dict(shape="box", pos=[x + w / 2 + 0.2, h / 2 + 0.1, z], size=[0.5, h + 0.3, 0.5], color="#3a2a22"),
            dict(shape="box", pos=[x, h + 0.2, z], size=[w + 1.2, 0.5, 0.5], color="#3a2a22")]
def VIEW(x, z, kind, w=3.2, h=6.4):
    """what is seen through a doorway, painted on boards just behind it"""
    zz = z - 0.6; it = []
    if kind == "beach":
        it += [dict(shape="box", pos=[x, h * 0.72, zz], size=[w + 0.4, h * 0.56, 0.1], color="#8fc8f0"), dict(shape="box", pos=[x, h * 0.36, zz], size=[w + 0.4, h * 0.18, 0.1], color="#2f8fd0"),
               dict(shape="box", pos=[x, h * 0.13, zz + 0.05], size=[w + 0.4, h * 0.26, 0.1], color="#e8d098"), dict(shape="cyl", pos=[x - 0.7, h * 0.28, zz + 0.4], size=[0.08, 2.4], color="#6a4a32"),
               dict(shape="box", pos=[x - 0.7, h * 0.43, zz + 0.4], size=[1.6, 0.18, 1.6], color="#d84a3a"), dict(shape="cyl", pos=[x + 0.9, h * 0.8, zz + 0.1], size=[0.4, 0.1], color="#fff4c0", rotX=90, glow=0.8)]
    elif kind == "roof":
        it += [dict(shape="box", pos=[x, h * 0.5, zz], size=[w + 0.4, h, 0.1], color="#9fd0f4"), dict(shape="box", pos=[x - 0.6, h * 0.22, zz + 0.1], size=[w * 0.9, h * 0.3, 0.2], color="#b8402e", rotZ=14),
               dict(shape="box", pos=[x + 0.9, h * 0.26, zz + 0.2], size=[0.7, 1.4, 0.7], color="#7a6a62"), dict(shape="box", pos=[x + 0.1, h * 0.7, zz + 0.1], size=[1.6, 0.6, 0.1], color="#ffffff")]
    elif kind == "kitchen":
        it += [dict(shape="box", pos=[x, h * 0.5, zz], size=[w + 0.4, h, 0.1], color="#e0c898"), dict(shape="box", pos=[x, h * 0.34, zz + 0.4], size=[w * 0.9, 0.3, 1.2], color="#9a6a3c"),
               dict(shape="cyl", pos=[x, h * 0.4, zz + 0.4], size=[0.6, 0.3], color="#f2eee6"), dict(shape="cyl", pos=[x, h * 0.42, zz + 0.4], size=[0.5, 0.06], color="#d8782a"), dict(shape="box", pos=[x + 0.9, h * 0.62, zz + 0.1], size=[0.9, 1.0, 0.1], color="#5a8ab0")]
    elif kind == "closet":
        it += [dict(shape="box", pos=[x, h * 0.5, zz], size=[w + 0.4, h, 0.1], color="#6a5a4c"), dict(shape="box", pos=[x - 0.9, h * 0.46, zz + 0.3], size=[0.14, h * 0.8, 0.14], color="#b89460", rotZ=6),
               dict(shape="box", pos=[x - 0.55, h * 0.84, zz + 0.3], size=[0.7, 0.5, 0.3], color="#d8b24a"), dict(shape="cyl", pos=[x + 0.2, h * 0.4, zz + 0.3], size=[0.07, h * 0.7], color="#8a5a32"),
               dict(shape="cyl", pos=[x + 0.2, h * 0.82, zz + 0.3], size=[0.35, 0.5], color="#e0e0d8"), dict(shape="cyl", pos=[x + 0.95, h * 0.16, zz + 0.4], size=[0.5, 0.7], color="#7a8896")]
    elif kind == "hall":
        it += [dict(shape="box", pos=[x, h * 0.5, zz], size=[w + 0.4, h, 0.1], color="#e8e2c8"), dict(shape="box", pos=[x, h * 0.1, zz + 0.1], size=[w + 0.4, h * 0.2, 0.1], color="#b8a888"),
               dict(shape="box", pos=[x - 1.0, h * 0.5, zz + 0.2], size=[0.8, h * 0.7, 0.3], color="#3a7a8a"), dict(shape="cyl", pos=[x + 0.7, h * 0.78, zz + 0.2], size=[0.55, 0.12], color="#fff8e0", rotX=90, glow=0.9),
               dict(shape="cyl", pos=[x, h * 0.96, zz + 0.2], size=[0.18, 0.08], color="#fff4c0", glow=1.4)]
    return it
def KEY(x, y, z, big=1.0):
    return [dict(shape="cyl", pos=[x, y, z], size=[0.28 * big, 0.08 * big], color="#e8c050", rotX=90, glow=0.5), dict(shape="box", pos=[x + 0.55 * big, y, z], size=[1.0 * big, 0.12 * big, 0.08 * big], color="#e8c050", glow=0.4),
            dict(shape="box", pos=[x + 0.95 * big, y - 0.14 * big, z], size=[0.14 * big, 0.2 * big, 0.08 * big], color="#e8c050", glow=0.4)]
def HAY(seed=0):
    return [dict(shape="box", pos=[-9 + (k * 5.3 + seed) % 19, 0.18, -1.5 - (k * 3.7) % 14], size=[1.1, 0.35, 0.5], color="#c8a85c", rotY=(k * 41) % 180) for k in range(14)]
def stall(x, z, col, rot=0):
    return [dict(shape="box", pos=[x, 1.3, z], size=[4.2, 2.6, 2.2], color="#7a5a3c", rotY=rot), dict(shape="box", pos=[x, 2.75, z], size=[4.4, 0.3, 2.4], color="#c9a878", rotY=rot),
            dict(shape="box", pos=[x - 2, 3.6, z - 1], size=[0.25, 7.2, 0.25], color="#5a4030"), dict(shape="box", pos=[x + 2, 3.6, z - 1], size=[0.25, 7.2, 0.25], color="#5a4030"),
            dict(shape="box", pos=[x, 7.3, z - 0.2], size=[5.2, 0.35, 3.4], color=col, rotX=14, rotY=rot), dict(shape="box", pos=[x - 1, 3.2, z], size=[0.9, 0.7, 0.9], color="#d84a3a"), dict(shape="box", pos=[x + 0.6, 3.2, z], size=[1.1, 0.6, 0.9], color="#e8b83a")]
def barrel(x, z): return [dict(shape="cyl", pos=[x, 0.9, z], size=[0.75, 1.8, 0.65], color="#6a4a30"), dict(shape="cyl", pos=[x, 1.5, z], size=[0.78, 0.14], color="#2a2420")]
def banner(x, z, col): return [dict(shape="cyl", pos=[x, 5, z], size=[0.14, 10], color="#4a3a30"), dict(shape="box", pos=[x + 0.9, 8.2, z], size=[1.7, 3.2, 0.08], color=col)]
STREET_DOORS = DOOR(-16.2, -10, "#c8382c") + DOOR(-16.2, -26, "#2f8f83") + DOOR(-16.2, -42, "#e8b83a")
STREET_DRESS = stall(-6.6, -24, "#c8382c", 8) + stall(7.5, -32, "#2f8f83", -10) + stall(-6.2, -52, "#e8b83a", 5) + barrel(-8.4, -3) + barrel(-7.2, -3.6) + barrel(9, -15) + banner(-8.8, -12, "#c8382c") + banner(-8.8, -40, "#2f8f83") + banner(11, -24, "#e8b83a")
PLAZA_DRESS = stall(-10.5, -16, "#c8382c", 20) + stall(11, -18, "#2f8f83", -20) + barrel(-6.5, -22) + barrel(-5.2, -23) + barrel(8, -24) + banner(-13.5, -24, "#e8b83a") + banner(13.5, -24, "#c8382c")
KITCHEN_DRESS = [dict(shape="box", pos=[-10.5, 3.2, -10], size=[5, 6.4, 1.4], color="#8a5a3a"), dict(shape="box", pos=[3, 1.6, -9.8], size=[3.4, 3.2, 2], color="#3a3a40"), dict(shape="cyl", pos=[2.4, 3.55, -9.8], size=[0.6, 0.7], color="#b0b4ba"),
                 dict(shape="box", pos=[-3, 7.2, -10.8], size=[2.6, 2, 0.15], color="#e8d8a8"), dict(shape="box", pos=[-3, 7.2, -10.72], size=[2.0, 1.4, 0.1], color="#5a8ab0"), dict(shape="cyl", pos=[8, 0.9, -9.6], size=[0.8, 1.8, 0.7], color="#6a4a30"),
                 dict(shape="box", pos=[-2, 0.03, -4], size=[11, 0.06, 7], color="#9a3a34"), dict(shape="box", pos=[-2, 0.045, -4], size=[9.6, 0.06, 5.6], color="#c8a46a"), dict(shape="box", pos=[8.5, 4.6, -10.6], size=[4.2, 0.2, 0.9], color="#6a4a30"),
                 dict(shape="cyl", pos=[7.4, 5.1, -10.6], size=[0.4, 0.8], color="#4a7a9a"), dict(shape="cyl", pos=[9.7, 5.15, -10.6], size=[0.3, 0.9], color="#5a8a4a")]
HALL_DRESS = [dict(shape="box", pos=[-11 + k * 3.2, 4, -10.4], size=[2.6, 8, 1.0], color=["#3a7a8a", "#2f5f9a"][k % 2]) for k in range(7)] + \
             [dict(shape="box", pos=[-11 + k * 3.2, 7.2, -9.85], size=[2.2, 0.15, 0.1], color="#1c2a30") for k in range(7)] + \
             [dict(shape="cyl", pos=[1.5, 11.5, -10.7], size=[1.5, 0.3], color="#fff8e0", rotX=90, glow=0.9), dict(shape="box", pos=[1.5, 11.5, -10.5], size=[0.12, 1.1, 0.1], color="#2a2a2a"),
              dict(shape="box", pos=[-2, 0.03, -4], size=[16, 0.06, 8], color="#cbb48c"), dict(shape="cyl", pos=[11.5, 1.2, -8], size=[0.7, 2.4, 0.6], color="#c8382c")]
CLOSET_DRESS = [dict(shape="box", pos=[-11, 5, -10.5], size=[7, 10, 1.2], color="#6a5a4c"), dict(shape="box", pos=[12.5, 5, -10.5], size=[7, 10, 1.2], color="#6a5a4c"),
                dict(shape="box", pos=[-6, 5, -10.8], size=[0.4, 10, 0.4], color="#5a4a3c"), dict(shape="box", pos=[5, 8.2, -10.2], size=[16, 0.3, 1.8], color="#b89460"),
                dict(shape="box", pos=[5, 4.4, -10.2], size=[16, 0.3, 1.8], color="#b89460")] + \
               [dict(shape="cyl", pos=[-3.5 + k * 1.15, 4.8, -9.5], size=[0.08, 8.0], color="#8a5a32", rotZ=(k % 3 - 1) * 5) for k in range(6)] + \
               [dict(shape="box", pos=[-3.5 + k * 1.15, 9.4, -9.5], size=[0.95, 0.45, 0.4], color=["#d8b24a", "#b8402e", "#d8b24a"][k % 3]) for k in range(6)] + \
               [dict(shape="cyl", pos=[2.8, 1.0, -8.2], size=[0.8, 2.0], color="#7a8896"), dict(shape="cyl", pos=[6.2, 5.0, -8.8], size=[0.1, 9], color="#8a5a32", rotZ=-8), dict(shape="cyl", pos=[6.4, 0.7, -8.6], size=[0.8, 1.2], color="#e0e0d8")]
DRESS = {"street": STREET_DRESS + STREET_DOORS, "plaza": PLAZA_DRESS, "kitchen": KITCHEN_DRESS, "hall": HALL_DRESS, "closet": CLOSET_DRESS}

# ---------------------------------------------------------------- sounds
POPS = ["pop_soft_in", "pop_b", "pop_c", "pop_soft", "bell_pop"]; WHOOSH = ["whoosh_air", "whoosh_short", "whoosh_quick"]
cnt = {"pop": 0, "wh": 0}
def pop(at=0, gain=-2):
    cnt["pop"] += 1; return {"type": POPS[cnt["pop"] % len(POPS)], "at": at, "gain": gain}
def wh(at=0, gain=-2):
    cnt["wh"] += 1; return {"type": WHOOSH[cnt["wh"] % len(WHOOSH)], "at": at, "gain": gain}

def S(id, cue, scene, actors, camera, vfx=(), crowds=(), sound=None, sfx=(), dress=None, **over):
    dk = dress if dress is not None else scene
    vfx = list(vfx) + ([props(*DRESS[dk])] if dk in DRESS else [])
    for i, a in enumerate(actors):
        if a.get("talk") is False: del a["talk"]
        elif "talk" not in a and i == 0 and a["faces"][0]["v"] in TALKERS: a["talk"] = True
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    if vfx: s["vfx"] = vfx
    if crowds: s["crowds"] = list(crowds)
    if sound: s["sound"] = sound
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(s.get(k), dict): s[k] = {**s[k], **v}
        else: s[k] = v
    sf = list(sfx)
    if camera["keys"][0].get("f") == -1 and not any(x["type"].startswith("whoosh") for x in sf): sf.append(wh())
    sf = [x for x in sf if os.path.exists(os.path.join(HERE, "..", "..", "sfx", x["type"] + ".wav"))]
    if sf: s["sfx"] = sf
    shots.append(s)
def at(cue): CUE[0] = cue; return cue
def portal(x, z, kind, col="#8a5a3a"): return props(*(DOORWAY(x, z) + VIEW(x, z, kind)))

# ================================================================ A. the law (0-81)
S("world", at(0), "street", [], wide(0, -12, side=9, dist=34, h=11, whip=-9, push=0.25), crowds=TOWN(1), sound="whoosh", sfx=[pop(4)])
S("lone", at(3), "plaza", [], cam([0, 3.6, -8], [4.5, 4.4, 8], push=0.3), vfx=[props(*DOOR(0, -8, "#c8382c"))], sfx=[pop(0)])
S("cass", at(8), "street", [A("cass", 0, -8, 8, "neutralTalk", faces=[(16, "bigHappy")], clips=[("reachForward", 11)])], med(0, -8, side=2.5, push=0.2, whip=7), vfx=[props(*DOORWAY(0, -12))], crowds=TOWN(2), sfx=[pop(0)])
S("beach", at(16), "street", [A("cass", 0, -8, 8, "bigHappy", faces=[(18, "laugh")])], med(0, -9, side=-2.5, push=0.25), vfx=[portal(0, -12, "beach"), {"type": "water", "pos": [0, 0.4, -16], "size": [8, 6]}], sfx=[pop(2, 0)])
S("ned", at(19), "street", [A("ned", 1, -8, -6, "neutralTalk", faces=[(22, "happyArcs")], clips=[("reachForward", 20)])],
  med(1, -8, side=-2.5, push=0.2), vfx=[props(*DOORWAY(1, -12))], crowds=TOWN(3), sfx=[pop(0)])
S("roof", at(23), "street", [A("ned", 1, -8, -6, "bigHappy", faces=[(25, "blank")])], cam([1, 4.2, -8], [-1.5, 4.0, 3.5], push=0.15), vfx=[portal(1, -12, "roof")], sfx=[pop(1)])
S("pike", at(26), "kitchen", [A("pike", -3, -6, 12, "dotSmile", faces=[(29, "neutralTalk")], clips=[("reachForward", 28)])], med(-3, -6, side=2, push=0.2, whip=-8), vfx=[props(*DOORWAY(-8, -9.4))], sfx=[pop(0)])
S("soup", at(31), "kitchen", [A("pike", -3, -6, 12, "worried", faces=[(34, "disgust")])], close(-3, -6, side=-1.5, dist=8, push=0.2), vfx=[props(*VIEW(-3, -4, "kitchen", 2.4, 4))], sfx=[pop(1, 0)])
S("minds", at(35), "street", [A("me", 0, -6, 10, "dotSmile", faces=[(37, "neutralTalk")], clips=[("shrugOut", 36)])], med(0, -6, push=0.22), crowds=TOWN(4), sfx=[pop(0)])
S("keyturn", at(40), "plaza", [], cam([0, 4.2, -4], [1.2, 4.4, 4.5], push=0.2), vfx=[props(*(KEY(-0.7, 4.2, -4, 1.6) + DOOR(0, -6, "#2f8f83")))], sfx=[{"type": "click", "at": 3, "gain": 0}])
S("land", at(44), "street", [A("me", 0, -6, 10, "smug")], med(0, -6, side=-3, push=0.2, whip=8), crowds=TOWN(5), sfx=[pop(0)])
S("rule", at(48), "plaza", [A("me", 0, -4, 0, "angryTalk", clips=[("pointUp", 50)])], med(0, -4, side=2, push=0.22), sound="hit", sfx=[pop(0)])
S("never", at(53), "plaza", [A("me", 0, -4, 0, "angryTalk", faces=[(56, "angryFrown")])], close(0, -4, dist=7.6, push=0.1), sfx=[pop(0)])
S("closed", at(59), "plaza", [], cam([0, 3.6, -8], [2.5, 4.0, 6], push=0.25), vfx=[props(*DOOR(0, -8, "#7a4fd0"))], sfx=[{"type": "click", "at": 0, "gain": 0}])
S("forgets", at(63), "plaza", [A("cass", -2, -5, 10, "worried", look=[0, -0.05]), A("gus", 3, -5, -10, "blank")], med(0.5, -5, side=0.5, dist=13, push=0.2), sfx=[pop(0)])
S("weird", at(68), "plaza", [A("me", 0, -4, 0, "smug")], close(0, -4, dist=7.8, push=0.1), sound="hit", sfx=[{"type": "riser", "at": 0, "lead": 1.0, "gain": -4}])
S("home", at(73), "plaza", [A("me", 0, -4, 0, "deadpan", faces=[(76, "blank")])], med(0, -4, side=-2.5, push=0.2), sfx=[pop(0)])
S("luck", at(79), "plaza", [A("me", 0, -4, 0, "smug", faces=[(80, "happyArcs")])], close(0, -4, dist=8, push=0.1), sfx=[pop(0)])

# ================================================================ B. the narrator (82-165)
S("me", at(82), "street", [A("me", 0, -7, 14, "smug", faces=[(85, "neutralTalk")], clips=[("handUpQuick", 83)])], med(0, -7, side=3, push=0.22, whip=7), crowds=TOWN(6), sfx=[pop(0)])
S("worst", at(87), "plaza", [], cam([0, 4.4, -4], [0.5, 4.5, 4.4], push=0.1), vfx=[props(*KEY(-0.9, 4.4, -4, 2.2))], sfx=[pop(0)])
S("others", at(91), "street", [A("cass", -2, -8, 16, "bigHappy"), A("gus", 3, -8, -16, "bigHappy")], wide(0, -10, side=5, dist=26, h=7, push=0.2), crowds=TOWN(7), sfx=[wh(0)])
S("mine", at(97), "plaza", [A("me", 0, -4, 6, "deadpan", faces=[(99, "neutralTalk")])], med(0, -4, side=3, push=0.22), sfx=[pop(0)])
S("closetname", at(102), "kitchen", [], cam([0, 4.2, -9], [4, 5, 5.5], push=0.15), vfx=[props(*DOOR(0, -9.2, "#8a5a3a"))], sound="hit", sfx=[{"type": "transition", "at": 0, "gain": -2}])
S("front", at(106), "street", [], cam([-5, 3.6, -8], [-1, 4.4, 6], push=0.25), vfx=[props(*DOOR(-5, -8, "#c8382c"))], sfx=[pop(0)])
S("bakery", at(108), "street", [], cam([3, 3.6, -8], [-0.5, 4.4, 6], push=0.25), vfx=[props(*(DOOR(3, -8, "#e8b83a") + [dict(shape="box", pos=[3, 7.6, -7.8], size=[2.6, 0.9, 0.2], color="#f2eee6")]))], sfx=[pop(0)])
S("bath", at(110), "kitchen", [], cam([0, 3.6, -9], [-3, 4.4, 4], push=0.25), vfx=[props(*DOOR(0, -9.2, "#3a6fc0"))], sfx=[pop(0)])
S("c1", at(112), "kitchen", [], cam([0, 3.6, -9], [5, 3.0, 5], push=0.3), vfx=[props(*DOOR(0, -9.2, "#8a5a3a"))], sfx=[pop(0, 0)])
S("c2", at(113), "kitchen", [], cam([0, 4.4, -9], [-5, 5.6, 5], push=0.3), vfx=[props(*DOOR(0, -9.2, "#8a5a3a"))], sfx=[pop(0, 0)])
S("c3", at(114), "kitchen", [A("me", 0, -5, 0, "deadpan")], close(0, -5, dist=7.8, push=0.1), sfx=[pop(0, 0)])
S("brooms", at(115), "kitchen", [], cam([-2, 4.8, -9], [2, 5.2, 0], push=0.2), vfx=[props(*(CLOSET_DRESS))], dress="", sfx=[pop(0)])
S("mop", at(116), "kitchen", [], cam([5.5, 3.6, -8.6], [3, 4.2, 0], push=0.2), vfx=[props(*CLOSET_DRESS)], dress="", sfx=[pop(0)])
S("bucket", at(118), "kitchen", [], cam([6.4, 1.8, -8.6], [4.4, 3.0, -2], push=0.2), vfx=[props(*CLOSET_DRESS)], dress="", sfx=[pop(0)])
S("grandpa", at(121), "kitchen", [A("grandpa", -4, -6, 22, "dotSmile", faces=[(125, "neutralTalk")], clips=[("presentPlate", 123)])], med(-4, -6, side=2, push=0.22),
  vfx=[props(*(KEY(-1.5, 3.2, -4.4, 1.2) + [dict(shape="box", pos=[-1.8, 2.4, -4.4], size=[3, 0.4, 1.4], color="#8a6a42")]))], sfx=[{"type": "transition", "at": 0, "gain": -3}])
S("why", at(126), "kitchen", [A("grandpa", -4, -6, 22, "deadpan", faces=[(129, "blank")])], close(-4, -6, side=-1.5, dist=8, push=0.12), sfx=[pop(0)])
S("closetcass", at(131), "plaza", [A("cass", -2.5, -5, 22, "smug", clips=[("handUpQuick", 132)]), A("me", 2.8, -5, -20, "worried")], med(0.2, -5, side=0.5, dist=13, push=0.22), sfx=[pop(0)])
S("everyone", at(135), "street", [A("me", 0, -7, 8, "worried")], med(0, -7, side=3, push=0.2),
  crowds=[crowd([-8, -26, -2, -12], 12, "fire", 60, 0, 8, mood="calm"), crowd([3, -26, 10, -12], 12, "water", -60, 0, 9, mood="calm")], sfx=[pop(0)])
S("anywhere", at(140), "plaza", [A("me", 0, -4, 0, "worried", faces=[(145, "nervous")])], close(0, -4, dist=8.2, push=0.1), sfx=[pop(0, -3)])
S("onething", at(151), "kitchen", [A("grandpa", -4, -6, 22, "dotSmile")], med(-4, -6, side=2, push=0.2), sfx=[pop(0)])
S("goodhome", at(156), "kitchen", [A("grandpa", -4, -6, 22, "dotSmile", faces=[(158, "happyArcs")])], close(-4, -6, side=-1.5, dist=7.8, push=0.1), sfx=[{"type": "riser", "at": 0, "lead": 0.8, "gain": -5}])
S("kept", at(161), "plaza", [A("me", 0, -4, 0, "deadpan", faces=[(163, "neutralTalk")])], med(0, -4, side=-3, push=0.22), vfx=[props(*KEY(1.6, 3.0, -2.6, 1.0))], sfx=[pop(0)])

# ================================================================ C. the trip (166-208)
S("trip", at(166), "plaza", [A("pike", 0, -6, 0, "dotSmile")], wide(0, -8, side=5, dist=26, h=8, push=0.25, whip=-8), crowds=CLASS((-12, -16, 12, -8), 31, "calm", 5),
  vfx=[props(*DOOR(0, -22, "#7a4fd0", 5.0, 9.0))], sound="whoosh", sfx=[{"type": "transition", "at": 0, "gain": -3}])
S("pikeopens", at(171), "plaza", [A("pike", -2, -6, 12, "dotSmile", clips=[("reachForward", 173)])], med(-2, -6, side=3, push=0.2), vfx=[props(*DOOR(2, -9, "#7a4fd0", 3.6, 7.2))], sfx=[pop(0)])
S("bigdoor", at(175), "plaza", [], cam([0, 4.5, -20], [5, 5.5, 6], push=0.2), vfx=[props(*DOOR(0, -22, "#7a4fd0", 5.0, 9.0))], crowds=CLASS((-12, -14, 12, -6), 31, "calm", 5), sfx=[pop(0)])
S("step", at(179), "plaza", [], wide(0, -12, side=5, dist=24, h=8, push=0.2), vfx=[props(*DOORWAY(0, -22, 5, 9))],
  crowds=[crowd([-10, -17, 10, -7], 31, "water", 180, 0, 5, mood="calm", walk=0.9, walkDir=180, speed=0.22)], sfx=[wh(0, -3)])
S("empty", at(184), "dusk", [], cam([0, 3.0, -8], [6, 6, 22], push=0.2, whip=8), vfx=[props(*DOOR(0, -10, "#7a4fd0", 5.0, 9.0)), props(*HAY())], crowds=CLASS((-10, -8, 10, -3), 31, "stunned", 5),
  sound="whoosh", sfx=[{"type": "transition", "at": 0, "gain": -1}])
S("shut", at(188), "dusk", [A("me", 3, -2, 0, "worried", look=[0, -0.05])], cam([0, 4.4, -2], [-1.5, 4.8, 9], push=0.15, shake=IMPACT(fr(190) - fr(188))), vfx=[props(*DOOR(-3, -9, "#7a4fd0", 5.0, 9.0)), props(*HAY())], sound="hit", sfx=[{"type": "click", "at": fr(190) - fr(188), "gain": 0}])
S("forgot", at(193), "dusk", [], cam([-3, 4.5, -9], [-1, 4.8, 3], push=0.1), vfx=[props(*DOOR(-3, -9, "#7a4fd0", 5.0, 9.0)), props(*HAY())], sfx=[pop(0)])
S("sundown", at(195), "dusk", [], wide(0, -6, side=6, dist=32, h=9, push=0.2), vfx=[props(*HAY())], crowds=CLASS((-12, -12, 12, -4), 31, "worried", 6), sfx=[{"type": "clock_tick", "at": 0, "gain": -6}])
S("cold", at(199), "night", [], wide(0, -6, side=-6, dist=28, h=6, push=0.2), vfx=[props(*HAY())], crowds=CLASS((-12, -12, 12, -4), 31, "worried", 6), lookOverrides={"fog": {"color": "#5a4a62", "density": 0.006}}, sfx=[{"type": "transition", "at": 0, "gain": -5}])
S("nobody", at(204), "night", [A("me", 0, -2, 0, "worried", faces=[(207, "nervous")], look=[0.04, 0]), A("cass", 3.4, -4, -14, "worried")], cam([1.2, 4.6, -2.5], [2.2, 4.8, 7.5], push=0.15), vfx=[props(*HAY())], sfx=[pop(0)])

# ================================================================ D. everyone fails (209-256)
FDOOR = lambda x, z, c: DOOR(x, z, c)
S("kick", at(209), "night", [A("cass", 0, -4, 8, "angryTalk", clips=[("castForward", 210)])], med(0, -4, side=3, push=0.2), vfx=[props(*(DOOR(0, -9, "#d8742a") + HAY()))], sfx=[pop(0)])
S("kicked", at(213), "night", [A("cass", 0, -4, 8, "scream", faces=[(220, "grittedAngry")])], cam([0, 4.6, -5], [1.2, 4.8, 5.2], push=0.1, shake=IMPACT(0)), vfx=[props(*(DOOR(0, -9, "#d8742a") + HAY()))], sound="hit")
S("hay", at(218), "night", [], cam([0, 3.4, -9], [5, 4.5, 8], push=0.25), vfx=[props(*(DOOR(0, -9, "#d8742a") + HAY()))], sfx=[pop(0)])
S("pikeall", at(223), "night", [A("pike", -2, -5, 10, "worried", clips=[("reachForward", 225)])], med(-2, -5, side=3, push=0.2), vfx=[props(*(DOOR(2.5, -8, "#3a6fc0") + DOOR(-6, -9, "#e8b83a") + HAY()))], sfx=[pop(0)])
S("gotbeach", at(232), "night", [A("pike", -2, -6, 10, "hollowShock")], med(-1, -7, side=-2, push=0.18), vfx=[portal(2.5, -9.5, "beach")], sfx=[pop(0)])
S("gotkitchen", at(236), "night", [A("pike", -2, -6, 10, "blank")], med(-1, -7, side=-2, push=0.18), vfx=[portal(2.5, -9.5, "kitchen")], sfx=[pop(0)])
S("gotroof", at(239), "night", [A("pike", -2, -6, 10, "scream")], med(-1, -7, side=-2, push=0.18, shake=IMPACT(0)), vfx=[portal(2.5, -9.5, "roof")], sfx=[pop(0)])
S("gus", at(241), "night", [A("gus", 0, -5, 0, "angryTalk", clips=[("reachForward", 244)])], med(0, -5, side=3, push=0.22, whip=-7), vfx=[props(*(DOOR(0, -7.5, "#8a5a3a", 3.2, 6.4) + HAY()))], sfx=[pop(0)])
S("heavy", at(250), "night", [A("gus", 0, -5, 0, "scream", faces=[(255, "hollowShock")], clips=[("armsUp", 253)])], close(0, -5, dist=8, push=0.12, shake=RUMBLE(0, 40)), vfx=[props(*DOOR(0, -7.5, "#8a5a3a", 6.4, 12.8))], sound="hit", sfx=[{"type": "riser_burst", "at": 0, "lead": 1.0, "gain": -5}])

# ================================================================ E. the reframe (257-325)
S("holding", at(257), "night", [A("me", 0, -4, 0, "deadpan", faces=[(261, "neutralTalk")])], close(0, -4, dist=8, push=0.1), vfx=[props(*(KEY(1.3, 3.2, -2.8, 1.0) + HAY()))], sfx=[pop(0)])
S("keyup", at(263), "night", [], cam([0, 4.4, -4], [0.6, 4.5, 4.4], push=0.1), vfx=[props(*KEY(-0.8, 4.4, -4, 2.2))], sfx=[pop(0)])
S("nearest", at(267), "night", [A("me", 0, -5, 0, "deadpan", clips=[("reachForward", 269)])], med(0, -5, side=3, push=0.22), vfx=[props(*(DOOR(0, -8.5, "#3a6fc0") + HAY()))], sfx=[{"type": "click", "at": fr(270) - fr(267), "gain": 0}])
S("better", at(275), "night", [A("me", 0, -5, 0, "worried", faces=[(277, "smug")])], close(0, -5, dist=8, push=0.1), sfx=[pop(0)])
S("closetopen", at(278), "night", [A("me", -3, -6, 20, "deadpan")], cam([0, 4.0, -8], [-3, 4.8, 8], push=0.15), vfx=[portal(0, -9, "closet")], sfx=[pop(0, 0)])
S("brooms2", at(279), "night", [], cam([0, 4.4, -8.6], [0.5, 4.5, 2.4], push=0.2), vfx=[portal(0, -9, "closet")], sfx=[pop(0, 0)])
S("mop2", at(281), "night", [], cam([0.6, 3.8, -8.6], [-0.6, 4.2, 1.6], push=0.2), vfx=[portal(0, -9, "closet")], sfx=[pop(0, 0)])
S("same", at(282), "night", [A("me", -2.5, -5, 14, "deadpan")], med(-2.5, -5, side=3, push=0.2), vfx=[portal(2, -9, "closet")], sfx=[pop(0)])
S("groan", at(285), "night", [A("cass", 0, -5, 8, "disgust")], wide(0, -6, side=4, dist=26, h=7, push=0.2), crowds=CLASS((-12, -14, 12, -7), 31, "worried", 6), sfx=[pop(0)])
S("laughed", at(288), "night", [A("cass", 0, -5, 8, "laugh", faces=[(289, "bigHappy")])], close(0, -5, dist=7.8, push=0.1), sfx=[pop(0)])
S("saw", at(290), "night", [A("me", 0, -5, 0, "blank", faces=[(292, "hollowShock")])], close(0, -5, dist=7.6, push=0.25), sfx=[{"type": "riser", "at": 0, "lead": 1.84, "gain": -2}])
S("behind", at(294), "hall", [], cam([0, 3.6, -9.5], [0, 5.4, 6], push=0.15), vfx=[props(*(DOORWAY(0, -9, 3.6, 7.2) + VIEW(0, -10.2, "hall", 3.6, 7.2) + CLOSET_DRESS[:0]))], dress="hall", sfx=[{"type": "transition", "at": 0, "gain": -2}], sound="hit")
S("clock", at(301), "hall", [], wide(1, -8, side=-3, dist=20, h=6, push=0.2), sfx=[pop(0)])
S("else", at(309), "night", [A("me", 0, -5, 0, "smug")], med(0, -5, side=3, push=0.2, whip=7), vfx=[props(*(DOOR(-8, -10, "#c8382c") + DOOR(8, -10, "#e8b83a") + HAY()))], sfx=[pop(0)])
S("elsewhere", at(311), "night", [], wide(0, -9, side=0, dist=24, h=4, push=0.2), vfx=[props(*(DOOR(-9, -10, "#c8382c") + DOOR(-3, -10, "#e8b83a") + DOOR(9, -10, "#3a6fc0") + DOOR(15, -10, "#d8742a") + HAY()))], sfx=[wh(0, -3)])
S("somewhere", at(315), "night", [A("me", -2.5, -5, 14, "bigHappy")], med(-2.5, -5, side=3, push=0.2), vfx=[portal(2, -9, "closet")], sfx=[pop(0)])
S("minehome", at(318), "night", [A("me", 0, -5, 0, "bigHappy", faces=[(320, "laugh")])], close(0, -5, dist=7.8, push=0.12), sound="hit", sfx=[{"type": "riser_burst", "at": 0, "lead": 2.0, "gain": -4}])
S("understood", at(321), "night", [A("me", 0, -5, 0, "dotSmile")], close(0, -5, side=-1.5, dist=8, push=0.1), sfx=[pop(0)])
S("grandpa2", at(324), "kitchen", [A("grandpa", -4, -6, 22, "dotSmile", faces=[(325, "happyArcs")])], close(-4, -6, side=-1.5, dist=7.8, push=0.1), sfx=[{"type": "transition", "at": 0, "gain": -3}])

# ================================================================ F. the act (326-383)
S("go", at(326), "night", [A("me", 0, -5, 0, "scream", clips=[("armsUp", 326)])], cam([0, 4.6, -5], [1.0, 4.8, 3.6], push=0.1, shake=IMPACT(0)), vfx=[props(*(DOORWAY(0, -9) + VIEW(0, -9, "closet") + HAY()))], sound="hit", sfx=[pop(0)])
S("yelled", at(327), "night", [A("me", 0, -5, 0, "scream")], med(0, -5, side=3, push=0.2, shake=IMPACT(0)), vfx=[portal(0, -9, "closet")])
S("moved", at(329), "night", [], wide(0, -8, side=5, dist=28, h=7, push=0.2), crowds=CLASS((-12, -14, 12, -6), 31, "stunned", 6), vfx=[portal(0, -17, "closet")], sfx=[pop(0)])
S("casswent", at(331), "night", [A("cass", -3, -5, 20, "worried", clips=[("walk", -1000)], to=[0, -8.5], talk=False)], cam([-1, 4.2, -6], [3, 4.6, 6], push=0.1), vfx=[portal(0, -9.5, "closet")], sfx=[wh(0, -4)])
S("squeeze", at(335), "hall", [A("cass", 0, -9, 0, "worried")], cam([0, 4.4, -6], [1.5, 4.8, 6.5], push=0.15), vfx=[props(*(DOORWAY(0, -10, 3.6, 7.2) + VIEW(0, -11, "closet", 3.6, 7.2)))], dress="hall", sfx=[pop(0)])
S("pikethen", at(339), "night", [A("pike", -3, -5, 20, "worried", clips=[("walk", -1000)], to=[0, -8.5], talk=False)], cam([-1, 4.2, -6], [3, 4.6, 6], push=0.1), vfx=[portal(0, -9.5, "closet")], sfx=[wh(0, -4)])
S("gusbend", at(342), "night", [A("gus", 0, -7.5, 0, "worried", faces=[(344, "nervous")])], cam([0, 3.4, -7.5], [1.0, 3.6, 5.2], push=0.12), vfx=[props(*(DOORWAY(0, -9) + VIEW(0, -9, "closet")))], sfx=[pop(0)])
S("twoatatime", at(347), "night", [], wide(0, -9, side=7, dist=28, h=6, push=0.2), crowds=[crowd([-9, -15, 9, -8], 30, "water", 180, 0, 6, mood="worried", walk=0.5, walkDir=180, speed=0.1)], vfx=[portal(0, -17, "closet")], sfx=[{"type": "clock_tick", "at": 0, "gain": -5}])
S("sixteen", at(355), "night", [A("me", 0, -5, 0, "smug")], close(0, -5, dist=8, push=0.1), sfx=[pop(0)])
S("trip1", at(360), "hall", [], cam([0, 4.0, -8], [2, 4.4, 6], push=0.2), crowds=[crowd([-3, -8, 3, -3], 2, "water", 0, 0, 3, mood="calm", walk=0.8, walkDir=0, speed=0.15)], sfx=[pop(0, -1)])
S("trip2", at(361), "hall", [], cam([0, 4.0, -8], [-3, 4.4, 6], push=0.2), crowds=[crowd([-3, -8, 3, -3], 2, "fire", 0, 0, 4, mood="calm", walk=0.8, walkDir=0, speed=0.15)], sfx=[pop(0, -1)])
S("trip3", at(362), "hall", [], wide(0, -6, side=5, dist=20, h=6, push=0.2), crowds=[crowd([-8, -8, 8, -3], 12, "water", 0, 0, 3, mood="calm")], sfx=[pop(0, -1)])
S("last", at(363), "night", [A("me", 0, -3, 0, "smug", clips=[("walk", -1000)], to=[0, -8.5], talk=False)], cam([0, 4.4, -6], [3, 4.8, 6], push=0.1), vfx=[portal(0, -9.5, "closet")], sfx=[wh(0, -4)])
S("leftopen", at(366), "night", [A("me", 0, -5, 0, "dotSmile")], med(0, -5, side=3, push=0.2), vfx=[portal(0, -9, "closet")], sfx=[pop(0)])
S("neverclose", at(374), "night", [A("me", 0, -5, 0, "smug", faces=[(376, "happyArcs")])], close(0, -5, dist=8, push=0.1), sound="hit", sfx=[pop(0)])
S("cassword", at(378), "hall", [A("cass", 0, -5, 0, "neutralTalk", faces=[(380, "dotSmile")])], close(0, -5, dist=7.8, push=0.12), crowds=CLASS((-12, -10, 12, -6), 25, "calm", 6), sfx=[pop(0)])
S("thanks", at(383), "hall", [A("cass", 0, -5, 0, "dotSmile", faces=[(383, "bigHappy")])], close(0, -5, side=-1.4, dist=7.8, push=0.12), sound="hit", sfx=[{"type": "bell_pop", "at": 2, "gain": -1}])

# ================================================================ G. coda (384-410)
S("line", at(384), "hall", [], wide(0, -6, side=-4, dist=26, h=8, push=0.25, whip=8), crowds=[crowd([-9, -9, 9, -3], 24, "water", 0, 0, 7, mood="calm", walk=0.5, walkDir=0, bothWays=True), crowd([-9, -9, 9, -3], 14, "fire", 0, 0, 8, mood="calm")],
  vfx=[props(*(DOORWAY(0, -9.8, 3.6, 7.2) + VIEW(0, -11, "closet", 3.6, 7.2)))], sound="whoosh", sfx=[{"type": "transition", "at": 0, "gain": -2}])
S("morning", at(388), "hall", [A("me", 0, -5, 0, "dotSmile", faces=[(391, "happyArcs")])], med(0, -5, side=3, push=0.22), crowds=[crowd([-12, -12, -4, -7], 14, "water", 0, 0, 9, mood="cheer")], sfx=[pop(0)])
S("borrow", at(393), "hall", [A("me", -2, -5, 25, "bigHappy", clips=[("reachForward", 394)]), A("gus", 2.8, -5, -25, "dotSmile")], med(0.4, -5, side=0.5, dist=13, push=0.22), vfx=[props(*KEY(0.2, 3.6, -3.6, 1.2))], sfx=[pop(0)])
S("keyshot", at(397), "hall", [], cam([0, 4.0, -4], [1.0, 4.4, 4.4], push=0.1), vfx=[props(*KEY(-0.9, 4.0, -4, 2.2))], sfx=[{"type": "money", "at": 0, "gain": -6}])
S("stillcalls", at(401), "hall", [A("me", -2.6, -5, 20, "smug"), A("cass", 2.6, -5, -20, "smug", faces=[(403, "neutralTalk")])], med(0, -5, side=0.5, dist=13, push=0.2), sfx=[pop(0)])
S("please", at(406), "hall", [A("cass", 0, -5, 0, "bigHappy", faces=[(408, "dotSmile"), (409, "happyArcs")])], close(0, -5, dist=7.8, push=0.12), sfx=[pop(0)])

# every face must stay alive: an actor left on one expression gets a second one half-way through the shot
for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})
            if nxt - s["cue"] >= 6: a["faces"].append({"word": nxt - 1, "v": a["faces"][0]["v"]})

story = {"audio": "audio/whistle.wav", "names": ["Cass", "Ned", "Pike", "Gus", "Grandpa", "Closet", "Ms", "Big", "Ms."], "sfx": [], "endHoldFrames": 32, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
print(f"{len(shots)} shots -> story.json; mean shot {W[-1]['end'] / len(shots):.2f} s")
