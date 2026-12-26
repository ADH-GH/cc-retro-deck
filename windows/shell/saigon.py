#!/usr/bin/env python3
"""Saigon im Einschaltbildschirm: LOAD "ALF",8,1, Ho-Chi-Minh-Stadt bei Nacht.

Ablauf und Kopf wie nyc.py (links LOAD "ALF",8,1, SEARCHING FOR ALF ...), eigenes Bild: Saigon
am Fluss nach Sonnenuntergang. Landmark 81 als Buendel gestufter Roehren, der Bitexco Tower als
Lotusknospe mit Hubschrauberdeck, die Kathedrale Notre-Dame in rotem Backstein, davor die
Uferstrasse und der Saigon-Fluss mit Spiegelbild, rechts die Ba-Son-Bruecke mit schraegem
Pylon und Seilfaecher. Als C64-Bild auf Bildschirmblau, die Abtastzeile laedt den Himmel in
24 Bit nach. Ladebalken in Rot und Gelb wie die Flagge. Bei READY. fliesst der Moped-Strom auf
der Uferstrasse (weisse Scheinwerfer hin, rote Ruecklichter zurueck) und der Rahmen wird rot;
bei RUN leuchtet Landmark 81 von unten nach oben auf, die Seile der Bruecke gehen an,
Lichterlaternen treiben auf dem Fluss, und am Ende steigt das Tet-Feuerwerk in Rot und Gold.
Kopf "GREETINGS FROM HO CHI MINH CITY", am Ende "WELCOME, ALF!  XIN CHÀO SÀI GÒN!".

    saigon.py                Animation, etwa 12 s und 3 s Stand; Rueckgabe 2, wenn das
                             Fenster zu klein ist (dann boot.py nehmen)
    saigon.py --png N f      Bild N des Feldes als PNG, zur Kontrolle ohne Terminal
"""
import math
import os
import random
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boot  # noqa: E402
import nyc  # noqa: E402
from boot import at, RESET  # noqa: E402
from nyc import h32  # noqa: E402
from trek import (SCR, quantize, mix, add, smooth, geometry, write_png, bg,  # noqa: E402
                  F_SWEEP0, F_SWEEP1, F_READY, F_RUN, F_END)

RED, YELLOW = (218, 37, 29), (255, 205, 0)
WHITE = (250, 250, 250)
GLASS, DARK = (46, 54, 78), (30, 30, 46)
BRICK = (150, 62, 48)
CABLE = (120, 126, 146)
NAME = 'ALF'
F_LED0, F_LED1 = F_RUN, F_RUN + 14                          # Landmark 81 leuchtet auf
F_LANTERN = F_RUN + 4                                       # Laternen auf dem Fluss
F_BURSTS = [F_RUN + 16, F_RUN + 22, F_RUN + 28, F_END - 9]  # Tet-Feuerwerk
FW_COLS = [RED, YELLOW, (255, 150, 60), (255, 215, 90)]


def raster(cols, rows, f):
    """Ladebalken im Rahmen wie beim Schnelllader, in Rot und Gelb."""
    rng = random.Random(f * 7919)
    palette = (RED, RED, YELLOW, (120, 10, 10), (0, 0, 0))
    out = []
    for r in range(1, rows + 1):
        c = rng.choice(palette)
        if r <= boot.BORDER_ROWS or r > rows - boot.BORDER_ROWS:
            out.append(at(r, 1) + bg(c) + ' ' * cols)
        else:
            out.append(at(r, 1) + bg(c) + ' ' * boot.BORDER_COLS + at(r, cols - boot.BORDER_COLS + 1) + ' ' * boot.BORDER_COLS)
    return ''.join(out) + RESET


def line(x0, y0, x1, y1):
    """Pixel einer Strecke (Bresenham)."""
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        yield x0, y0
        if x0 == x1 and y0 == y1:
            return
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy


class Panel:
    def __init__(self, W, H):
        self.W, self.H = W, H
        yh = self.yh = int(H * 0.68)                      # Uferstrasse
        rng = random.Random(1698)                         # Gruendung von Saigon (Gia Dinh)
        top = max(2, int(H * 0.07))
        # Grundbebauung: Hochhaeuser mit Fensterraster
        self.top = [yh] * W
        x = 0
        while x < W:
            w = rng.randint(max(2, W // 30), max(4, W // 14))
            h = int(yh * (rng.uniform(0.10, 0.30) if rng.random() < 0.6 else rng.uniform(0.30, 0.45)))
            for i in range(x, min(W, x + w)):
                self.top[i] = yh - h
            x += w + rng.randint(0, 1)
        self.parts = {}                                   # (x, y) -> Teil der Wahrzeichen
        # Notre-Dame: zwei Tuerme mit Eisenhelm, Kirchenschiff, roter Backstein
        nx, tw = int(W * 0.08), max(2, round(W / 40))
        n_top = yh - int((yh - top) * 0.42)
        spire0 = n_top + int((yh - n_top) * 0.35)
        for t in range(2):
            tx = nx + t * (tw + max(3, W // 22))
            for y in range(spire0, yh):
                for x in range(tx, tx + tw):
                    self.parts[(x, y)] = 'brick'
            for y in range(n_top, spire0):
                k = (y - n_top) / max(1, spire0 - n_top)
                cx = tx + (tw - 1) / 2
                hw = (tw - 1) / 2 * k + 0.2
                for x in range(round(cx - hw), round(cx + hw) + 1):
                    self.parts[(x, y)] = 'iron'
        nave_top = yh - int((yh - n_top) * 0.40)
        for x in range(nx + tw, nx + tw + max(3, W // 22)):
            for y in range(nave_top, yh):
                self.parts.setdefault((x, y), 'brick')
        for x in range(nx + tw + 1, nx + tw + max(3, W // 22) - 1, 2):
            self.parts[(x, nave_top + 2)] = 'rose'
        # Bitexco: Lotusknospe, oben schmal, Hubschrauberdeck nach links
        self.bx = bx = int(W * 0.40)
        bw = max(6, W // 13)
        b_top = yh - int((yh - top) * 0.66)
        for y in range(b_top, yh):
            t = (yh - y) / (yh - b_top)                   # 0 unten, 1 oben
            half = bw / 2 * (1 - 0.62 * t ** 1.6)
            for x in range(round(bx - half), round(bx + half) + 1):
                self.parts[(x, y)] = 'bitexco'
        for y in range(b_top - max(2, H // 20), b_top):   # Krone
            self.parts[(bx, y)] = 'bitexco'
        self.pad_y = yh - int((yh - b_top) * 0.74)
        t = (yh - self.pad_y) / (yh - b_top)
        half = bw / 2 * (1 - 0.62 * t ** 1.6)
        self.pad = (round(bx - half) - max(3, W // 28), round(bx - half))
        for x in range(*self.pad):
            self.parts[(x, self.pad_y)] = 'pad'
        # Landmark 81: Buendel gestufter Roehren, die mittlere am hoechsten
        self.lx = lx = int(W * 0.68)
        tube = max(2, W // 50)
        n = 5
        self.l_top = l_top = top
        step = max(2, int((yh - l_top) * 0.09))
        x0 = lx - (n * tube) // 2
        for k in range(n):
            ty = l_top + abs(k - n // 2) * step + (step // 2 if k < n // 2 else 0)
            for x in range(x0 + k * tube, x0 + (k + 1) * tube):
                for y in range(ty, yh):
                    self.parts[(x, y)] = 'edge' if x == x0 + k * tube and k else 'l81'
        for y in range(l_top - max(2, H // 16), l_top):   # Antenne
            self.parts[(lx, y)] = 'l81'
        # Ba-Son-Bruecke: schraeger Pylon rechts, Seilfaecher zum Deck ueber dem Fluss
        self.deck = yh + 3
        self.d0 = int(W * 0.52)
        px0, py1 = int(W * 0.90), int(H * 0.24)
        self.pylon = list(line(px0, self.deck, px0 - max(2, W // 30), py1))
        self.cables = []
        for i in range(1, 7):
            ax, ay = self.pylon[int(len(self.pylon) * (0.55 + 0.07 * i))]
            fx = px0 - int((px0 - self.d0) * i / 6.5)
            self.cables.append(list(line(ax, ay, fx, self.deck)))
            bx2 = min(W - 1, px0 + max(1, W // 40) * i // 2)
            self.cables.append(list(line(ax, ay, bx2, self.deck)))
        # Himmel: tropische Daemmerung, oben Indigo, ueber dem Horizont Rot und Orange
        self.sky = []
        for y in range(H):
            t = y / max(1, yh)
            if t < 0.55:
                c = mix((12, 14, 52), (70, 34, 110), t / 0.55)
            else:
                c = mix((70, 34, 110), (235, 96, 60), min(1, (t - 0.55) / 0.45))
            self.sky.append([c] * W)
        self.stars = [(rng.randrange(W), rng.randrange(max(1, int(yh * 0.35))), rng.random()) for _ in range(max(6, W * H // 220))]
        self.lanterns = [(rng.uniform(0, W), rng.uniform(0.15, 0.9), rng.uniform(0.15, 0.45), rng.random(), F_LANTERN + rng.randrange(18))
                         for _ in range(max(8, W // 8))]
        self.burst_at = [(W * 0.55, H * 0.18), (W * 0.82, H * 0.12), (W * 0.25, H * 0.16), (W * 0.62, H * 0.24)]
        self.sparks = [[(rng.uniform(0, 2 * math.pi), rng.uniform(0.3, 1.0), rng.random() < 0.2)
                        for _ in range(max(40, W // 2))] for _ in F_BURSTS]

    def frame(self, f):
        W, H, yh = self.W, self.H, self.yh
        sweep = H * smooth((f - F_SWEEP0) / (F_SWEEP1 - F_SWEEP0)) if f >= F_SWEEP0 else -1
        buf = [[(self.sky[y][x] if y < sweep else SCR) for x in range(W)] for y in range(yh + 2)]
        for sx, sy, tw in self.stars:
            a = 0.4 + 0.6 * (0.5 + 0.5 * math.sin(f * 0.35 + tw * 6.3))
            buf[sy][sx] = add(buf[sy][sx], WHITE, a * 0.5)
        # Tet-Feuerwerk: Funken mit eigener Richtung, Schweif und Schwerkraft
        for i, t0 in enumerate(F_BURSTS):
            if f < t0:
                continue
            age = f - t0
            cx, cy = self.burst_at[i]
            if age < 3:                                   # aufsteigende Rakete
                y = int(yh - (yh - cy) * (age + 1) / 3)
                if 0 <= y < yh:
                    buf[y][int(cx)] = (255, 240, 200)
                continue
            t = age - 2
            last = i == len(F_BURSTS) - 1                 # die letzte steht im Standbild noch
            fade = 1.0 if last else max(0.0, 1 - t / 16)
            col = FW_COLS[i % len(FW_COLS)]
            reach = H * 0.16
            for k, (ang, sp, spark) in enumerate(self.sparks[i]):
                for back, a in ((0, 1.0), (1, 0.5), (2, 0.25)):
                    dd = reach * sp * (1 - math.exp(-max(0, t - back) / 3))
                    x = round(cx + math.cos(ang) * dd * 1.3)
                    y = round(cy + math.sin(ang) * dd + 0.012 * max(0, t - back) ** 2 * H / 10)
                    if 0 <= x < W and 0 <= y < yh:
                        c = WHITE if spark and back == 0 and sp > 0.7 and (f + k) % 3 == 0 else col
                        buf[y][x] = mix(buf[y][x], c, fade * a)
        # Grundbebauung
        for x in range(W):
            for y in range(self.top[x], yh):
                lit = x % 2 == 0 and y % 2 == 0 and h32(x, y) % 3 != 0 and y > self.top[x]
                buf[y][x] = (255, 214, 150) if lit else DARK
        # Wahrzeichen
        led = yh - (yh - self.l_top + 2) * smooth((f - F_LED0) / (F_LED1 - F_LED0)) if f >= F_LED0 else yh + 1
        for (x, y), part in self.parts.items():
            if not (0 <= x < W and 0 <= y < yh):
                continue
            if part == 'brick':
                buf[y][x] = BRICK if (x + y) % 3 else (170, 80, 60)
            elif part == 'iron':
                buf[y][x] = (90, 96, 110)
            elif part == 'rose':
                buf[y][x] = (255, 200, 120)
            elif part == 'bitexco':
                stripe = (x - self.bx) % 3 == 0
                buf[y][x] = (150, 170, 200) if stripe else (70, 84, 112)
            elif part == 'pad':
                buf[y][x] = (200, 200, 210)
            else:                                         # Landmark 81
                if y >= led:
                    u = (y - self.l_top) / max(1, yh - self.l_top)
                    c = mix(YELLOW, (255, 245, 220), u)
                    if part == 'edge':
                        c = mix(c, RED, 0.5)
                    shimmer = 0.85 + 0.15 * math.sin(f * 0.5 + y * 0.6)
                    buf[y][x] = (int(c[0] * shimmer), int(c[1] * shimmer), int(c[2] * shimmer))
                else:
                    win = y % 2 == 0 and h32(x, y, 81) % 4 == 0
                    buf[y][x] = (230, 220, 180) if win else (GLASS if part == 'l81' else (36, 40, 60))
        if (f // 6) % 2 == 0:                             # Positionslichter
            buf[self.pad_y - 1][self.pad[0]] = RED
            ay = self.l_top - max(2, H // 16)
            if 0 <= ay < yh:
                buf[ay][self.lx] = RED
        # Uferstrasse mit Moped-Strom
        for x in range(W):
            buf[yh][x] = (34, 30, 40)
            buf[yh + 1][x] = (26, 24, 34)
        if f >= F_READY:
            for k in range(max(10, W // 5)):
                x = int((k * 5.3 + h32(k, 1) % 4 + (f - F_READY) * 1.6) % W)
                buf[yh][x] = (255, 250, 220)
                x = int((k * 6.1 + h32(k, 2) % 5 - (f - F_READY) * 1.3) % W)
                buf[yh + 1][x] = (230, 40, 30)
        # Saigon-Fluss mit Spiegelbild
        for y in range(yh + 2, H):
            depth = (y - yh) / max(1, H - yh)
            src = max(0, 2 * yh - y)
            row = []
            for x in range(W):
                off = int(round(math.sin(y * 1.7 + f * 0.45 + x * 0.17) * 1.3))
                c = buf[src][min(W - 1, max(0, x + off))]
                row.append(mix(c, (10, 14, 40) if y < sweep else (20, 26, 120), 0.5 + 0.35 * depth))
            buf.append(row)
        # Ba-Son-Bruecke: Deck, Pylon, Seile (bei RUN in Farbe)
        on = f >= F_LED0
        for x in range(self.d0, W):
            buf[self.deck][x] = (80, 84, 100)
            if x % 3 == 0 and f >= F_READY:
                buf[self.deck][x] = (255, 220, 150)
        for i, cable in enumerate(self.cables):
            c = mix(CABLE, (120, 200, 255) if i % 2 == 0 else (255, 120, 200), 0.5 + 0.5 * math.sin(f * 0.3 + i)) if on else CABLE
            for x, y in cable:
                if 0 <= x < W and 0 <= y < H and y < self.deck:
                    buf[y][x] = mix(buf[y][x], c, 0.75)
        for x, y in self.pylon:
            for dx in (0, 1):
                if 0 <= x + dx < W and 0 <= y < H:
                    buf[y][x + dx] = (200, 200, 214) if on else (140, 144, 160)
        # Lichterlaternen treiben auf dem Fluss
        for lx, ly, sp, ph, t0 in self.lanterns:
            if f < t0:
                continue
            x = int((lx + (f - t0) * sp) % W)
            y = yh + 4 + int(ly * (H - yh - 5))
            if self.deck - 1 <= y <= self.deck + 1:
                continue
            fl = 0.75 + 0.25 * math.sin(f * 0.8 + ph * 6.3)
            if 0 <= y < H:
                buf[y][x] = mix((255, 120, 40), (255, 220, 120), fl)
                if y - 1 > yh + 2:
                    buf[y - 1][x] = mix(buf[y - 1][x], (255, 160, 60), 0.4 * fl)
        for y in range(H):
            if y < sweep:
                continue
            row = buf[y]
            for x in range(0, W, 2):
                q = quantize(row[x], x, y)
                row[x] = q
                if x + 1 < W:
                    row[x + 1] = q
        if 0 <= sweep < H:
            y = int(sweep)
            for x in range(W):
                buf[y][x] = mix(YELLOW, RED, x / W)
        return buf


if __name__ == '__main__':
    if '--png' in sys.argv:
        i = sys.argv.index('--png')
        n, path = int(sys.argv[i + 1]), sys.argv[i + 2]
        g = geometry(137, 39)
        W, H = g[10] - g[9] + 1, 2 * (g[12] - g[11] + 1)
        p = Panel(W, H)
        for f in range(n + 1):
            buf = p.frame(f)
        write_png(path, buf)
    else:
        sys.exit(nyc.main(NAME, Panel, 'GREETINGS FROM HO CHI MINH CITY', RED, YELLOW,
                          finale=f'WELCOME, {NAME}!  XIN CHÀO SÀI GÒN!',
                          finale_border=RED, finale_at=F_BURSTS[0], border_at=F_READY, raster=raster) or 0)
