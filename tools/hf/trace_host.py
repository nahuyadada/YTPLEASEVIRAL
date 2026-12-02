#!/usr/bin/env python3
"""Trace the channel host from branding/new-channel/character-sheet.jpg into rig parts.

The drawing itself becomes the host: the front figure is upscaled 4x, split by colour
(ink, hoodie orange, white, head shade), vectorised with potrace, and cut into parts with
clip polygons (head, torso, upper/lower arms, upper/lower legs). The six expressions are
taken from the sheet's busts and fitted to the front head. Output: tools/hf/host_parts.json
(read by dualtheme.hoodie_svg). Needs: potrace (apt), opencv-python-headless, numpy.

Run: python tools/hf/trace_host.py
"""
import json, os, re, subprocess, tempfile
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.join(HERE, "..", "..", "branding", "new-channel", "character-sheet.jpg")
K = 4                                   # upscale factor; part coordinates are in this 4x space
FRONT = (60, 130, 320, 700)             # x0, y0, x1, y1 of the front figure in the sheet
BUSTS = {"neutral": (823, 205), "curious": (1027, 205), "shocked": (1230, 205),
         "sweating": (823, 500), "confident": (1027, 500), "dizzy": (1230, 500)}   # approx head centres

INK, HOODIE, SHADE, WHITE = "#181A1F", "#E05A3A", "#E4E4E7", "#FFFFFF"


def classes(img):
    b, g, r = [img[..., i].astype(int) for i in range(3)]
    mx = np.maximum(np.maximum(r, g), b)
    ink = mx < 115
    orange = (r > 140) & (r - b > 70) & (g < 170) & ~ink
    light = (mx > 200) & (np.abs(r - b) < 10)            # white / neutral grey (cream has r-b ~ 20)
    white = light & (b > 236)
    blue = (b - r > 60) & (b > 150)
    red = (r > 150) & (r - g > 90) & (r - b > 70) & ~orange
    return dict(ink=ink, orange=orange, light=light, white=white, blue=blue, red=red)


def trace(mask, turd=40, alpha=1.0):
    """potrace a boolean mask -> SVG path d in mask pixel coordinates."""
    m = mask.astype(np.uint8)
    h, w = m.shape
    with tempfile.TemporaryDirectory() as d:
        pbm = os.path.join(d, "m.pbm")
        cv2.imwrite(pbm, np.where(m > 0, 0, 255).astype(np.uint8))      # potrace traces black
        out = os.path.join(d, "m.svg")
        subprocess.run(["potrace", pbm, "-b", "svg", "-o", out, "-t", str(turd), "-a", str(alpha),
                        "-O", "0.4", "--flat", "-u", "1"], check=True)
        svg = open(out).read()
    ds = re.findall(r'<path d="([^"]+)"', svg)
    tf = re.search(r'transform="translate\(([-\d.]+),([-\d.]+)\) scale\(([-\d.]+),([-\d.]+)\)"', svg)
    # potrace: translate(0,H) scale(1,-1) with -u 1 -> flip y. Bake it into the path numbers.
    tx, ty, sx, sy = map(float, tf.groups())
    return " ".join(_bake(d_, tx, ty, sx, sy) for d_ in ds)


def _bake(d, tx, ty, sx, sy):
    toks = re.findall(r"[MmLlCcZz]|-?\d+(?:\.\d+)?", d)
    out, cmd, i, nums = [], None, 0, []
    absolute = None
    # potrace emits M/m, c, l, z. Convert to absolute after transform (y flip turns relative dy sign too).
    pts, cur, start = [], [0.0, 0.0], [0.0, 0.0]
    res = []
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t; i += 1
            if cmd in "zZ":
                res.append("Z"); cur = start[:]
            continue
        if cmd in "Mm":
            x, y = float(toks[i]), float(toks[i + 1]); i += 2
            if cmd == "m": x += cur[0]; y += cur[1]
            cur = [x, y]; start = cur[:]
            res.append(f"M{tx + sx * x:.1f} {ty + sy * y:.1f}")
            cmd = "l" if cmd == "m" else "L"
        elif cmd in "Ll":
            x, y = float(toks[i]), float(toks[i + 1]); i += 2
            if cmd == "l": x += cur[0]; y += cur[1]
            cur = [x, y]
            res.append(f"L{tx + sx * x:.1f} {ty + sy * y:.1f}")
        elif cmd in "Cc":
            v = [float(toks[i + k]) for k in range(6)]; i += 6
            if cmd == "c":
                v = [v[0] + cur[0], v[1] + cur[1], v[2] + cur[0], v[3] + cur[1], v[4] + cur[0], v[5] + cur[1]]
            cur = [v[4], v[5]]
            res.append("C" + " ".join(f"{tx + sx * v[k]:.1f} {ty + sy * v[k + 1]:.1f}" for k in (0, 2, 4)))
    return "".join(res)


def head_circle(white_mask):
    """Largest white blob -> (cx, cy, r) by area."""
    n, lab, st, cen = cv2.connectedComponentsWithStats(white_mask.astype(np.uint8))
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    a = st[k, cv2.CC_STAT_AREA]
    ys, xs = np.nonzero(lab == k)
    return float(xs.mean()), float(ys.mean()), float(np.sqrt(a / np.pi)), lab == k


def main():
    sheet = cv2.imread(SHEET)
    x0, y0, x1, y1 = FRONT
    img = cv2.resize(sheet[y0:y1, x0:x1], None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC)
    img = cv2.GaussianBlur(img, (5, 5), 0)
    c = classes(img)
    H, W = c["ink"].shape
    hx, hy, hr, head_white = head_circle(c["light"] & (np.arange(H)[:, None] < 700))
    yy, xx = np.mgrid[0:H, 0:W]
    in_head = (xx - hx) ** 2 + (yy - hy) ** 2 < (hr * 0.97) ** 2
    dil = lambda m, k=5: cv2.dilate(m.astype(np.uint8), np.ones((k, k), np.uint8)) > 0
    face_ink = c["ink"] & in_head
    body_ink = c["ink"] & ~face_ink
    shade = c["light"] & in_head & ~c["white"] & ~dil(face_ink, 25)   # no ghost features
    strings = c["white"] & (yy > 800) & (yy < 1060) & (xx > 470) & (xx < 640)   # the drawstrings only
    layers = {
        "orange": trace(dil(c["orange"] | (c["red"] & (yy > hy + hr)), 7)),
        "shade": trace(dil(shade, 5) & in_head),
        "strings": trace(dil(strings, 3), turd=10),
        "ink": trace(body_ink, turd=30),
    }
    # faces: neutral from the front head; the rest from the busts, fitted to the front head
    faces = {"neutral": {"ink": trace(face_ink, turd=20)}}
    for name, (bx, by) in BUSTS.items():
        if name == "neutral":
            continue
        R = 140
        crop = sheet[by - R:by + R, bx - R:bx + R]
        big = cv2.GaussianBlur(cv2.resize(crop, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC), (5, 5), 0)
        bc = classes(big)
        bh, bw = bc["ink"].shape
        cx, cy, r, _ = head_circle(bc["light"] & (np.arange(bh)[:, None] < bh * 0.75))
        yy2, xx2 = np.mgrid[0:bh, 0:bw]
        inside = (xx2 - cx) ** 2 + (yy2 - cy) ** 2 < (r * 0.97) ** 2
        near = ((xx2 - cx) ** 2 + (yy2 - cy) ** 2 < (r * 1.75) ** 2) & (yy2 < cy + r * 0.3)
        s = hr / r                                   # fit to the front head
        M = np.float32([[s, 0, hx - s * cx], [0, s, hy - s * cy]])
        warp = lambda m: cv2.warpAffine(m.astype(np.uint8), M, (W, H), flags=cv2.INTER_NEAREST) > 0
        f = {"ink": trace(warp(bc["ink"] & inside), turd=20)}
        tongue = (bc["red"] | bc["orange"]) & inside
        if tongue.sum() > 50:
            f["red"] = trace(warp(dil(tongue, 3)), turd=10)
        if (bc["blue"] & near).sum() > 50:
            f["blue"] = trace(warp(bc["blue"] & near), turd=10)
        faces[name] = f
    out = {"size": [W, H], "head": [round(hx, 1), round(hy, 1), round(hr, 1)], "layers": layers, "faces": faces}
    json.dump(out, open(os.path.join(HERE, "host_parts.json"), "w"))
    print("head", out["head"], "size", W, H, {k: len(v) for k, v in layers.items()})


if __name__ == "__main__":
    main()
