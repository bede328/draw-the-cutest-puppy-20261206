#!/usr/bin/env python3
"""Draw the Cutest Puppy -- make.fun entry.

Draws ONE cute puppy portrait (1024x1024 PNG) entirely with code:
a hand-rolled software rasterizer (ellipses, polygons, bezier strokes,
soft gradients) using only the Python standard library. No Pillow, no
network, no external files. Deterministic: same bytes on every run.

Usage:
    MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
Writes only $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
"""

import math
import os
import struct
import zlib

W = H = 1024

# ---------------------------------------------------------------- palette
BG_TOP = (255, 246, 227)      # warm cream
BG_BOT = (247, 220, 174)      # honey
GLOW = (255, 232, 190)        # soft halo behind the pup
OUTLINE = (201, 143, 78)      # warm caramel outline
FUR = (243, 210, 155)         # light tan fur
FUR_DARK = (217, 175, 107)    # tuft / shading tan
PATCH = (222, 178, 110)       # caramel forehead spot
MUZZLE = (251, 238, 211)      # pale cream muzzle + paws
EAR = (122, 74, 43)           # chocolate floppy ears
EAR_IN = (169, 113, 63)       # inner ear
EYE = (31, 18, 11)            # big dark eyes
NOSE = (46, 27, 18)
MOUTH = (122, 74, 43)
BLUSH = (242, 160, 160)
TONGUE = (242, 139, 155)
TONGUE_LINE = (217, 106, 126)
BROW = (185, 138, 78)
SPARKLE = (246, 196, 83)


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def lerp(a, b, t):
    return a + (b - a) * t


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)
        # vertical warm gradient background, one solid row at a time
        for y in range(H):
            t = y / (H - 1)
            r = int(round(lerp(BG_TOP[0], BG_BOT[0], t)))
            g = int(round(lerp(BG_TOP[1], BG_BOT[1], t)))
            b = int(round(lerp(BG_TOP[2], BG_BOT[2], t)))
            row = bytes((r, g, b)) * W
            self.px[y * W * 3:(y + 1) * W * 3] = row

    def blend(self, idx, color, a):
        """Blend color (r, g, b) over pixel at byte index idx with alpha a."""
        if a <= 0.0:
            return
        px = self.px
        if a >= 1.0:
            px[idx] = color[0]
            px[idx + 1] = color[1]
            px[idx + 2] = color[2]
            return
        inv = 1.0 - a
        px[idx] = int(color[0] * a + px[idx] * inv + 0.5)
        px[idx + 1] = int(color[1] * a + px[idx + 1] * inv + 0.5)
        px[idx + 2] = int(color[2] * a + px[idx + 2] * inv + 0.5)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0, rot=0.0):
        """Filled ellipse with a ~1.5px antialiased edge, optional rotation."""
        cosr = math.cos(rot)
        sinr = math.sin(rot)
        ext = max(rx, ry) + 3
        x0 = max(0, int(cx - ext))
        x1 = min(W - 1, int(cx + ext))
        y0 = max(0, int(cy - ext))
        y1 = min(H - 1, int(cy + ext))
        irx = 1.0 / rx
        iry = 1.0 / ry
        px = self.px
        for y in range(y0, y1 + 1):
            dy = y + 0.5 - cy
            base = y * W * 3
            for x in range(x0, x1 + 1):
                dx = x + 0.5 - cx
                u = dx * cosr + dy * sinr
                v = -dx * sinr + dy * cosr
                d = (u * irx) ** 2 + (v * iry) ** 2
                if d >= 1.2:
                    continue
                if d <= 0.92:
                    cov = 1.0
                else:
                    cov = (1.2 - d) / 0.28
                self.blend(base + x * 3, color, alpha * cov)

    def soft_ellipse(self, cx, cy, rx, ry, color, alpha=0.5):
        """Ellipse whose alpha fades smoothly from centre to edge."""
        x0 = max(0, int(cx - rx))
        x1 = min(W - 1, int(cx + rx))
        y0 = max(0, int(cy - ry))
        y1 = min(H - 1, int(cy + ry))
        for y in range(y0, y1 + 1):
            dy = (y + 0.5 - cy) / ry
            base = y * W * 3
            for x in range(x0, x1 + 1):
                dx = (x + 0.5 - cx) / rx
                d = dx * dx + dy * dy
                if d >= 1.0:
                    continue
                a = alpha * (1.0 - d) ** 1.6
                self.blend(base + x * 3, color, a)

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha)

    def poly(self, pts, color, alpha=1.0):
        """Filled convex polygon with antialiased edges (signed distance)."""
        n = len(pts)
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        x0 = max(0, int(min(xs) - 2))
        x1 = min(W - 1, int(max(xs) + 2))
        y0 = max(0, int(min(ys) - 2))
        y1 = min(H - 1, int(max(ys) + 2))
        edges = []
        for i in range(n):
            ax, ay = pts[i]
            bx, by = pts[(i + 1) % n]
            ex, ey = bx - ax, by - ay
            ln = math.hypot(ex, ey)
            edges.append((ax, ay, ex / ln, ey / ln))
        for y in range(y0, y1 + 1):
            base = y * W * 3
            py = y + 0.5
            for x in range(x0, x1 + 1):
                px_ = x + 0.5
                # Signed distance to each edge line (edges are unit length).
                # Interior has all distances the same sign, either winding.
                crs = []
                for ax, ay, ex, ey in edges:
                    crs.append((px_ - ax) * ey - (py - ay) * ex)
                if all(c >= 0 for c in crs):
                    signed = min(crs)
                elif all(c <= 0 for c in crs):
                    signed = min(-c for c in crs)
                else:
                    signed = -min(abs(c) for c in crs)
                if signed < -1.5:
                    continue
                cov = clamp(0.5 + signed / 1.5, 0.0, 1.0)
                self.blend(base + x * 3, color, alpha * cov)

    def stroke_bezier(self, p0, p1, p2, color, width, alpha=1.0):
        """Quadratic bezier stroke stamped with small circles."""
        length = math.hypot(p2[0] - p0[0], p2[1] - p0[1]) + math.hypot(
            p1[0] - p0[0], p1[1] - p0[1]
        )
        steps = max(8, int(length / 2.0))
        r = width / 2.0
        for i in range(steps + 1):
            t = i / steps
            mt = 1.0 - t
            x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
            y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
            self.circle(x, y, r, color, alpha)

    def sparkle(self, cx, cy, s, color, alpha=0.9):
        """Tiny four-point star sparkle (two crossed thin ellipses)."""
        self.ellipse(cx, cy, s, s * 0.30, color, alpha)
        self.ellipse(cx, cy, s * 0.30, s, color, alpha)


def draw_puppy(cv):
    # --- warm halo behind the pup -------------------------------------
    cv.soft_ellipse(512, 520, 430, 400, GLOW, 0.55)

    # --- floppy ears (behind the head) --------------------------------
    cv.ellipse(215, 480, 105, 210, EAR, rot=0.50)
    cv.ellipse(809, 480, 105, 210, EAR, rot=-0.50)
    cv.ellipse(215, 500, 62, 150, EAR_IN, alpha=0.9, rot=0.50)
    cv.ellipse(809, 500, 62, 150, EAR_IN, alpha=0.9, rot=-0.50)

    # --- head: caramel outline, then tan fur --------------------------
    cv.ellipse(512, 540, 330, 305, OUTLINE)
    cv.ellipse(512, 540, 320, 295, FUR)

    # --- little fur tuft on top ---------------------------------------
    cv.poly([(472, 262), (492, 218), (508, 258)], FUR_DARK)
    cv.poly([(500, 258), (520, 212), (538, 258)], FUR_DARK)
    cv.poly([(530, 260), (552, 222), (566, 264)], FUR_DARK)

    # --- caramel forehead spot over the left eye ----------------------
    cv.ellipse(392, 398, 122, 96, PATCH, alpha=0.9, rot=-0.18)

    # --- muzzle: pale cream cheeks ------------------------------------
    cv.ellipse(430, 640, 112, 82, MUZZLE)
    cv.ellipse(594, 640, 112, 82, MUZZLE)
    cv.ellipse(512, 652, 92, 70, MUZZLE)

    # --- blush ---------------------------------------------------------
    cv.ellipse(330, 622, 54, 30, BLUSH, alpha=0.5, rot=-0.15)
    cv.ellipse(694, 622, 54, 30, BLUSH, alpha=0.5, rot=0.15)

    # --- big glossy eyes ----------------------------------------------
    for cx in (395, 629):
        cv.circle(cx, 500, 60, EYE)
        cv.circle(cx - 20, 476, 17, (255, 255, 255))
        cv.circle(cx + 22, 518, 8, (255, 255, 255), alpha=0.9)

    # --- raised happy eyebrows ----------------------------------------
    cv.stroke_bezier((352, 420), (392, 398), (436, 410), BROW, 8)
    cv.stroke_bezier((588, 410), (632, 398), (672, 420), BROW, 8)

    # --- tiny nose (rounded triangle) ------------------------------------
    cv.poly([(468, 598), (556, 598), (512, 650)], NOSE)
    cv.circle(478, 602, 11, NOSE)
    cv.circle(546, 602, 11, NOSE)
    cv.circle(512, 644, 9, NOSE)
    cv.ellipse(494, 610, 12, 7, (255, 255, 255), alpha=0.85, rot=-0.3)

    # --- little "w" mouth ----------------------------------------------
    cv.stroke_bezier((512, 650), (512, 668), (500, 676), MOUTH, 6)
    cv.stroke_bezier((500, 676), (478, 690), (448, 664), MOUTH, 6)
    cv.stroke_bezier((512, 650), (512, 668), (524, 676), MOUTH, 6)
    cv.stroke_bezier((524, 676), (546, 690), (576, 664), MOUTH, 6)

    # --- tongue peeking out to one side --------------------------------
    cv.ellipse(548, 702, 34, 46, TONGUE, rot=0.18)
    cv.stroke_bezier((548, 672), (548, 700), (546, 728), TONGUE_LINE, 4)

    # --- whisker dots ---------------------------------------------------
    for cx, cy in ((402, 636), (418, 658), (400, 662),
                   (622, 636), (606, 658), (624, 662)):
        cv.circle(cx, cy, 3, OUTLINE, alpha=0.7)

    # --- tiny paws peeking in at the bottom -----------------------------
    cv.ellipse(390, 990, 135, 72, MUZZLE)
    cv.ellipse(634, 990, 135, 72, MUZZLE)
    for cx in (390, 634):
        for dx in (-40, 0, 40):
            cv.stroke_bezier((cx + dx, 952), (cx + dx, 968), (cx + dx, 984),
                             FUR_DARK, 5)

    # --- sparkles --------------------------------------------------------
    cv.sparkle(880, 178, 22, SPARKLE)
    cv.sparkle(150, 238, 16, SPARKLE, alpha=0.8)


def write_png(path, cv):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: None
        raw += cv.px[y * stride:(y + 1) * stride]
    data = zlib.compress(bytes(raw), 9)

    def chunk(tag, payload):
        out = struct.pack(">I", len(payload)) + tag + payload
        out += struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", data)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    cv = Canvas()
    draw_puppy(cv)
    write_png(os.path.join(outdir, "entry.png"), cv)


if __name__ == "__main__":
    main()
