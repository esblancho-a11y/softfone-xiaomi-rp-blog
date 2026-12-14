"""Reel tutorial animado da Softfone: agendar o Feliz Natal no WhatsApp.

Estilo: fundo escuro, celular ilustrado com o passo a passo, legenda grande
palavra por palavra com destaque laranja, etiqueta PASSO x/5.
Uso: python3 render.py [prancha]   (prancha = só gera quadros de conferência)
"""
import math, random, subprocess, sys, datetime
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
DUR = 36.4
FONTS = "/mnt/skills/examples/canvas-design/canvas-fonts/"
LARANJA = (234, 115, 47)
DOURADO = (201, 162, 74)
PINHO = (31, 77, 58)
VERDE_ENVIAR = (29, 171, 97)

def F(name, size):
    return ImageFont.truetype(FONTS + name, size)

BIG = F("BigShoulders-Bold.ttf", 118)
OUT_B = lambda s: F("Outfit-Bold.ttf", s)
OUT_R = lambda s: F("Outfit-Regular.ttf", s)

# ---------------------------------------------------------------- tempo
LINES = [
    (0.000, 4.989, "Sabia que dá pra deixar o Feliz Natal pronto hoje e ele chegar sozinho à meia-noite?"),
    (4.989, 3.239, "O WhatsApp agora agenda mensagem. Olha só."),
    (8.229, 3.318, "Primeiro, abre a conversa e escreve a mensagem."),
    (11.546, 3.709, "Agora, em vez de tocar, segura o botão de enviar."),
    (15.256, 3.553, "Escolhe o dia vinte e cinco e o horário: meia-noite."),
    (18.808, 3.396, "Toca em enviar. Pronto, tá programada."),
    (22.204, 3.709, "Pra conferir, toca em mostrar. Ficam todas aqui."),
    (25.913, 5.146, "Vale pra grupo, até catorze dias antes, e sai mesmo com o celular desligado."),
    (31.060, 4.598, "Não apareceu? Atualiza o app. Salva e manda pro grupo da família."),
]
DESTAQUE = {"NATAL", "MEIA-NOITE", "WHATSAPP", "AGENDA", "ESCREVE", "SEGURA", "ENVIAR",
            "VINTE", "CINCO", "PRONTO", "PROGRAMADA", "MOSTRAR", "GRUPO", "CATORZE",
            "DESLIGADO", "ATUALIZA", "SALVA", "FAMÍLIA", "SOZINHO"}

def word_times():
    out = []
    for li, (st, du, txt) in enumerate(LINES):
        words = txt.split()
        weights = [len(w) + 2 for w in words]
        tot = sum(weights)
        acc = 0
        span = du * 0.94
        for w, wt in zip(words, weights):
            out.append((li, st + 0.04 + span * acc / tot, w))
            acc += wt
    return out

WT = word_times()

def chunks():
    """Agrupa as palavras de cada fala em blocos curtos (estilo legenda cinética)."""
    res = []
    for li, (st, du, txt) in enumerate(LINES):
        ws = [x for x in WT if x[0] == li]
        cur = []
        for i, x in enumerate(ws):
            cur.append(x)
            n = sum(len(c[2]) + 1 for c in cur)
            end_punct = x[2][-1] in ".?:"
            nxt = ws[i + 1] if i + 1 < len(ws) else None
            if nxt is None or end_punct or n >= 17 or len(cur) >= 4:
                t0 = cur[0][1]
                t1 = nxt[1] if nxt else st + du + 0.15
                res.append((t0, t1, [(c[1], c[2]) for c in cur]))
                cur = []
    return res

CHUNKS = chunks()

def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)

def ramp(t, a, b):
    return ease((t - a) / (b - a)) if b > a else float(t >= a)

def back_out(x):
    x = max(0.0, min(1.0, x))
    c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------------------------------------------------------------- tela do celular
PW, PH = 560, 1140
BZ = 18
SW, SH = PW - 2 * BZ, PH - 2 * BZ
KB_H = 340
MSG = "Feliz Natal, família! Amo vocês."

def rr(d, box, r, **kw):
    d.rounded_rectangle([int(v) for v in box], radius=int(r), **kw)

def text_w(font, s):
    return font.getlength(s)

DIAS_PT = ["Seg.", "Ter.", "Qua.", "Qui.", "Sex.", "Sáb.", "Dom."]
HOJE = datetime.date(2026, 12, 14)
DATAS = ["Hoje"] + [f"{DIAS_PT[(HOJE + datetime.timedelta(i)).weekday()]} {(HOJE + datetime.timedelta(i)).day} de dez."
                    for i in range(1, 16)]
IDX_25 = 11  # 25/12

def status_bar(d, dark=False, hora="20:15"):
    c = (255, 255, 255) if dark else (20, 20, 20)
    d.text((44, 16), hora, font=OUT_B(22), fill=c)
    rr(d, (SW - 78, 22, SW - 40, 38), 5, outline=c, width=2)
    rr(d, (SW - 75, 25, SW - 50, 35), 3, fill=c)
    # ilha
    rr(d, (SW / 2 - 62, 10, SW / 2 + 62, 44), 17, fill=(0, 0, 0))

def header(d, title, sub=None):
    d.rectangle((0, 0, SW, 132), fill=(247, 245, 242))
    status_bar(d)
    d.line((22, 90, 34, 78), fill=(40, 120, 220), width=4)
    d.line((22, 90, 34, 102), fill=(40, 120, 220), width=4)
    if sub is not None:
        d.ellipse((50, 66, 98, 114), fill=(201, 162, 74))
        d.text((74, 90), title[0], font=OUT_B(24), fill="white", anchor="mm")
        d.text((112, 68), title, font=OUT_B(25), fill=(20, 20, 20))
        d.text((112, 98), sub, font=OUT_R(17), fill=(120, 120, 120))
    else:
        d.text((SW / 2, 90), title, font=OUT_B(25), fill=(20, 20, 20), anchor="mm")
    d.line((0, 132, SW, 132), fill=(220, 218, 214), width=1)

def bubble(d, y, txt, out, hora, font=None, clock=False):
    font = font or OUT_R(22)
    tw = text_w(font, txt)
    bw = tw + 110
    x0 = SW - 20 - bw if out else 20
    col = (217, 253, 211) if out else (255, 255, 255)
    rr(d, (x0, y, x0 + bw, y + 54), 14, fill=col)
    d.text((x0 + 16, y + 13), txt, font=font, fill=(25, 25, 25))
    d.text((x0 + bw - 14, y + 44), hora, font=OUT_R(14), fill=(130, 130, 130), anchor="rs")
    if clock:
        cx, cy = x0 + bw - 62, y + 38
        d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), outline=(130, 130, 130), width=2)
        d.line((cx, cy, cx, cy - 4), fill=(130, 130, 130), width=2)
        d.line((cx, cy, cx + 3, cy), fill=(130, 130, 130), width=2)
    return y + 66

def keyboard(d, y0):
    d.rectangle((0, y0, SW, SH), fill=(210, 213, 219))
    rows = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
    kw, kh, gap = 44, 58, 7
    f = OUT_R(24)
    sug = ["Feliz", "Natal", "família"]
    for i, s in enumerate(sug):
        d.text((SW * (i + 0.5) / 3, y0 + 24), s, font=OUT_R(19), fill=(60, 60, 60), anchor="mm")
    for r, row in enumerate(rows):
        tot = len(row) * kw + (len(row) - 1) * gap
        x = (SW - tot) / 2
        y = y0 + 52 + r * (kh + 12)
        for ch in row:
            rr(d, (x, y, x + kw, y + kh), 8, fill=(255, 255, 255))
            d.text((x + kw / 2, y + kh / 2), ch, font=f, fill=(20, 20, 20), anchor="mm")
            x += kw + gap
    y = y0 + 52 + 3 * (kh + 12)
    rr(d, (30, y, 110, y + kh), 8, fill=(172, 177, 187))
    d.text((70, y + kh / 2), "123", font=OUT_R(20), fill=(20, 20, 20), anchor="mm")
    rr(d, (124, y, SW - 124, y + kh), 8, fill=(255, 255, 255))
    rr(d, (SW - 110, y, SW - 30, y + kh), 8, fill=(172, 177, 187))

def input_bar(d, y, txt, cursor=True, send_scale=1.0, mic=False):
    d.rectangle((0, y, SW, y + 74), fill=(247, 245, 242))
    d.text((24, y + 37), "+", font=OUT_R(36), fill=(40, 120, 220), anchor="mm")
    rr(d, (50, y + 12, SW - 80, y + 62), 25, fill=(255, 255, 255), outline=(222, 220, 216))
    f = OUT_R(21)
    shown = txt
    while text_w(f, shown) > SW - 170 and len(shown) > 4:
        shown = shown[1:]
    d.text((68, y + 37), shown, font=f, fill=(25, 25, 25), anchor="lm")
    if cursor:
        cx = 70 + text_w(f, shown)
        d.line((cx, y + 22, cx, y + 52), fill=(40, 120, 220), width=2)
    cx, cy = SW - 42, y + 37
    r = 23 * send_scale
    if txt and not mic:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=VERDE_ENVIAR)
        d.line((cx, cy + 10 * send_scale, cx, cy - 10 * send_scale), fill="white", width=4)
        d.line((cx - 8 * send_scale, cy - 2 * send_scale, cx, cy - 10 * send_scale), fill="white", width=4)
        d.line((cx + 8 * send_scale, cy - 2 * send_scale, cx, cy - 10 * send_scale), fill="white", width=4)
    else:
        rr(d, (cx - 7, cy - 14, cx + 7, cy + 6), 7, fill=(60, 60, 60))
        d.arc((cx - 12, cy - 6, cx + 12, cy + 14), 0, 180, fill=(60, 60, 60), width=2)
    return (cx, cy)

def tap(img, x, y, p, hold=False):
    """Indicador de toque: círculo + anéis. p em 0..1."""
    if p <= 0 or p >= 1:
        return
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    a = math.sin(math.pi * min(1, p * 1.2)) if not hold else min(1, p * 5) * min(1, (1 - p) * 6)
    r0 = 26
    d.ellipse((x - r0, y - r0, x + r0, y + r0), fill=(255, 255, 255, int(150 * a)),
              outline=(*LARANJA, int(255 * a)), width=4)
    nrings = 3 if hold else 1
    for k in range(nrings):
        q = (p * (2.2 if hold else 1) + k / nrings) % 1
        rr_ = r0 + 70 * q
        d.ellipse((x - rr_, y - rr_, x + rr_, y + rr_), outline=(*LARANJA, int(220 * a * (1 - q))), width=4)
    img.alpha_composite(ov)

def chat_bg(d, y0, y1):
    d.rectangle((0, y0, SW, y1), fill=(239, 231, 221))

def chat_screen(t, typed, kb, send_scale=1.0, banner=0.0, sent=False):
    img = Image.new("RGBA", (SW, SH), (239, 231, 221, 255))
    d = ImageDraw.Draw(img)
    chat_bg(d, 132, SH)
    y = 160
    d.text((SW / 2, y + 6), "Hoje", font=OUT_R(16), fill=(110, 110, 110), anchor="mm")
    y += 30
    y = bubble(d, y, "Quem leva a farofa?", False, "19:02")
    y = bubble(d, y, "Eu levo!", True, "19:05")
    y = bubble(d, y, "Ceia às 21h, hein", False, "19:06")
    header(d, "Família", "Tia Lu, Vó Cida, você")
    kb_y = SH - KB_H if kb else SH
    bar_y = kb_y - 74 - (0 if kb else 30)
    if banner > 0:
        bw, bh = 400, 44
        by = bar_y - 70 + (1 - banner) * 20
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        rr(od, (SW / 2 - bw / 2, by, SW / 2 + bw / 2, by + bh), 22, fill=(255, 255, 255, int(240 * banner)))
        od.text((SW / 2 - bw / 2 + 22, by + bh / 2), "Você programou uma mensagem.", font=OUT_R(17),
                fill=(70, 70, 70, int(255 * banner)), anchor="lm")
        od.text((SW / 2 + bw / 2 - 22, by + bh / 2), "Mostrar", font=OUT_B(17),
                fill=(20, 20, 20, int(255 * banner)), anchor="rm")
        img.alpha_composite(ov)
        d = ImageDraw.Draw(img)
    send = input_bar(d, bar_y, typed, cursor=kb, send_scale=send_scale)
    if kb:
        keyboard(d, kb_y)
    else:
        d.rectangle((0, bar_y + 74, SW, SH), fill=(247, 245, 242))
        rr(d, (SW / 2 - 70, SH - 16, SW / 2 + 70, SH - 10), 3, fill=(20, 20, 20))
    return img, send, (SW / 2 + 400 / 2 - 50, bar_y - 70 + 22)

def picker_col(d, items, pos, x0, x1, cy, align="c"):
    rowh = 48
    base = int(math.floor(pos))
    for k in range(-4, 5):
        i = base + k
        if i < 0 or i >= len(items):
            continue
        y = cy + (i - pos) * rowh
        dist = abs(i - pos)
        if dist > 3.3:
            continue
        a = max(0, 1 - dist / 3.4)
        fsz = 24 if dist < 0.5 else 21
        col = tuple(int(20 + (200 - 20) * (1 - a)) for _ in range(3))
        f = OUT_B(fsz) if dist < 0.5 else OUT_R(fsz)
        if align == "c":
            d.text(((x0 + x1) / 2, y), items[i], font=f, fill=col, anchor="mm")
        else:
            d.text((x1, y), items[i], font=f, fill=col, anchor="rm")

def sheet(img, t, prog, di, hi, mi, tap_p):
    """Folha 'Programar mensagem'. prog: 0 fechado..1 aberto."""
    if prog <= 0:
        return None
    top = SH * 0.36 + (1 - prog) * SH * 0.7
    if top > SH - 20:
        return None
    ov = Image.new("RGBA", img.size, (0, 0, 0, int(90 * prog)))
    img.alpha_composite(ov)
    d = ImageDraw.Draw(img)
    rr(d, (0, top, SW, SH + 40), 34, fill=(255, 255, 255))
    rr(d, (SW / 2 - 30, top + 12, SW / 2 + 30, top + 18), 3, fill=(210, 210, 210))
    d.text((SW / 2, top + 58), "Programar mensagem", font=OUT_B(28), fill=(20, 20, 20), anchor="mm")
    d.text((SW / 2, top + 98), "Escolha o dia e o horário em que", font=OUT_R(18), fill=(120, 120, 120), anchor="mm")
    d.text((SW / 2, top + 122), "sua mensagem será enviada.", font=OUT_R(18), fill=(120, 120, 120), anchor="mm")
    cy = top + 300
    rr(d, (22, cy - 26, SW - 22, cy + 26), 12, fill=(238, 238, 240))
    picker_col(d, DATAS, di, 30, 330, cy, align="r")
    picker_col(d, [f"{h % 24:02d}" for h in range(0, 48)], hi, 350, 420, cy)
    picker_col(d, [f"{m % 60:02d}" for m in range(0, 120)], mi, 430, 500, cy)
    d.text((425, cy), ":", font=OUT_B(24), fill=(20, 20, 20), anchor="mm")
    # rótulo do botão segue a seleção
    dsel = DATAS[int(round(di))]
    hsel = int(round(hi)) % 24
    msel = int(round(mi)) % 60
    lab = f"Enviar {dsel[:1].lower() + dsel[1:] if dsel != 'Hoje' else 'hoje'}, {hsel:02d}:{msel:02d}"
    by = SH - 150
    rr(d, (36, by, SW - 36, by + 72), 36, fill=(20, 20, 20))
    d.text((SW / 2, by + 36), lab, font=OUT_B(22), fill="white", anchor="mm")
    tap(img, SW / 2, by + 36, tap_p)
    return by + 36

def scheduled_screen(t):
    img = Image.new("RGBA", (SW, SH), (239, 231, 221, 255))
    d = ImageDraw.Draw(img)
    header(d, "Mensagens programadas")
    chip = "Programada para sex., 25 de dez., 00:00"
    f = OUT_R(17)
    cw = text_w(f, chip) + 40
    rr(d, (SW / 2 - cw / 2, 180, SW / 2 + cw / 2, 222), 21, fill=(255, 255, 255))
    d.text((SW / 2, 201), chip, font=f, fill=(90, 90, 90), anchor="mm")
    bubble(d, 246, MSG, True, "00:00", clock=True)
    d.rectangle((0, SH - 60, SW, SH), fill=(247, 245, 242))
    rr(d, (SW / 2 - 70, SH - 16, SW / 2 + 70, SH - 10), 3, fill=(20, 20, 20))
    return img

def lock_screen(t, notif):
    img = Image.new("RGBA", (SW, SH))
    g = np.linspace(0, 1, SH)[:, None]
    top = np.array(PINHO)
    bot = np.array((10, 12, 11))
    arr = (top * (1 - g[..., None]) + bot * g[..., None]).astype(np.uint8)
    arr = np.repeat(arr, SW, axis=1)
    img = Image.fromarray(arr, "RGB").convert("RGBA")
    d = ImageDraw.Draw(img)
    status_bar(d, dark=True, hora="")
    d.text((SW / 2, 150), "sexta-feira, 25 de dezembro", font=OUT_R(24), fill=(235, 235, 235), anchor="mm")
    d.text((SW / 2, 250), "00:00", font=OUT_B(120), fill=(255, 255, 255), anchor="mm")
    if notif > 0:
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        y = 420 + (1 - notif) * -40
        a = int(255 * notif)
        rr(od, (24, y, SW - 24, y + 120), 28, fill=(245, 245, 245, int(225 * notif)))
        rr(od, (44, y + 24, 92, y + 72), 12, fill=(*VERDE_ENVIAR, a))
        od.text((108, y + 30), "Família", font=OUT_B(22), fill=(20, 20, 20, a))
        od.text((SW - 46, y + 32), "agora", font=OUT_R(17), fill=(110, 110, 110, a), anchor="ra")
        od.text((108, y + 66), MSG, font=OUT_R(21), fill=(40, 40, 40, a))
        img.alpha_composite(ov)
    rr(d, (SW / 2 - 70, SH - 16, SW / 2 + 70, SH - 10), 3, fill=(240, 240, 240))
    return img

# ---------------------------------------------------------------- moldura do celular
def phone_frame():
    m = Image.new("L", (PW, PH), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, PW - 1, PH - 1), radius=76, fill=255)
    body = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    bd = ImageDraw.Draw(body)
    bd.rounded_rectangle((0, 0, PW - 1, PH - 1), radius=76, fill=(24, 24, 26, 255), outline=(70, 70, 74, 255), width=3)
    smask = Image.new("L", (SW, SH), 0)
    ImageDraw.Draw(smask).rounded_rectangle((0, 0, SW - 1, SH - 1), radius=58, fill=255)
    return body, smask, m

BODY, SMASK, PMASK = phone_frame()
GLOW_PAD = 90
_g = Image.new("L", (PW + 2 * GLOW_PAD, PH + 2 * GLOW_PAD), 0)
_g.paste(PMASK, (GLOW_PAD, GLOW_PAD))
_g = _g.filter(ImageFilter.GaussianBlur(38))
GLOW = Image.new("RGBA", _g.size, (*LARANJA, 0))
GLOW.putalpha(_g.point(lambda v: int(v * 0.55)))

def phone_with(screen):
    p = BODY.copy()
    p.paste(screen, (BZ, BZ), SMASK)
    return p

def place(frame, img, cx, cy, s, ang, pad=0):
    w, h = img.size
    im = img.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)
    if abs(ang) > 0.01:
        im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    frame.alpha_composite(im, (int(cx - im.size[0] / 2), int(cy - im.size[1] / 2)))

def local_to_frame(px, py, cx, cy, s, ang):
    """Ponto da tela do celular (coord. da tela) -> coord. do quadro."""
    x = (px + BZ - PW / 2) * s
    y = (py + BZ - PH / 2) * s
    a = math.radians(-ang)
    return cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)

# ---------------------------------------------------------------- fundo
random.seed(7)
SNOW = [(random.uniform(0, W), random.uniform(0, H), random.uniform(1.2, 3.2), random.uniform(18, 45),
         random.choice([(255, 255, 255), DOURADO])) for _ in range(46)]

def background(t):
    yy, xx = np.mgrid[0:H:4, 0:W:4]
    cx, cy = W / 2, 1080
    r = np.sqrt((xx - cx) ** 2 + ((yy - cy) * 0.8) ** 2)
    glow = np.clip(1 - r / 900, 0, 1) ** 2
    base = np.zeros((H // 4, W // 4, 3), np.float32) + 10
    base += glow[..., None] * np.array([60, 28, 10]) * 0.9
    g2 = np.clip(1 - np.sqrt((xx - 150) ** 2 + (yy - 300) ** 2) / 700, 0, 1) ** 2
    base += g2[..., None] * np.array(PINHO) * 0.6
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB").resize((W, H), Image.BILINEAR).convert("RGBA")
    d = ImageDraw.Draw(img)
    for x, y, rad, sp, col in SNOW:
        yy_ = (y + t * sp) % H
        xx_ = x + math.sin(t * 0.6 + y) * 12
        d.ellipse((xx_ - rad, yy_ - rad, xx_ + rad, yy_ + rad), fill=(*col, 70))
    return img

TOP_SHADE = Image.new("RGBA", (W, 760), (0, 0, 0, 0))
_a = np.linspace(215, 0, 760).astype(np.uint8)
TOP_SHADE.putalpha(Image.fromarray(np.repeat(_a[:, None], W, axis=1)))

# ---------------------------------------------------------------- legenda cinética
def caption(frame, t):
    cur = None
    for c in CHUNKS:
        if c[0] - 0.02 <= t < c[1]:
            cur = c
    if not cur:
        return
    d = ImageDraw.Draw(frame)
    words = [(wt, w.upper()) for wt, w in cur[2]]
    space = BIG.getlength(" ")
    lines, line, lw = [], [], 0
    for wt, w in words:
        ww = BIG.getlength(w)
        if line and lw + space + ww > 940:
            lines.append(line); line, lw = [], 0
        line.append((wt, w, ww)); lw += (space if lw else 0) + ww
    if line:
        lines.append(line)
    y = 236
    for ln in lines:
        x = 70
        for wt, w, ww in ln:
            p = (t - wt) / 0.18
            key = w.strip(".,?!:")
            hl = key in DESTAQUE
            if p <= 0:
                col = (255, 255, 255, 46)
                dy = 0
            else:
                pe = back_out(min(1, p))
                col = (*(LARANJA if hl else (255, 255, 255)), int(255 * min(1, p * 1.5)))
                dy = (1 - pe) * 26
            d.text((x, y + dy), w, font=BIG, fill=col)
            x += ww + space
        y += 128

def step_tag(frame, t, n, label, t0, t1):
    a = ramp(t, t0, t0 + 0.25) * (1 - ramp(t, t1 - 0.2, t1))
    if a <= 0:
        return
    ov = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f1, f2 = OUT_B(28), OUT_B(28)
    s1, s2 = (f"PASSO {n}/4" if isinstance(n, int) else n), label
    w1, w2 = f1.getlength(s1), f2.getlength(s2)
    x, y = 70, 520
    rr(d, (x, y, x + w1 + w2 + 74, y + 56), 28, fill=(12, 12, 12, int(225 * a)), outline=(*LARANJA, int(255 * a)), width=3)
    d.text((x + 24, y + 28), s1, font=f1, fill=(*LARANJA, int(255 * a)), anchor="lm")
    d.text((x + 50 + w1, y + 28), s2, font=f2, fill=(255, 255, 255, int(255 * a)), anchor="lm")
    frame.alpha_composite(ov)

def check_badge(frame, x, y, p):
    if p <= 0:
        return
    s = back_out(min(1, p / 0.35))
    a = min(1, p / 0.2)
    r = 62 * s
    ov = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.ellipse((x - r, y - r, x + r, y + r), fill=(*LARANJA, int(255 * a)), outline=(255, 255, 255, int(255 * a)), width=5)
    pts = [(x - 26 * s, y + 2 * s), (x - 7 * s, y + 21 * s), (x + 28 * s, y - 20 * s)]
    d.line(pts, fill=(255, 255, 255, int(255 * a)), width=int(11 * s) + 1, joint="curve")
    frame.alpha_composite(ov)

def clock_badge(frame, t):
    a = ramp(t, 0.5, 0.9) * (1 - ramp(t, 5.4, 5.9))
    if a <= 0:
        return
    flip = ramp(t, 4.15, 4.4)
    ov = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x0, y0, x1, y1 = 640, 1080, 1010, 1300
    sc = 1 + 0.06 * math.sin(math.pi * flip)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hw, hh = (x1 - x0) / 2 * sc, (y1 - y0) / 2 * sc
    rr(d, (cx - hw, cy - hh, cx + hw, cy + hh), 30, fill=(14, 14, 14, int(235 * a)),
       outline=(*(LARANJA if flip > 0.5 else DOURADO), int(255 * a)), width=4)
    date = "25/12" if flip > 0.5 else "24/12"
    hora = "00:00" if flip > 0.5 else "23:59"
    d.text((cx, cy - 58), date, font=OUT_B(40), fill=(*DOURADO, int(255 * a)), anchor="mm")
    d.text((cx, cy + 28), hora, font=F("BigShoulders-Bold.ttf", 130), fill=(255, 255, 255, int(255 * a)), anchor="mm")
    frame.alpha_composite(ov)

def info_chips(frame, t):
    items = [(26.5, "Vale pra grupo"), (27.7, "Até 14 dias antes"), (29.4, "Sai com o celular desligado")]
    for i, (t0, txt) in enumerate(items):
        p = ramp(t, t0, t0 + 0.35) * (1 - ramp(t, 31.0, 31.3))
        if p <= 0:
            continue
        ov = Image.new("RGBA", frame.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        f = OUT_B(40)
        y = 760 + i * 190
        x = 470 + (1 - p) * 80
        w = 560
        rr(d, (x, y, x + w, y + 150), 26, fill=(16, 16, 16, int(235 * p)), outline=(*LARANJA, int(200 * p)), width=3)
        rr(d, (x + 22, y + 30, x + 34, y + 120), 6, fill=(*LARANJA, int(255 * p)))
        words = txt.split()
        l1, l2 = txt, ""
        if f.getlength(txt) > w - 90:
            l1 = " ".join(words[:2]); l2 = " ".join(words[2:])
        if l2:
            d.text((x + 58, y + 50), l1, font=f, fill=(255, 255, 255, int(255 * p)), anchor="lm")
            d.text((x + 58, y + 100), l2, font=f, fill=(255, 255, 255, int(255 * p)), anchor="lm")
        else:
            d.text((x + 58, y + 75), l1, font=f, fill=(255, 255, 255, int(255 * p)), anchor="lm")
        frame.alpha_composite(ov)

LOGO = Image.open("logo_branco.png").convert("RGBA")

def logo_pill(frame, t, t0):
    a = ramp(t, t0, t0 + 0.4)
    if a <= 0:
        return
    lw = 300
    lg = LOGO.resize((lw, int(LOGO.size[1] * lw / LOGO.size[0])), Image.LANCZOS)
    ov = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    pw, ph = lw + 80, lg.size[1] + 40
    x, y = (W - pw) / 2, 1588 + (1 - a) * 20
    rr(d, (x, y, x + pw, y + ph), ph / 2, fill=(14, 14, 14, int(230 * a)), outline=(70, 70, 70, int(255 * a)), width=2)
    lg2 = lg.copy()
    lg2.putalpha(lg.getchannel("A").point(lambda v: int(v * a)))
    ov.alpha_composite(lg2, (int(x + 40), int(y + 20)))
    frame.alpha_composite(ov)

# ---------------------------------------------------------------- cena
def lerp(a, b, k):
    return a + (b - a) * k

def typed_text(t):
    k = ramp(t, 9.6, 11.3)
    return MSG[: int(round(len(MSG) * k))]

def render(t):
    frame = background(t)

    # ----- estado da tela
    kb = 8.6 <= t < 22.2
    send_scale = 1.0
    if 12.4 <= t < 14.6:
        send_scale = 1.12 + 0.05 * math.sin(t * 14)
    typed = ""
    if t >= 8.6:
        typed = typed_text(t) if t < 19.6 else ""
    banner = ramp(t, 19.8, 20.1) if t < 23.8 else 0
    screen, send_pt, show_pt = chat_screen(t, typed, kb, send_scale=send_scale, banner=banner)
    # segurar o botão de enviar
    if 12.2 <= t < 14.9:
        tap(screen, send_pt[0], send_pt[1], (t - 12.2) / 2.7, hold=True)
    # folha de programar
    sh_prog = ramp(t, 14.6, 15.1) * (1 - ramp(t, 19.4, 19.8))
    di = lerp(0, IDX_25, ease((t - 15.9) / 1.4))
    hi = lerp(20, 24, ease((t - 17.3) / 0.7))
    mi = lerp(15, 60, ease((t - 17.6) / 0.7))
    sheet(screen, t, sh_prog, di, hi, mi, (t - 19.0) / 0.5)
    # tocar em Mostrar
    if 23.2 <= t < 23.9:
        tap(screen, show_pt[0], show_pt[1], (t - 23.2) / 0.7)
    # troca para Mensagens programadas
    sch = ramp(t, 23.8, 24.2)
    if sch > 0 and t < 31.3:
        s2 = scheduled_screen(t)
        off = int((1 - sch) * SW)
        screen.alpha_composite(s2.crop((0, 0, SW - off, SH)), (off, 0))
    lock = ramp(t, 31.0, 31.35)
    if lock > 0:
        ls = lock_screen(t, ramp(t, 31.5, 31.8))
        ls.putalpha(int(255 * lock))
        screen.alpha_composite(ls)

    phone = phone_with(screen)

    # ----- câmera do celular (centro, escala, ângulo)
    cx, cy, s, ang = W / 2, 1110, 1.0, 0.0
    if t < 5.2:
        k = back_out(min(1, t / 1.1))
        cy = lerp(2500, 1120, k)
        ang = 8 * (1 - ramp(t, 4.8, 5.6))
        cx = 420
    if 4.8 <= t < 6.0:
        k = ramp(t, 4.8, 5.8)
        cx = lerp(420, W / 2, k)
        ang = 8 * (1 - k)
    # zoom no botão de enviar
    z = ramp(t, 11.7, 12.3) * (1 - ramp(t, 14.5, 15.0))
    if z > 0:
        s1 = lerp(1.0, 2.0, z)
        tx, ty = local_to_frame(send_pt[0], send_pt[1], W / 2, 1110, 1.0, 0)
        gx, gy = lerp(tx, 760, z), lerp(ty, 1250, z)
        bx = (send_pt[0] + BZ - PW / 2) * s1
        by = (send_pt[1] + BZ - PH / 2) * s1
        cx, cy, s = gx - bx, gy - by, s1
    # informações: celular vai pra esquerda
    inf = ramp(t, 26.0, 26.6) * (1 - ramp(t, 30.9, 31.4))
    if inf > 0:
        cx = lerp(W / 2, 250, inf)
        s = lerp(1.0, 0.68, inf)
        cy = lerp(1110, 1150, inf)
    # final: celular vibrando e um pouco menor pra caber o logo
    fin = ramp(t, 31.0, 31.5)
    if fin > 0:
        s = lerp(s, 0.84, fin)
        cy = lerp(cy, 1020, fin)
        if 31.5 <= t < 32.6:
            cx += 7 * math.sin(t * 95) * (1 - ramp(t, 32.3, 32.6))

    place(frame, GLOW, cx, cy, s, ang)
    place(frame, phone, cx, cy, s, ang)

    # vibração: arcos laranja
    if 31.5 <= t < 32.8:
        d = ImageDraw.Draw(frame)
        hw = PW * s / 2
        for k in range(2):
            o = 24 + k * 22 + 6 * math.sin(t * 30)
            for side in (-1, 1):
                x = cx + side * (hw + o)
                d.arc((x - 30, cy - 120, x + 30, cy + 120), 300 if side > 0 else 120, 60 if side > 0 else 240,
                      fill=(*LARANJA, 200), width=5)

    # selo de confirmação
    tx, ty = local_to_frame(SW - 30, 120, cx, cy, s, ang)
    check_badge(frame, min(tx, W - 90), ty, (t - 20.3) / 1.0 if t < 22.4 else 0)
    if 22.2 <= t < 22.6:
        check_badge(frame, min(tx, W - 90), ty, 1.0 * (1 - ramp(t, 22.2, 22.6)))

    clock_badge(frame, t)
    info_chips(frame, t)

    frame.alpha_composite(TOP_SHADE)
    if z > 0:
        zs = TOP_SHADE.copy()
        zs.putalpha(TOP_SHADE.getchannel("A").point(lambda v: int(min(255, v * 1.15) * z)))
        frame.alpha_composite(zs)
        frame.alpha_composite(zs)
    caption(frame, t)
    step_tag(frame, t, 1, "ABRA A CONVERSA E ESCREVA", 8.3, 11.55)
    step_tag(frame, t, 2, "SEGURE O BOTÃO ENVIAR", 11.55, 15.25)
    step_tag(frame, t, 3, "ESCOLHA DIA E HORÁRIO", 15.25, 18.8)
    step_tag(frame, t, 4, "TOQUE EM ENVIAR", 18.8, 22.2)
    step_tag(frame, t, "BÔNUS", "CONFIRA EM MOSTRAR", 22.2, 25.9)
    logo_pill(frame, t, 33.3) if t >= 33.3 else None
    return frame.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "prancha":
        ts = [float(x) for x in sys.argv[2].split(",")]
        thumbs = [render(t).resize((360, 640)) for t in ts]
        cols = 6
        rows = math.ceil(len(thumbs) / cols)
        sheet_img = Image.new("RGB", (cols * 360, rows * 640), (40, 40, 40))
        for i, im in enumerate(thumbs):
            sheet_img.paste(im, ((i % cols) * 360, (i // cols) * 640))
        sheet_img.save(sys.argv[3])
        sys.exit()
    n = int(DUR * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "18", "-pix_fmt", "yuv420p", "video_mudo.mp4"], stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(render(i / FPS).tobytes())
        if i % 60 == 0:
            print(i, "/", n, flush=True)
    ff.stdin.close()
    ff.wait()
