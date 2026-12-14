"""Abertura com o Euler: cortes secos sem pausa, zoom a cada corte, gancho na tela
desde o 1º quadro e legenda da fala palavra por palavra.
Uso: python3 intro.py <video_do_euler.mp4> [prancha saida.jpg]
Gera intro_mudo.mp4 (só vídeo) e intro_audio.wav.
"""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
from render import (W, H, FPS, BIG, OUT_B, F, LARANJA, rr, back_out, ramp, TOP_SHADE)

SRC = sys.argv[1]
# trechos mantidos (início, fim no vídeo original) e o zoom de cada um (de, até)
SEGS = [(0.36, 4.10, 1.00, 1.06), (4.10, 7.06, 1.14, 1.20), (7.76, 8.60, 1.22, 1.30)]
# palavras com o tempo em que começam no vídeo original (transcrição do vidIQ)
WORDS = [(0.46, "Você"), (1.28, "viu"), (1.56, "a"), (1.76, "nova"), (1.98, "ferramenta"), (2.34, "que"),
         (2.50, "o"), (2.52, "WhatsApp"), (2.74, "disponibilizou?"), (4.14, "Agora"), (4.42, "Feliz"),
         (4.84, "Natal"), (5.18, "e"), (5.36, "Feliz"), (5.58, "Ano"), (5.72, "Novo"), (6.04, "mas"),
         (6.16, "não"), (6.26, "vou"), (6.40, "esquecer"), (6.74, "mais."), (7.84, "Olha"), (8.04, "aí"),
         (8.16, "pra"), (8.24, "você"), (8.34, "ver.")]
HL = {"FERRAMENTA", "WHATSAPP", "NATAL", "NOVO", "ESQUECER", "OLHA"}
GROUPS = [[0, 1], [2, 3, 4], [5, 6, 7], [8], [9], [10, 11], [12, 13, 14, 15], [16, 17, 18], [19, 20],
          [21, 22], [23, 24, 25]]

def src_to_out(ts):
    acc = 0
    for a, b, *_ in SEGS:
        if a <= ts <= b + 0.05:
            return acc + (ts - a)
        acc += b - a
    return None

OUTW = [(src_to_out(t), w) for t, w in WORDS]
DUR = sum(b - a for a, b, *_ in SEGS)
CAP = F("BigShoulders-Bold.ttf", 104)
HOOK = F("BigShoulders-Bold.ttf", 104)
HOOK_LINES = [["4", "PASSOS", "E", "SEU"], ["FELIZ", "NATAL", "SAI"], ["SOZINHO", "À", "00:00"]]
HOOK_HL = {"4", "PASSOS", "00:00"}

def frames(a, b):
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", str(a), "-t", str(b - a), "-i", SRC,
                          "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        yield Image.frombytes("RGB", (W, H), buf)

def zoom(img, s, fy=0.0, fx=0.5):
    if s <= 1.001:
        return img
    w, h = int(W / s), int(H / s)
    x = int((W - w) * fx)
    y = int((H - h) * fy)
    return img.crop((x, y, x + w, y + h)).resize((W, H), Image.LANCZOS)

def text_stroke(d, xy, s, font, fill, a=255):
    d.text(xy, s, font=font, fill=(*fill, a), stroke_width=7, stroke_fill=(0, 0, 0, int(a * 0.85)))

def hook(frame, t):
    ov = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # selo "NOVO NO WHATSAPP"
    f = OUT_B(34)
    s = "NOVO NO WHATSAPP"
    w = f.getlength(s) + 48
    rr(d, (70, 222, 70 + w, 280), 29, fill=(*LARANJA, 255))
    d.text((94, 251), s, font=f, fill=(15, 15, 15), anchor="lm")
    y = 300
    k = 0
    fade = 1 - ramp(t, 2.4, 2.75)
    if fade <= 0:
        frame.alpha_composite(ov)
        return
    for line in HOOK_LINES:
        x = 70
        for wd in line:
            # todo o texto já aparece no quadro 0 (vira capa); só um "pulo" leve em sequência
            p = back_out(min(1, (t + 0.35 - 0.05 * k) / 0.35))
            dy = (1 - p) * 18
            col = LARANJA if wd in HOOK_HL else (255, 255, 255)
            text_stroke(d, (x, y + dy - (1 - fade) * 30), wd, HOOK, col, int(255 * fade))
            x += HOOK.getlength(wd + " ")
            k += 1
        y += 112
    frame.alpha_composite(ov)

def captions(frame, t):
    cur = None
    for g in GROUPS:
        t0 = OUTW[g[0]][0] - 0.03
        nxt = GROUPS.index(g) + 1
        t1 = OUTW[GROUPS[nxt][0]][0] - 0.03 if nxt < len(GROUPS) else DUR + 1
        if t0 <= t < t1:
            cur = g
    if cur is None:
        return
    ov = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    items = [(OUTW[i][0], OUTW[i][1].upper()) for i in cur]
    sp = CAP.getlength(" ")
    lines, ln, lw = [], [], 0
    for wt, wd in items:
        ww = CAP.getlength(wd)
        if ln and lw + sp + ww > 900:
            lines.append((ln, lw)); ln, lw = [], 0
        ln.append((wt, wd, ww)); lw += (sp if lw else 0) + ww
    lines.append((ln, lw))
    y = 1300 - (len(lines) - 1) * 110
    for ln, lw in lines:
        x = (W - lw) / 2
        for wt, wd, ww in ln:
            p = (t - wt) / 0.16
            if p > 0:
                pe = back_out(min(1, p))
                col = LARANJA if wd.strip(".,?") in HL else (255, 255, 255)
                fs = 0.85 + 0.15 * pe
                tile = Image.new("RGBA", (int(ww + 40), 150), (0, 0, 0, 0))
                text_stroke(ImageDraw.Draw(tile), (20, 10), wd, CAP, col, int(255 * min(1, p * 1.6)))
                tile = tile.resize((int(tile.width * fs), int(tile.height * fs)), Image.LANCZOS)
                ov.alpha_composite(tile, (int(x + ww / 2 - tile.width / 2), int(y + 75 - tile.height / 2)))
            x += ww + sp
        y += 110
    frame.alpha_composite(ov)

def build(out_times=None):
    t_out = 0.0
    sheet = []
    ff = None
    if out_times is None:
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                               "-crf", "18", "-pix_fmt", "yuv420p", "intro_mudo.mp4"], stdin=subprocess.PIPE)
    i = 0
    global COUNTS
    COUNTS = []
    for a, b, z0, z1 in SEGS:
        n0 = i
        seg_len = b - a
        for j, img in enumerate(frames(a, b)):
            t = i / FPS
            k = min(1, j / FPS / seg_len)
            fr = zoom(img, z0 + (z1 - z0) * k, fx=0.5).convert("RGBA")
            shade = TOP_SHADE.copy()
            shade.putalpha(TOP_SHADE.getchannel("A").point(lambda v: int(v * 0.8)))
            fr.alpha_composite(shade)
            hook(fr, t)
            captions(fr, t)
            # flash curtinho no corte (padrão de interrupção)
            if j < 2 and i > 0:
                fr.alpha_composite(Image.new("RGBA", fr.size, (255, 255, 255, 70 if j == 0 else 30)))
            # saída: zoom rápido nos últimos quadros, pra emendar no tutorial
            if t > DUR - 0.2:
                q = (t - (DUR - 0.2)) / 0.2
                fr = zoom(fr.convert("RGB"), 1 + 0.25 * q, 0.5).convert("RGBA")
            rgb = fr.convert("RGB")
            if ff:
                ff.stdin.write(rgb.tobytes())
            elif any(abs(t - x) < 0.5 / FPS for x in out_times):
                sheet.append(rgb.resize((360, 640)))
            i += 1
        COUNTS.append(i - n0)
    if ff:
        ff.stdin.close(); ff.wait()
    return sheet

if __name__ == "__main__":
    if len(sys.argv) > 2:
        ts = [0, 0.5, 1.5, 2.6, 3.8, 4.4, 5.4, 6.3, 7.0, 7.4]
        th = build(ts)
        img = Image.new("RGB", (360 * len(th), 640))
        for k, im in enumerate(th):
            img.paste(im, (k * 360, 0))
        img.save(sys.argv[2])
        sys.exit()
    build()
    # áudio: os mesmos trechos, emendados com fades curtinhos
    parts = []
    flt = []
    for k, (a, b, *_) in enumerate(SEGS):
        flt.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={b - a - 0.06}:d=0.06,apad=whole_dur={COUNTS[k] / FPS:.4f},atrim=0:{COUNTS[k] / FPS:.4f}[s{k}]")
        parts.append(f"[s{k}]")
    flt.append("".join(parts) + f"concat=n={len(SEGS)}:v=0:a=1,aresample=44100,aformat=channel_layouts=stereo,"
               "highpass=f=90,afftdn=nf=-28,equalizer=f=3000:t=q:w=1.2:g=3,"
               "acompressor=threshold=-22dB:ratio=3:attack=5:release=90:makeup=2,loudnorm=I=-13:TP=-1.2:LRA=7[a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", SRC, "-filter_complex", ";".join(flt),
                    "-map", "[a]", "intro_audio.wav"], check=True)
    print("ok", DUR)
