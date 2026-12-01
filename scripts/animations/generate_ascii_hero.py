"""Hero animation: a lattice sculpture drawn in ASCII beside the name.

The sculpture is a sphere carved by a Schwarz P lattice, ray-marched in NumPy. It
turns a quarter of a revolution per loop; the lattice is symmetric under that turn
and the camera nods on a sine, so the last frame leads straight back into the first. The lower
part of the sculpture dissolves into horizontal signal streaks; a scan band and
two short, fixed glitch events are the only interference.

    python scripts/animations/generate_ascii_hero.py            # writes assets/animations/ascii-hero.svg
    python scripts/animations/generate_ascii_hero.py --fps 12 --seconds 5 --png --gif

Output is deterministic for a given font, size and configuration.
"""
import argparse
import math
import os
from xml.sax.saxutils import escape

import numpy as np

from asciikit import Atlas, Palette, find_bold_font, frame_overlay, save_gif, scanlines, star, svg_rows, type_layer

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
# every printable ASCII character, plus the few symbols the labels use
GLYPHS = "".join(map(chr, range(32, 127))) + "·θ°"
RAMP = " .:icoO0@"  # flat areas: density ramp, dark to bright (rounded glyphs suit the forms)
EDGES = r".,'`-_|/\()<>^~=:;+"  # structured cells: shape-matched against these
STATUS_TAG = "caffeinated  ·  shipping past bedtime"


# ---------------------------------------------------------------- scene
LATTICE_SCALE, LATTICE_WALL = 4.2, 0.5


def sdf(p, scale=None, wall=None):
    """A sphere carved by a Schwarz P lattice, around a small solid core.

    The P surface (cos x + cos y + cos z) is unchanged by a quarter turn about any axis,
    which is what lets a 90 degree rotation loop seamlessly.
    """
    scale = LATTICE_SCALE if scale is None else scale
    wall = LATTICE_WALL if wall is None else wall
    r = np.linalg.norm(p, axis=-1)
    q = p * scale
    field = np.cos(q[..., 0]) + np.cos(q[..., 1]) + np.cos(q[..., 2])
    shell = (np.abs(field) - wall) / (scale * 1.8)
    lattice = np.maximum(r - 1.0, shell)
    return np.minimum(lattice, r - 0.34)


def rot(yaw, pitch):
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    return ry @ rx


def render(w, h, t, aspect):
    """Grayscale render (h, w) in 0..1 of the sculpture at loop time t in [0, 1)."""
    phase = 2 * math.pi * t
    # a quarter turn per loop around the object's own axis, with a gentle nod of the camera
    R = rot(.35 + math.pi / 2 * t, .42 + .05 * math.sin(phase))
    ys, xs = np.mgrid[0:h, 0:w]
    u = (xs + .5) / w * 2 - 1
    v = 1 - (ys + .5) / h * 2
    rd = np.stack([u * aspect, v, np.full_like(u, 2.7)], -1)
    rd /= np.linalg.norm(rd, axis=-1, keepdims=True)
    rd = (rd @ R.T).reshape(-1, 3)
    ro = np.array([0, 0, -3.65]) @ R.T
    light = (np.array([-.5, .6, -.62]) / np.linalg.norm([-.5, .6, -.62])) @ R.T  # fixed to the camera

    dist = np.full(len(rd), 2.0)
    hit = np.zeros(len(rd), bool)
    live = np.ones(len(rd), bool)
    for _ in range(110):
        idx = np.nonzero(live)[0]
        if not len(idx):
            break
        d = sdf(ro + rd[idx] * dist[idx, None])
        dist[idx] += d * 0.8
        done = d < 1e-3
        hit[idx[done]] = True
        live[idx[done | (dist[idx] > 4.6)]] = False

    out = np.zeros(len(rd))
    idx = np.nonzero(hit)[0]
    p = ro + rd[idx] * dist[idx, None]
    n = np.stack([sdf(p + o) - sdf(p - o) for o in np.eye(3) * 2e-3], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    diff = np.clip(n @ light, 0, 1)
    rim = (1 - np.clip((n * -rd[idx]).sum(-1), 0, 1)) ** 3
    ao = np.clip(sdf(p + n * .1) / .1, 0, 1)
    r = np.linalg.norm(p, axis=-1)
    core = np.clip((0.40 - r) / 0.08, 0, 1)  # the inner core reads as a lit nucleus
    shade = (0.04 + 1.1 * diff ** 1.2) * (0.15 + 0.85 * ao) + 0.25 * rim * diff + 0.35 * core
    fog = np.exp(-np.clip(dist[idx] - 2.5, 0, None) * 1.6)  # far side sinks into the dark
    out[idx] = np.clip(shade * fog, 0, 1)
    return out.reshape(h, w)


def local_contrast(img, radius=6, amount=1.2):
    """Unsharp mask with a box blur: lifts hole rims and silhouettes before glyph mapping."""
    k = 2 * radius + 1
    pad = np.pad(img, radius, mode="edge")
    c = pad.cumsum(0).cumsum(1)
    c = np.pad(c, ((1, 0), (1, 0)))
    blur = (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)
    return np.clip(img + amount * (img - blur), 0, 1)


def hashrow(n, seed):
    return np.modf(np.sin(np.arange(n) * 12.9898 + seed * 78.233) * 43758.5453)[0] % 1


def dissolve(img, t, start=.70):
    """Lower part of the sculpture smears sideways into thin horizontal streams."""
    h, w = img.shape
    out = img.copy()
    r1, r2 = hashrow(h, 1), hashrow(h, 2)
    for y in range(int(h * start), h):
        k = (y / h - start) / (1 - start)
        shift = int(round(k * k * w * .22 * math.sin(2 * math.pi * (t + r1[y]))))
        row = np.roll(img[y], shift)
        if r2[y] < .3 * k:  # a few rows trail off into faint streaks
            trail = row.copy()
            for x in range(1, w):
                trail[x] = max(row[x], trail[x - 1] * .9)
            row = np.maximum(row, trail * .45)
        out[y] = row * (1 - .55 * k)
    return out


# ---------------------------------------------------------------- frames
def build(args):
    """Two grids share one canvas: type grid on the left, a finer grid for the sculpture."""
    atlas = Atlas(size=args.font_size, glyphs=GLYPHS)
    fine = Atlas(size=args.sculpture_font_size, glyphs=GLYPHS)
    cols, rows = args.width // atlas.cw, args.height // atlas.ch
    W, H = cols * atlas.cw, rows * atlas.ch
    pal = Palette(steps=16, accents=["#ff2a2a", "#1d2130", "#b8c2dc"])

    # sculpture box (pixels) on the right; the left is type and negative space
    bx0, by0 = int(W * .44), 12
    scols, srows = (W - 12 - bx0) // fine.cw, (H - 20) // fine.ch
    sw, sh = scols * fine.sx * 2, srows * fine.sy * 2
    aspect = (scols * fine.cw) / (srows * fine.ch)

    # the name is set as crisp type: it has to read at a glance, the sculpture carries the texture
    left = 4
    bold = find_bold_font(atlas.font_path)
    name = type_layer(W, H, bold, [(left * atlas.cw - 2, 4 * atlas.ch, "SHREYAN", 50, 1.0, 3),
                                   (left * atlas.cw - 2, 4 * atlas.ch + 58, "BAG", 50, 1.0, 3)])

    # glitch events: (centre in loop time, half-width, first row, last row as fractions of the box, shift in cells)
    events = [(.21, .02, .30, .38, 3), (.64, .03, .55, .66, -5)]
    n = max(1, int(round(args.fps * args.seconds)))
    need_raster = args.png or args.gif
    frames, stills, records = [], [], []
    for f in range(n):
        t = f / n

        # sculpture layer
        img = render(sw, sh, t, aspect)
        img = img.reshape(sh // 2, 2, sw // 2, 2).mean(axis=(1, 3))
        img = dissolve(local_contrast(img, 6, 1.2), t)
        sidx, mean = fine.match_hybrid(np.clip(img * 1.65, 0, 1), srows, scols, RAMP, EDGES,
                                       edge_threshold=.3, contrast=1.6, gamma=.85)
        # brightness per cell in six steps: crisp glyphs and a small palette
        slvl = np.where(sidx > 0, np.ceil(np.clip(.22 + mean * 1.8, 0, 1) * 6) / 6, 0)
        readout = "schwarz-p lattice   θ {:5.1f}°".format(20 + 90 * t)
        stamp = "{:03d}/{:03d}".format(f + 1, n)

        glitch, cells = None, None
        for centre, half, fa, fb, shift in events:
            if abs(((t - centre + .5) % 1) - .5) < half:
                ya, yb_ = int(fa * srows) * fine.ch, int(fb * srows) * fine.ch
                glitch = (ya, yb_, shift)
                cells = (int(fa * srows), int(fb * srows), shift)

        if need_raster:
            gs = fine.compose(sidx, slvl)
            if glitch is not None:
                ya, yb_, shift = glitch
                band = gs[ya:yb_].copy()
                gs[ya:yb_] = np.maximum(np.roll(band, shift * fine.cw, axis=1) * 1.15, band * .3)

            # type layer
            idx = np.zeros((rows, cols), int)
            lvl = np.zeros((rows, cols))
            status_col = max(left + 16, cols - 4 - len(STATUS_TAG))
            for r, col_pos, text, l in [
                (2, left + 2, "shrenixcodes", .80),
                (2, status_col, STATUS_TAG, .60),
                (20, left, "ai/ml  ·  backend  ·  real-time systems", .82),
                (21, left, "b.tech cse (ai & ml)  ·  srm ist", .62),
                (rows - 3, left, readout, .52),
                (rows - 3, left + 36, stamp, .40),
            ]:
                atlas.text_cells(idx, r, col_pos, text)
                lvl[r, col_pos:col_pos + len(text)] = l

            g = np.maximum(atlas.compose(idx, lvl), name)
            g[by0:by0 + gs.shape[0], bx0:bx0 + gs.shape[1]] = np.maximum(g[by0:by0 + gs.shape[0], bx0:bx0 + gs.shape[1]], gs)

            # a scan band drifting down once per loop shears a few pixel rows
            yb = int(t * H)
            for y in range(max(0, yb - 7), min(H, yb + 7)):
                g[y] = np.roll(g[y], int(round(2 * math.sin((y - yb) * .9)))) * 1.08
            g = scanlines(np.clip(g, 0, 1), .22)

            q = pal.quantize(g)
            frame_overlay(q, pal.accent(1), pal.accent(2))
            star(q, left * atlas.cw + 4, 2 * atlas.ch + atlas.ch // 2, 5.5, pal.accent(0))
            im = pal.image(q)
            if args.gif:
                frames.append(im)
            if glitch is None:
                stills.append((f, im))

        records.append((sidx, slvl, cells, readout, stamp))

    layout = dict(W=W, H=H, bx0=bx0, by0=by0, fine=fine, atlas=atlas, bold=bold,
                  left=left, rows=rows, pal=pal, font_size=args.font_size,
                  sculpture_font_size=args.sculpture_font_size)
    return frames, stills, (W, H), records, layout


# ---------------------------------------------------------------- svg
def ascent(path, size):
    from PIL import ImageFont
    return ImageFont.truetype(path, size).getmetrics()[0]


def star_path(cx, cy, r, fill):
    k = r * .72
    return ('<path d="M{0:.1f},{1:.1f} Q{0:.1f},{2:.1f} {3:.1f},{2:.1f} Q{0:.1f},{2:.1f} {0:.1f},{4:.1f} '
            'Q{0:.1f},{2:.1f} {5:.1f},{2:.1f} Q{0:.1f},{2:.1f} {0:.1f},{1:.1f}Z" fill="{6}"/>').format(
        cx, cy - r, cy, cx + k, cy + r, cx - k, fill)


def write_svg(path, records, L, fps):
    """The same frames as an animated SVG: rows of text, one group per frame, switched by CSS.

    GitHub wraps README GIFs in a player that stays paused for visitors whose system asks
    for reduced motion. An SVG image is not wrapped, so this plays smoothly while still
    honouring prefers-reduced-motion inside CSS by freezing on the first frame.
    """
    W, H, fine, atlas, left, pal = L["W"], L["H"], L["fine"], L["atlas"], L["left"], L["pal"]
    fsize, ssize = L["font_size"], L["sculpture_font_size"]
    n, dur = len(records), len(records) / fps
    bg = np.array(pal.colors[0], float)
    ink = np.array(pal.colors[pal.steps - 1], float)

    def tone(level):
        return "#%02x%02x%02x" % tuple(int(round(x)) for x in bg + (ink - bg) * level ** 1.15)

    def level_class(v):  # brightness in sixths; full brightness uses the default fill
        k = int(round(v * 6))
        return "d%d" % k if 1 <= k <= 5 else ""

    a_sc, a_ty, a_50 = ascent(fine.font_path, ssize), ascent(atlas.font_path, fsize), ascent(L["bold"], 50)
    css = [
        "text{font-family:ui-monospace,Consolas,SFMono-Regular,Menlo,'DejaVu Sans Mono','Liberation Mono',monospace;"
        "white-space:pre;fill:%s}" % tone(1),
        ".s text{font-size:%dpx}" % ssize,
        ".t{font-size:%dpx}" % fsize,
        ".rd{font-size:%dpx;fill:%s}" % (fsize, tone(.52)),
        ".st{font-size:%dpx;fill:%s}" % (fsize, tone(.40)),
    ]
    css += [".d%d{fill:%s}" % (k, tone(k / 6)) for k in range(1, 6)]
    css += [
        ".f{visibility:hidden;animation:fr %.4fs steps(1,end) infinite}" % dur,
        "@keyframes fr{0%%{visibility:visible}%.4f%%{visibility:hidden}100%%{visibility:hidden}}" % (100 / n),
        ".scan{animation:scan %.4fs linear infinite}" % dur,
        "@keyframes scan{from{transform:translateY(-14px)}to{transform:translateY(%dpx)}}" % H,
        "@media (prefers-reduced-motion:reduce){.f,.scan{animation:none!important}.f0{visibility:visible}}",
    ]

    def label(row, x, text, level, anchor="start"):
        extra = ' text-anchor="%s"' % anchor if anchor != "start" else ""
        return '<text x="{}" y="{}" class="t" style="fill:{}"{}>{}</text>'.format(
            x, row * atlas.ch + a_ty, tone(level), extra, escape(text))

    def grid(idx, lvl, dx=0):
        return svg_rows(idx, lvl, fine.glyphs, L["bx0"], L["by0"], fine.cw, fine.ch, a_sc, level_class, dx=dx)

    lx = left * atlas.cw
    ticks = "".join(
        '<path d="M{0},{1} V{2} H{3}" fill="none" stroke="#b8c2dc" stroke-width="1"/>'.format(x, y + 12 * sy, y, x + 12 * sx)
        for x, y, sx, sy in [(8, 8, 1, 1), (W - 8, 8, -1, 1), (8, H - 8, 1, -1), (W - 8, H - 8, -1, -1)])
    static = [
        '<rect x=".5" y=".5" width="{}" height="{}" rx="10" fill="{}" stroke="#1d2130"/>'.format(W - 1, H - 1, tone(0)),
        ticks,
        star_path(lx + 4, 2 * atlas.ch + atlas.ch // 2, 5.5, "#ff2a2a"),
        label(2, lx + 2 * atlas.cw, "shrenixcodes", .80),
        label(2, W - 24, STATUS_TAG, .60, anchor="end"),
        label(20, lx, "ai/ml  ·  backend  ·  real-time systems", .82),
        label(21, lx, "b.tech cse (ai & ml)  ·  srm ist", .62),
        '<text x="{0}" y="{1}" style="font-size:50px;font-weight:700;letter-spacing:3px">SHREYAN</text>'
        '<text x="{0}" y="{2}" style="font-size:50px;font-weight:700;letter-spacing:3px">BAG</text>'.format(
            lx - 2, 4 * atlas.ch + a_50, 4 * atlas.ch + 58 + a_50),
    ]
    frames = []
    ry = (L["rows"] - 3) * atlas.ch + a_ty
    for i, (sidx, slvl, cells, readout, stamp) in enumerate(records):
        body = [
            '<text x="{}" y="{}" class="rd">{}</text>'.format(lx, ry, escape(readout)),
            '<text x="{}" y="{}" class="st">{}</text>'.format(lx + 36 * atlas.cw, ry, escape(stamp)),
        ]
        if cells:  # the glitch band jumps sideways and leaves a faint echo behind
            ra, rb, shift = cells
            rest, band = sidx.copy(), np.zeros_like(sidx)
            rest[ra:rb], band[ra:rb] = 0, sidx[ra:rb]
            body += [grid(rest, slvl), '<g opacity=".3">' + grid(band, slvl) + "</g>",
                     grid(band, np.minimum(slvl * 1.15, 1), dx=shift * fine.cw)]
        else:
            body.append(grid(sidx, slvl))
        cls = "f f0 s" if i == 0 else "f s"
        frames.append('<g class="{}" style="animation-delay:{:.4f}s">{}</g>'.format(cls, i / fps, "".join(body)))

    defs = ('<defs><clipPath id="hc"><rect width="{0}" height="{1}" rx="10"/></clipPath>'
            '<pattern id="sl" width="4" height="2" patternUnits="userSpaceOnUse">'
            '<rect y="1" width="4" height="1" fill="#000" opacity=".22"/></pattern>'
            '<linearGradient id="band" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
            '</linearGradient></defs>').format(W, H)
    overlay = ('<g clip-path="url(#hc)">'
               '<rect class="scan" width="{0}" height="14" fill="url(#band)"/>'
               '<rect width="{0}" height="{1}" fill="url(#sl)"/></g>').format(W, H)
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
           'aria-label="Shreyan Bag: AI/ML, backend and real-time systems. A turning lattice sculpture drawn in ASCII.">\n'
           '<style>{css}</style>\n{defs}\n{static}\n{frames}\n{overlay}\n</svg>\n').format(
        W=W, H=H, css="".join(css), defs=defs, static="".join(static), frames="\n".join(frames), overlay=overlay)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(svg)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--width", type=int, default=900)
    ap.add_argument("--height", type=int, default=360)
    ap.add_argument("--font-size", type=int, default=11, help="type grid")
    ap.add_argument("--sculpture-font-size", type=int, default=9, help="sculpture grid")
    ap.add_argument("--fps", type=float, default=10)
    ap.add_argument("--seconds", type=float, default=6)
    ap.add_argument("--still", type=int, default=0, help="frame used for the static PNG")
    ap.add_argument("--out", default=os.path.join(ROOT, "assets", "animations", "ascii-hero"))
    ap.add_argument("--png", action="store_true", help="also write a still PNG")
    ap.add_argument("--gif", action="store_true", help="also write a GIF (the README uses the SVG)")
    args = ap.parse_args()

    frames, stills, _, records, layout = build(args)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    write_svg(args.out + ".svg", records, layout, args.fps)
    outputs = [".svg"]
    if args.png and stills:
        still = dict(stills).get(args.still, stills[0][1])
        still.save(args.out + ".png", optimize=True)
        outputs.append(".png")
    if args.gif:
        save_gif(frames, args.out + ".gif", args.fps)
        outputs.append(".gif")
    for ext in outputs:
        print("wrote", args.out + ext, "{:.0f} KB".format(os.path.getsize(args.out + ext) / 1024))


if __name__ == "__main__":
    main()
