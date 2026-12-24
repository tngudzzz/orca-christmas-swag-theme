"""orca-christmas-swag-theme 배경 영상 생성기. 필요: numpy, pillow, ffmpeg.
미리보기: render.py frame <초> <out.png>   전체: render.py all (맥북용은 끝에 mac 추가)
"""
import math, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, FPS, T = 1920, 1080, 24, 40          # Orca 제한: 60초, 8MB, 2,304,000픽셀
# 왼쪽 사이드바를 연 상태의 채팅 입력창 위치(영상 좌표: 좌, 우, 위, 아래). 레이아웃이 바뀌면 여기만 고칩니다.
# monitor = 1920x1080 창, mac = 1280x800 창(영상이 세로에 맞춰 0.741배로 줄고 좌우가 잘림)
MAC = 'mac' in sys.argv
BOX_L, BOX_R, BOX_TOP, BOX_BOTTOM = (644, 1609, 829, 980) if MAC else (696, 1501, 872, 998)
OUT = 'snow-mac' if MAC else 'snow'
SS = 2
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
rng = np.random.default_rng(1224)


def lerp(a, b, t): return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def scene():
    w, h = W * SS, H * SS
    stops = [(0, (9, 13, 38)), (.35, (24, 27, 66)), (.6, (66, 46, 88)), (.75, (112, 66, 92)), (1, (112, 66, 92))]
    ys = np.linspace(0, 1, h)
    sky = np.stack([np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops]) for c in range(3)], 1)
    im = Image.fromarray(np.repeat(sky[:, None], w, 1).astype('uint8')).convert('RGB')
    d = ImageDraw.Draw(im)
    S = lambda *p: [v * SS for v in p]
    for _ in range(260):
        x, y = rng.uniform(0, W), rng.uniform(0, 520) * rng.uniform(.3, 1)
        r = rng.choice([.5, .7, 1.1], p=[.6, .3, .1]); c = int(rng.uniform(120, 235))
        d.ellipse(S(x - r, y - r, x + r, y + r), fill=(c, c, min(255, c + 15)))
    glow = Image.new('RGB', im.size); g = ImageDraw.Draw(glow)
    g.ellipse(S(1580, 150, 1780, 350), fill=(120, 112, 100))
    im = Image.fromarray(np.minimum(255, np.asarray(im).astype(int) + np.asarray(glow.filter(ImageFilter.GaussianBlur(70 * SS)))).astype('uint8'))
    d = ImageDraw.Draw(im); d.ellipse(S(1635, 205, 1725, 295), fill=(255, 243, 214))
    for cx, cy, r in ((1662, 238, 9), (1693, 262, 13), (1690, 228, 6)): d.ellipse(S(cx - r, cy - r, cx + r, cy + r), fill=(243, 226, 192))

    def ridge(base, amp, col, seed, step=6, snow=None):
        r = np.random.default_rng(seed); ph = r.uniform(0, 6.3, 6)
        f = lambda x: base - amp * sum(math.sin(x * k / 1920 * 6.28 + p) / k ** .8 for k, p in zip((1.3, 2.2, 4.1, 7, 12, 19), ph)) / 2
        pts = [(x, f(x)) for x in range(0, W + step, step)]
        d.polygon([tuple(S(*p)) for p in pts] + [(w, h), (0, h)], fill=col)
        if snow: d.line([tuple(S(*p)) for p in pts], fill=snow, width=3 * SS)
        return f

    def pine(x, y, s, col, snow, k=1):
        d.rectangle(S(x - s * .04, y - s * .1, x + s * .04, y), fill=lerp(col, (30, 15, 15), .5))
        for i in range(5):
            top, bw = y - s + i * s * .165, s * (.13 + i * .062); bot = top + s * .3
            d.polygon([tuple(S(*p)) for p in ((x, top), (x + bw, bot), (x + bw * .4, bot - s * .03), (x, bot + s * .015), (x - bw * .4, bot - s * .03), (x - bw, bot))], fill=lerp(col, (0, 0, 0), .06 * i))
            d.polygon([tuple(S(*p)) for p in ((x, top), (x + bw * .62 * k, top + s * .19 * k), (x + bw * .25 * k, top + s * .15 * k), (x, top + s * .2 * k), (x - bw * .3 * k, top + s * .14 * k), (x - bw * .62 * k, top + s * .19 * k))], fill=snow)

    ridge(600, 120, (62, 58, 104), 3, snow=(120, 118, 165)); ridge(660, 80, (50, 52, 94), 8, snow=(98, 102, 150))
    f = ridge(740, 36, (58, 68, 112), 5)
    for x in np.sort(rng.uniform(0, W, 75)): pine(x, f(x) + 14, rng.uniform(50, 100), (24, 42, 62), (96, 112, 152))
    f = ridge(800, 34, (78, 92, 142), 12)

    def house(x, y, s, wall, door):
        d.rectangle(S(x, y - .52 * s, x + s, y), fill=wall)
        for i in range(1, 6): d.line(S(x, y - .52 * s * i / 6, x + s, y - .52 * s * i / 6), fill=lerp(wall, (0, 0, 0), .22), width=SS)
        d.rectangle(S(x + .7 * s, y - 1.12 * s, x + .82 * s, y - .7 * s), fill=lerp(wall, (30, 20, 20), .5))
        d.rounded_rectangle(S(x + .675 * s, y - 1.17 * s, x + .845 * s, y - 1.09 * s), 5 * SS, fill=(214, 224, 246))
        d.polygon([tuple(S(*p)) for p in ((x - .12 * s, y - .48 * s), (x + .5 * s, y - 1.02 * s), (x + 1.12 * s, y - .48 * s))], fill=(60, 34, 40))
        d.line(S(x - .13 * s, y - .5 * s, x + .5 * s, y - 1.05 * s, x + 1.13 * s, y - .5 * s), fill=(214, 224, 246), width=int(.11 * s * SS), joint='curve')
        for ex in (x - .13 * s, x + 1.13 * s): d.ellipse(S(ex - .055 * s, y - .555 * s, ex + .055 * s, y - .445 * s), fill=(214, 224, 246))
        for wx in (.12, .66):
            d.rectangle(S(x + (wx - .02) * s, y - .4 * s, x + (wx + .24) * s, y - .15 * s), fill=(70, 36, 34))
            d.rectangle(S(x + wx * s, y - .38 * s, x + (wx + .2) * s, y - .17 * s), fill=(255, 205, 112))
            WINDOWS.append((x + wx * s, y - .38 * s, .2 * s, .21 * s))
            d.line(S(x + (wx + .1) * s, y - .38 * s, x + (wx + .1) * s, y - .17 * s), fill=(96, 50, 40), width=2 * SS)
            d.line(S(x + wx * s, y - .275 * s, x + (wx + .2) * s, y - .275 * s), fill=(96, 50, 40), width=2 * SS)
            d.rounded_rectangle(S(x + (wx - .03) * s, y - .165 * s, x + (wx + .23) * s, y - .13 * s), 3 * SS, fill=(222, 230, 248))
        d.rounded_rectangle(S(x + .4 * s, y - .36 * s, x + .58 * s, y), 6 * SS, fill=door)
        r = .06 * s; cx, cy = x + .49 * s, y - .25 * s
        d.ellipse(S(cx - r, cy - r, cx + r, cy + r), outline=(64, 140, 86), width=int(.028 * s * SS)); d.ellipse(S(cx - 3, cy + r - 5, cx + 4, cy + r + 2), fill=(226, 58, 64))

    house(1130, f(1170) + 16, 92, (120, 52, 50), (48, 88, 70)); house(930, f(960) + 14, 74, (96, 62, 70), (130, 44, 48))
    for x, s in ((345, 210), (412, 160), (690, 150), (1440, 140), (1880, 240)): pine(x, f(x) + 40, s, (26, 58, 58), (150, 168, 206))
    house(470, 868, 178, (142, 48, 50), (40, 96, 72))
    ridge(905, 26, (112, 128, 178), 21, snow=(150, 166, 212))
    # 큰 트리
    tx, ty, s = 1722, 925, 430; pine(tx, ty, s, (40, 148, 99), (178, 196, 230), .5)
    star = [(tx + (40 if i % 2 == 0 else 17) * math.sin(i * math.pi / 5), ty - s - 15 - (40 if i % 2 == 0 else 17) * math.cos(i * math.pi / 5)) for i in range(10)]
    STAR.extend(star)                       # 깜빡이므로 frame()에서 그립니다
    for gx, gw, gh, c, rb in ((1708, 44, 38, (190, 48, 56), (250, 214, 130)), (1762, 46, 46, (44, 118, 84), (240, 236, 226))):
        d.rectangle(S(gx, 938 - gh, gx + gw, 938), fill=c); d.rectangle(S(gx + gw * .42, 938 - gh, gx + gw * .58, 938), fill=rb)
        d.ellipse(S(gx + gw * .22, 928 - gh, gx + gw * .5, 940 - gh), outline=rb, width=3 * SS); d.ellipse(S(gx + gw * .5, 928 - gh, gx + gw * .78, 940 - gh), outline=rb, width=3 * SS)
    ridge(1012, 14, (92, 106, 156), 33, snow=(126, 142, 190))
    # 입력창이 다른 자리에 있어도 눈더미가 떠 보이지 않게 받치는 통나무 벤치(평소엔 입력창에 가려짐)
    d.rounded_rectangle(S(BOX_L + 14, BOX_TOP + 4, BOX_R - 14, BOX_TOP + 44), 18 * SS, fill=(84, 52, 46))
    for lx in (BOX_L + 90, BOX_R - 120): d.rectangle(S(lx, BOX_TOP + 40, lx + 30, BOX_TOP + 100), fill=(66, 40, 38))
    # 전구 줄
    x = -40
    while x < W:
        span, sag = 260, 44; pts = [(x + span * i / 24, 62 + sag * (1 - (2 * i / 24 - 1) ** 2)) for i in range(25)]
        d.line([tuple(S(*p)) for p in pts], fill=(30, 44, 44), width=3 * SS)
        for i in range(2, 24, 4): BULBS.append((pts[i][0], pts[i][1] + 9, 7, len(BULBS)))
        x += span
    for j in range(5):
        for u in np.linspace(-1, 1, 4 + 2 * j):
            bx = tx + (21 + 20 * j) * u
            if j < 4 or bx > 1705: BULBS.append((bx, 550 + 71 * j + (12 + 2 * j) * (1 - u * u), 6, len(BULBS)))   # 맨 아랫줄 왼쪽은 눈사람 모자와 겹침
    return np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32)


BULBS, WINDOWS, STAR = [], [], []
COLORS = [(255, 72, 72), (255, 200, 92), (92, 214, 130), (110, 178, 255), (255, 240, 214)]


def disc(r, soft):
    n = int(r + soft * 3) + 2; y, x = np.mgrid[-n:n + 1, -n:n + 1]
    return lambda fx, fy: np.exp(-np.maximum(0, np.hypot(x - fx, y - fy) - r) ** 2 / (2 * soft ** 2)), n


def stamp(img, x, y, kern, col, a, add=False):
    f, n = kern; ix, iy = int(math.floor(x)), int(math.floor(y)); m = f(x - ix, y - iy)
    x0, y0, x1, y1 = max(0, ix - n), max(0, iy - n), min(W, ix + n + 1), min(H, iy + n + 1)
    if x0 >= x1 or y0 >= y1: return
    m = (m[y0 - iy + n:y1 - iy + n, x0 - ix + n:x1 - ix + n] * a)[..., None].astype(np.float32); p = img[y0:y1, x0:x1]
    p += m * np.asarray(col, np.float32) if add else m * (np.asarray(col, np.float32) - p)


# 눈송이: 40초 동안 정수 바퀴를 돌아 처음과 끝이 이어집니다.
FLAKES = []
for n, rad, cyc, alpha, sway in ((460, (.8, 1.4), (1, 2), .55, 14), (290, (1.7, 2.7), (2, 3), .85, 24), (95, (3.2, 5.2), (3, 5), .95, 38)):
    for _ in range(n):
        r = rng.uniform(*rad)
        FLAKES.append((rng.uniform(0, W), rng.uniform(0, 1), int(rng.integers(cyc[0], cyc[1] + 1)), rng.uniform(.6, 1) * sway, int(rng.integers(3, 8)), rng.uniform(0, 6.3), disc(r * .55, r * .5), alpha * rng.uniform(.7, 1)))
XS = np.arange(BOX_L - 16, BOX_R + 17, dtype=np.float32)
_u = (XS - (BOX_L + BOX_R) / 2) / ((BOX_R - BOX_L) / 2 + 12)
ENV = np.clip(1 - np.abs(_u) ** 9, 0, 1) ** .5
_ph = rng.uniform(0, 6.3, 7)
LUMP = sum(np.sin(XS / l + p) * a for l, p, a in zip((118, 71, 47, 29, 18), _ph, (1, .8, .5, .25, .12))) / 1.6
SPARK = rng.uniform(0, 1, (150, len(XS))) > .9965
PUFFS = [(rng.uniform(BOX_L, BOX_R), rng.uniform(0, .5), rng.uniform(25, 95), rng.uniform(-20, -4), rng.uniform(1.4, 3.2), rng.uniform(.3, .8)) for _ in range(170)]   # 바람에 날리는 가루
CYCLE, SLIDE = 20, 17                       # 20초마다: 17초까지 쌓이고 나머지 동안 흩어집니다(T의 약수여야 이어짐)
FALL, SEEN, REST = 105, 3.4, 2              # 지붕에 앉는 눈송이: 낙하 속도(px/초), 닿기 전 보이는 시간, 닿은 뒤 그 자리에 남는 시간
_n = 230
LAND = np.stack([rng.permutation(np.linspace(BOX_L + 8, BOX_R - 8, _n)) + rng.uniform(-3, 3, _n), np.linspace(.2, SLIDE - REST, _n), rng.uniform(.6, 1.4, _n)], 1)  # x, 닿는 시각, 크기
DRIFT = 1 + .12 * LUMP                      # 눈이 더 모이는 자리와 덜 모이는 자리


def height(t):
    """t초의 눈 두께. 닿은 눈은 튀거나 퍼지지 않고, 표면이 천천히 올라가기만 합니다."""
    x, at, m = LAND.T; g = np.clip((t - at) / 1.8, 0, 1); g = g * g * (3 - 2 * g)
    k = np.clip((t - SLIDE) / 2.6, 0, 1); keep = 1 - k * k * (3 - 2 * k)
    snow = np.exp(-((XS[:, None] - x) / 34) ** 2 / 2) @ (g * m) * (40 * (BOX_R - BOX_L) / _n / (34 * 2.507))
    return ENV * (14 + 2 * LUMP + keep * DRIFT * snow)


def pile(img, t):
    t %= CYCLE; h = height(t); g = min(1, h.mean() / 48); top = BOX_TOP + 1 - h
    for (x, at, m), y, kern, sway in zip(LAND, LAND_Y, LAND_K, LAND_S):
        left = (at - t) % CYCLE
        if left < SEEN: stamp(img, x + 16 * math.sin(left * 1.5 + sway) * min(1, left / 2), y - left * FALL, kern, (255, 255, 255), min(1, (SEEN - left) / 1.2))
        elif CYCLE - left < REST: stamp(img, x, y, kern, (255, 255, 255), 1)     # 닿은 자리에 멈춰 있다가 쌓이는 눈에 묻힘
    y0, y1 = BOX_TOP - 150, BOX_TOP + 40; x0 = int(XS[0]); ys = np.arange(y0, y1, dtype=np.float32)[:, None]
    corner = np.maximum(BOX_L + 9 - XS, XS - (BOX_R - 9))            # 모서리 밖으로 살짝 늘어진 눈
    bottom = np.where(corner > 0, BOX_TOP + (8 + 17 * g) * np.clip(1 - (corner / 25) ** 2, 0, 1) ** .5, BOX_TOP + 14)
    a = np.clip(ys - top + .5, 0, 1) * np.clip(bottom - ys + .5, 0, 1) * (ENV > .02)
    dep = np.clip((ys - top - 8) / 40, 0, 1); slope = np.gradient(h)[None]
    col = np.array([255, 255, 255]) * (1 - dep[..., None]) + np.array([148, 178, 229]) * dep[..., None]
    col = col * (1 - (np.clip(-slope, 0, .5) * np.clip(1 - (ys - top) / 22, 0, 1))[..., None] * .35)
    row = np.clip((ys - top).astype(int), 0, 149); tw = .5 + .5 * math.sin(t * 2 * math.pi * 12 / T)
    col = col + (SPARK[row, np.arange(len(XS))[None]] * 60 * tw)[..., None]
    p = img[y0:y1, x0:x0 + len(XS)]; a = a[..., None].astype(np.float32); p += a * (np.minimum(255, col).astype(np.float32) - p)
    for x, dly, vx, vy, r, al in PUFFS:
        k = t - SLIDE - dly * 2
        if 0 < k < 2.0:
            px, py = x + vx * k, BOX_TOP - 20 - 10 * r + vy * k + 5 * k * k
            stamp(img, px, py, disc(r * .4, r * .7), (255, 255, 255), al * min(1, k * 2) * (1 - k / 2.0))


LAND_Y = [BOX_TOP + 1 - height(at)[int(x - XS[0])] for x, at, _ in LAND]
LAND_K = [disc(1.7 * m, 1.1) for *_, m in LAND]
LAND_S = rng.uniform(0, 6.3, _n)
# Orca는 채팅 화면에서 배경을 최대 20%만 비춥니다. 풍경을 눌러야 흰 눈이 도드라집니다.
BASE = (255 * (scene() / 255) ** 1.7).astype(np.float32)
STAR_X, STAR_Y, STAR_N = 1722, 480, 46
_m = Image.new('L', (STAR_N * 2 * SS,) * 2); ImageDraw.Draw(_m).polygon([((x - STAR_X + STAR_N) * SS, (y - STAR_Y + STAR_N) * SS) for x, y in STAR], fill=255)
STAR_M = (np.asarray(_m.resize((STAR_N * 2,) * 2, Image.LANCZOS)) / 255)[..., None].astype(np.float32)
_r = np.abs(np.arange(-90, 91)); _ray = np.exp(-_r / 28)[None] * np.exp(-(_r[:, None] / 3.2) ** 2)
STAR_RAY = (lambda fx, fy: np.minimum(1, _ray + _ray.T)), 90
BULB_K, HALO, BHALO = disc(3.0, 1.5), disc(0, 13), disc(0, 9)


def blink(a):
    """0(꺼짐)~1(켜짐). 사인보다 켜짐과 꺼짐이 오래 머뭅니다."""
    return .5 + .5 * math.tanh(2.5 * math.sin(a)) / math.tanh(2.5)


def ramp(t, *keys):
    """(시각, 값) 목록 사이를 부드럽게 잇습니다."""
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t < t1: k = max(0, (t - t0) / (t1 - t0)); return a + (b - a) * k * k * (3 - 2 * k)
    return keys[-1][1]


def grade(c): return tuple(int(255 * (v / 255) ** 1.7) for v in c)


def sprite(img, x, y, half, up, draw, ang=0, alpha=1, dn=14):
    """발 위치 (x, y)를 축으로 ang도 기울인 움직이는 그림. draw(d, P)의 좌표는 발이 (0, 0)이고 위가 음수입니다."""
    k = 3; im = Image.new('RGBA', (2 * half * k, (up + dn) * k)); d = ImageDraw.Draw(im)
    draw(d, lambda *p: [(v + (up if n % 2 else half)) * k for n, v in enumerate(p)], k)
    im = im.rotate(-ang, Image.BICUBIC, center=(half * k, up * k)).convert('RGBa').resize((2 * half, up + dn), Image.BOX)
    m = np.asarray(im).astype(np.float32) * alpha; x0, y0 = round(x) - half, round(y) - up
    m = m[max(0, -y0):max(0, H - y0), max(0, -x0):max(0, W - x0)]                     # 화면 밖은 잘라냄
    if m.size: p = img[max(0, y0):max(0, y0) + m.shape[0], max(0, x0):max(0, x0) + m.shape[1]]; p += m[..., :3] - p * m[..., 3:] / 255


def snowman(img, t):
    w = 2 * math.pi / T; nod = math.sin(w * 10 * t - .6); wave = math.radians(38 + 24 * math.sin(w * 30 * t))
    def draw(d, P, k):
        E = lambda x, y, r, c: d.ellipse(P(x - r, y - r, x + r, y + r), fill=grade(c)); wood = (196, 132, 88)
        def arm(x, y, a, n):
            ex, ey = x + n * math.cos(a), y - n * math.sin(a); d.line(P(x, y, ex, ey), fill=grade(wood), width=4 * k)
            for f in (-.6, .5): d.line(P(ex, ey, ex + 9 * math.cos(a + f), ey - 9 * math.sin(a + f)), fill=grade(wood), width=3 * k)
        arm(-22, -46, math.radians(205), 13)
        E(0, -30, 36, (176, 192, 228)); d.ellipse(P(-36, -66, 26, -3), fill=grade((232, 238, 252)))
        arm(24, -48, wave, 24)
        for by in (-38, -24): E(-2.5, by, 2.6, (26, 24, 40))
        q = 5 * nod                                                     # 머리는 몸보다 더 갸우뚱
        E(q, -82, 25, (176, 192, 228)); d.ellipse(P(q - 25, -107, q + 18, -64), fill=grade((232, 238, 252)))
        for ex in (-9, 7): E(q + ex, -87.5, 2.6, (26, 24, 40))
        d.polygon(P(q - 2, -83, q - 24, -77, q - 2, -76), fill=grade((244, 140, 62)))
        d.rounded_rectangle(P(q * .6 - 25, -66, q * .6 + 25, -55), 5 * k, fill=grade((204, 50, 58))); d.rounded_rectangle(P(q * .6 + 6, -60, q * .6 + 17, -30), 4 * k, fill=grade((184, 42, 50)))
        d.polygon(P(q - 22, -100, q + 22, -100, q + 26 + 4 * nod, -140), fill=grade((204, 50, 58))); d.rounded_rectangle(P(q - 25, -106, q + 25, -95), 6 * k, fill=grade((244, 246, 252))); E(q + 26.5 + 4 * nod, -140.5, 7.5, (244, 246, 252))
    sprite(img, 1658, 946, 80, 170, draw, 4.5 * math.sin(w * 10 * t))


# 산타 썰매: 20초마다 한 번, 오른쪽 끝에서 나와 달(1680, 250) 앞을 지나 작아지며 사라짐
FLY_AT, FLY_LEN = 2, 10.5
DUST = [(rng.uniform(-9, 9), rng.uniform(-7, 9), rng.uniform(.8, 2), rng.uniform(0, 6.3)) for _ in range(46)]


def santa_path(u): return 2070 - 700 * u * (1.25 - .25 * u), 332 - 200 * u ** 1.6, 1.15 - .75 * u


def santa(img, t):
    t = t % 20 - FLY_AT; u = t / FLY_LEN
    for j, (dx, dy, rr, ph) in enumerate(DUST):                         # 썰매가 지나간 자리에 남는 금빛 가루
        lag = .25 + j * .055; v = (t - lag) / FLY_LEN
        if 0 < v < 1:
            x, y, k = santa_path(v); a = (1 - lag / 2.8) * (.55 + .45 * math.sin(9 * t + ph)) * min(1, (1 - v) / .2)
            stamp(img, x + (95 + dx) * k, y - (14 - dy) * k + lag * 5, disc(rr * k, .9), (255, 214, 110), max(0, a))
    if not 0 < u < 1: return
    x, y, sc = santa_path(u); y += 3 * sc * math.sin(t * 5); x2, y2, _ = santa_path(u + .01); ang = math.degrees(math.atan2(y - 3 * sc * math.sin(t * 5) - y2, x - x2)); alpha = min(1, (1 - u) / .2)
    red, gold, brown, cream = (240, 52, 52), (255, 204, 84), (190, 124, 74), (255, 236, 210)
    def draw(d, P, k):                                                  # 오른쪽을 보는 좌표로 그리고 좌우를 뒤집음
        q = lambda *p: P(*[v * sc * (1 if n % 2 else -1) for n, v in enumerate(p)])
        line = lambda c, w, *p: d.line(q(*p), fill=c, width=max(1, round(w * sc * k)), joint='curve'); poly = lambda c, *p: d.polygon(q(*p), fill=c)
        def E(px, py, rx, c, ry=None):
            a, b, e, f = q(px + rx, py - (ry or rx), px - rx, py + (ry or rx)); d.ellipse((a, b, e, f), fill=c)
        def deer(x0, phase, rudolph):
            for n, hip in enumerate((-11, -7, 8, 12)):
                g = math.radians(38) * math.sin(t * 11 + phase + (0, 2.6, 3.4, 5.9)[n]); kx, ky = x0 + hip + 11 * math.sin(g), -24 + 11 * math.cos(g); b = g - (.7 if n < 2 else .5)
                line(lerp(brown, (0, 0, 0), .25 * (n % 2)), 4, x0 + hip, -26, kx, ky, kx + 10 * math.sin(b), ky + 10 * math.cos(b))
            E(x0, -29, 17, brown, 8.5); E(x0 - 17, -33, 3.5, cream); poly(brown, x0 + 5, -34, x0 + 16, -27, x0 + 27, -46, x0 + 18, -50)
            for ax in (0, 5): line(cream, 2.2, x0 + 19 + ax, -52, x0 + 14 + ax, -61, x0 + 17 + ax, -70); line(cream, 2.2, x0 + 14 + ax, -61, x0 + 7 + ax, -65)
            E(x0 + 26, -50, 8.5, brown, 5.8); E(x0 + 16, -53, 4, lerp(brown, (0, 0, 0), .2), 2.2); E(x0 + 26, -52, 1.4, (30, 20, 24)); line(red, 4, x0 + 9, -40, x0 + 20, -34); E(x0 + 17, -33, 2.4, gold)
            E(x0 + 34.5, -49, 4 if rudolph else 2, (255, 40, 40) if rudolph else (40, 26, 26))
        line(gold, 1.6, -46, -44, 20, -38, 76, -38)
        deer(8, 1.3, False); deer(64, 0, True)
        E(-86, -40, 14, (70, 170, 104)); E(-80, -53, 5, (70, 170, 104))
        E(-63, -37, 13, red); line((250, 250, 255), 4, -60, -48, -59, -27); E(-61, -54, 8, (255, 206, 168)); E(-58, -49, 7, (250, 250, 255)); E(-57, -56, 1.3, (30, 20, 24))
        poly(red, -70, -58, -53, -59, -75, -73); line((250, 250, 255), 4.5, -70, -58, -53, -59); E(-75, -72, 3.6, (250, 250, 255))
        poly(red, -104, -44, -97, -12, -48, -11, -35, -22, -30, -42, -40, -38, -50, -27, -80, -27, -90, -44); line(gold, 2.5, -104, -44, -90, -44, -80, -27, -50, -27, -40, -38, -30, -42)
        for sx in (-88, -56): line(gold, 2.5, sx, -12, sx, -2)
        line(gold, 3.2, -108, -4, -100, -1, -44, -1, -32, -6, -28, -15)
        wv = 7 * math.sin(t * 8); line(red, 6, -62, -42, -50, -46 - wv * .4, -44, -56 - wv); E(-44, -58 - wv, 3.8, (250, 250, 255))
    sprite(img, x, y, 145, 110, draw, ang, alpha, 50)
    c, z = math.cos(math.radians(ang)), math.sin(math.radians(ang)); nx, ny = -98.5 * sc, -49 * sc
    stamp(img, x + nx * c - ny * z, y + nx * z + ny * c, disc(0, 9 * sc), (255, 40, 30), .9 * alpha * (.75 + .25 * math.sin(t * 6)), True)      # 루돌프 코


# 눈싸움: 10초마다 반복. (던지는 아이, 던지는 시각, 결과)
KID_Y, KIDS = 966, ((482, 1, (255, 78, 66), (84, 214, 134)), (610, -1, (255, 200, 50), (240, 84, 150)))      # x, 보는 방향, 외투, 모자
THROWS = ((0, 1.3, 'hit'), (1, 3.7, 'hit'), (0, 6.0, 'duck'), (1, 8.0, 'jump'))
FLY = .62
BURST = [(rng.uniform(-70, 70), rng.uniform(-95, -15), rng.uniform(1.2, 3)) for _ in range(22)]


def kid(img, who, t):
    x, face, coat, hat = KIDS[who]; arm = 15; crouch = lean = hop = 0; hold = shut = False
    for thrower, at, how in THROWS:
        k = t - at; land = k - FLY
        if thrower == who:
            crouch = max(crouch, ramp(k, (-1.25, 0), (-1, 1), (-.75, 1), (-.5, 0))); hold |= -.8 < k < 0
            if -.75 < k < .8: arm = ramp(k, (-.75, 15), (-.3, -140), (-.1, -150), (.14, -285), (.8, -345)); lean += face * ramp(k, (-.6, 0), (-.2, -9), (.12, 12), (.6, 0))
        elif how == 'hit' and 0 < land < 1.1: lean -= face * ramp(land, (0, 0), (.1, 20), (.45, 14), (1.1, 0)); shut |= land < .8
        elif how == 'duck': crouch = max(crouch, ramp(land, (-.5, 0), (-.3, 1.25), (.15, 1.25), (.45, 0)))
        elif how == 'jump' and -.22 < land < .3: hop = 34 * math.sin(math.pi * (land + .22) / .52)
    joy = ramp(t, (8.95, 0), (9.15, 1), (9.7, 1), (9.9, 0)); hop += joy * 11 * abs(math.sin((t - 8.95) * 2 * math.pi / .5 / 2)); arm -= joy * 150
    c = crouch * 15; ink = (34, 26, 44); skin = (255, 206, 168)
    d2 = KID_Y + 1; yy, xx = np.mgrid[d2 - 7:d2 + 8, x - 26:x + 27]; sh = np.exp(-(((xx - x) / 17) ** 2 + ((yy - d2) / 4) ** 2) ** 2)[..., None] * (.5 - hop * .008)
    img[d2 - 7:d2 + 8, x - 26:x + 27] *= 1 - sh.astype(np.float32)
    def draw(d, P, k):
        E = lambda px, py, r, col: d.ellipse(P(px - r, py - r, px + r, py + r), fill=col)
        def limb(a, sx, ball):
            a = math.radians(a); ex, ey = sx + face * 21 * math.sin(a), -42 + c + 21 * math.cos(a)
            d.line(P(sx, -42 + c, ex, ey), fill=lerp(coat, (0, 0, 0), .22), width=10 * k); E(ex, ey, 6, hat)
            if ball: E(ex + face * 2, ey - 6, 6, (255, 255, 255))
        limb(15 + joy * 120, face * 9, False)
        for fx in (-8, 8): d.line(P(fx * .8, -20 + c, fx * (1 + crouch * .5), -4), fill=(52, 58, 116), width=10 * k); d.rounded_rectangle(P(fx * (1 + crouch * .5) - 7, -7, fx * (1 + crouch * .5) + 7, 1), 3 * k, fill=(110, 62, 44))
        d.rounded_rectangle(P(-16, -50 + c, 16, -15 + c * .8), 9 * k, fill=coat); d.line(P(0, -44 + c, 0, -17 + c * .8), fill=lerp(coat, (0, 0, 0), .3), width=2 * k)
        hy = -66 + c; E(0, hy, 17, skin)
        for ex in (1, 11):
            if shut: d.line(P(face * ex - 3, hy + 1, face * ex + 3, hy + 1), fill=ink, width=2 * k)
            else: E(face * ex, hy + 1, 2.2, ink)
        E(face * 14 - face * 2, hy + 7, 3, (255, 150, 140)); E(-face * 3, hy + 7, 3, (255, 150, 140)); d.arc(P(face * 6 - 5, hy + 1, face * 6 + 5, hy + 11), 20, 160, fill=ink, width=2 * k)
        d.pieslice(P(-18, hy - 20, 18, hy + 14), 180, 360, fill=hat); d.rounded_rectangle(P(-19, hy - 8, 19, hy - 1), 3 * k, fill=(250, 250, 255)); E(0, hy - 21, 6, (250, 250, 255))
        d.rounded_rectangle(P(-14, -53 + c, 14, -45 + c), 4 * k, fill=hat); d.rounded_rectangle(P(-face * 9 - 4, -50 + c, -face * 9 + 4, -32 + c), 3 * k, fill=hat)
        limb(arm, -face * 9, hold)
    sprite(img, x, KID_Y - hop, 60, 115, draw, lean)


def snowfight(img, t):
    t %= 10
    for who in (0, 1): kid(img, who, t)
    for who, at, how in THROWS:
        x, face, *_ = KIDS[who]; ox = KIDS[1 - who][0]; k = t - at; x0, y0 = x + face * 12, KID_Y - 68
        x1, y1, arc = {'hit': (ox - face * 14, KID_Y - 46, 22), 'duck': (ox + face * 62, KID_Y - 2, 70), 'jump': (ox + face * 2, KID_Y - 2, 26)}[how]
        if 0 <= k < FLY:
            for lag, a in ((.07, .25), (.035, .5), (0, 1)):                     # 짧은 잔상
                u = max(0, k - lag) / FLY; stamp(img, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - 4 * arc * u * (1 - u), disc(4.5, 1.2), (255, 255, 255), a)
        elif FLY <= k < FLY + .7:
            q = k - FLY
            for vx, vy, rr in BURST: stamp(img, x1 + vx * q, min(KID_Y + 4, y1 + vy * q + 190 * q * q), disc(rr, 1), (255, 255, 255), 1 - q / .7)


def frame(t):
    img = BASE.copy(); w = 2 * math.pi / T
    santa(img, t)
    for i, (x, y, ww, wh) in enumerate(WINDOWS):
        h = i // 2; b = blink(w * (9 + h) * t + h * 2.4)        # 창문은 집마다 두 개씩, 같은 집은 함께 깜빡임
        img[round(y):round(y + wh), round(x):round(x + ww)] *= .16 + .84 * b
        stamp(img, x + ww / 2, y + wh / 2, disc(0, ww), (255, 150, 46), .5 * b, True)
    b = blink(w * 20 * t - math.pi / 2)                         # 별: 2초에 한 번 깜빡임(40초에 정수 바퀴)
    stamp(img, STAR_X, STAR_Y, disc(0, 48), (255, 120, 0), .04 + .56 * b, True); stamp(img, STAR_X, STAR_Y, STAR_RAY, (255, 190, 0), b * b, True)
    p = img[STAR_Y - STAR_N:STAR_Y + STAR_N, STAR_X - STAR_N:STAR_X + STAR_N]
    p += STAR_M * (np.asarray(lerp((62, 40, 12), (255, 222, 0), b), np.float32) - p)   # 빛 위에 그려야 금색이 유지됩니다
    for x, y, r, i in BULBS:
        if r > 6:
            c = COLORS[i % 5]; b = blink(w * 16 * t + i % 2 * math.pi)
            stamp(img, x, y, HALO, c, .95 * b, True); stamp(img, x, y, disc(r * .65, 1.4), lerp(lerp(c, (0, 0, 0), .78), c, b), 1)
            continue
        c = COLORS[(1, 0, 1, 4)[i % 4]]; b = .5 + .5 * math.sin(w * (8 + i % 3 * 3) * t + i * 2.1); b = .3 + .7 * b
        stamp(img, x, y, BHALO, c, .3 * b, True)
        stamp(img, x, y, disc(r * .5, 1.4), lerp(c, (255, 255, 255), .35 * b), .55 + .45 * b)
    snowman(img, t); snowfight(img, t)
    for x, y0, n, sw, sn, ph, k, a in FLAKES:
        y = (y0 + n * t / T) % 1 * (H + 60) - 30
        stamp(img, (x + sw * math.sin(w * sn * t + ph)) % W, y, k, (255, 255, 255), a)
    pile(img, t)
    return np.clip(img, 0, 255).astype('uint8')


X264 = ['-c:v', 'libx264', '-pix_fmt', 'yuv420p']


def segment(a):
    s, e, path = a
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', *X264, '-preset', 'ultrafast', '-crf', '8', '-threads', '1', path], stdin=subprocess.PIPE)
    for i in range(s, e): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0
    return path


def main():
    if sys.argv[1] == 'frame': return Image.fromarray(frame(float(sys.argv[2]))).save(sys.argv[3])
    # 처음과 끝이 이어지는지 확인: T초 뒤 프레임은 0초 프레임과 같아야 합니다.
    d = np.abs(frame(0).astype(int) - frame(T - 1e-6).astype(int)); assert d.max() <= 2, f'loop seam {d.max()}'
    assert (np.diff([height(v) for v in np.arange(0, SLIDE, .25)], axis=0) > -1e-6).all(), '쌓이는 동안 눈 표면이 내려갑니다'
    os.makedirs(ASSETS, exist_ok=True); n = T * FPS; k = 6
    with tempfile.TemporaryDirectory() as tmp:
        with ProcessPoolExecutor(k) as ex: segs = list(ex.map(segment, [(n * i // k, n * (i + 1) // k, f'{tmp}/{i}.mp4') for i in range(k)]))
        open(f'{tmp}/l', 'w').write(''.join(f"file '{s}'\n" for s in segs))
        for ps in ('1', '2'):
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l', *X264, '-preset', 'veryslow', '-tune', 'animation', '-b:v', '650k', '-pass', ps, '-passlogfile', f'{tmp}/p', '-an', '-movflags', '+faststart', '-f', 'mp4', os.devnull if ps == '1' else f'{ASSETS}/{OUT}.mp4'], check=True)
    if MAC:                                  # 맥북용 테마는 배경 파일만 다르므로 dark.json에서 만듭니다
        th = os.path.join(ASSETS, '..', 'themes'); d = open(f'{th}/dark.json', encoding='utf8').read()
        open(f'{th}/dark-mac.json', 'w', encoding='utf8').write(d.replace('assets/snow.', 'assets/snow-mac.'))
    Image.fromarray(frame(36)).save(f'{ASSETS}/{OUT}.webp', quality=82)


if __name__ == '__main__': main()
