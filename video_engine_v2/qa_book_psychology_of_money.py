#!/usr/bin/env python3
"""Generate contact sheets and a sentence-aligned review reel for 《致富心態》."""
import json, re, subprocess, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "out_book_psychology_of_money"
WORK = OUT / "work" / "preqa"
WORK.mkdir(parents=True, exist_ok=True)
MAIN = OUT / "book_psychology_of_money_main.mp4"
SHORTS = OUT / "book_psychology_of_money_shorts.mp4"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

SEGMENTS = [
  {
    "name": "Opening / Book Intro",
    "start": 32.8,
    "end": 41.266666666666666,
    "frames": 254,
    "text": "今天的《好書深潛》，以太喵和比特汪要一起讀摩根・豪瑟的《致富心態》，英文原名 The Psychology of Money。"
  },
  {
    "name": "Fixed Intro",
    "start": 60.0640625,
    "end": 70.0640625,
    "frames": 300,
    "text": "[Fixed Intro music]"
  },
  {
    "name": "Chapter 1 Left-visual / Right-bullet",
    "start": 86.56666666666666,
    "end": 93.16666666666666,
    "frames": 198,
    "text": "所以在高通膨年代長大的人，跟在低利率年代長大的人，對「存錢」和「冒險」的感覺完全不一樣。"
  },
  {
    "name": "Chapter 2 Luck and risk",
    "start": 162.46666666666667,
    "end": 167.8,
    "frames": 160,
    "text": "瑞德生活節儉，把省下來的錢買進績優股，然後長期抱著。"
  },
  {
    "name": "Chapter 4 Animated Canvas chart",
    "start": 340.7,
    "end": 349.09999999999997,
    "frames": 252,
    "text": "書中寫道，如果巴菲特三十歲才開始投資，然後六十歲就退休，他的成就可能不會被全世界記住。"
  },
  {
    "name": "Chapter 5 Survival",
    "start": 441.9,
    "end": 447.16666666666663,
    "frames": 158,
    "text": "豪瑟用這個故事說明，賺到錢的方法，不一定能幫你守住錢。"
  },
  {
    "name": "Chapter 6 B-roll",
    "start": 518.1333333333333,
    "end": 525.5333333333333,
    "frames": 222,
    "text": "所以就算你常常判斷錯誤，只要少數幾次對的時候你還在場上，而且部位還在，結果仍然可能很好。"
  },
  {
    "name": "Chapter 8 Left-visual / Right-bullet",
    "start": 670.0666666666667,
    "end": 679.5333333333334,
    "frames": 284,
    "text": "在幣圈，安全邊際可以很具體：不要把短期要用的生活費拿去買幣，保留緊急預備金，也不要用借來的錢加槓桿。"
  },
  {
    "name": "Chapter 10 Studio banter",
    "start": 808.3333333333334,
    "end": 818.2666666666667,
    "frames": 298,
    "text": "比特汪，你聽完之後，有沒有覺得自己比較像清潔工瑞德，還是比較像愛冒險的交易員？我比較像瑞德家的狗！"
  },
  {
    "name": "Fixed Outro",
    "start": 840.0244374999992,
    "end": 852.0244374999992,
    "frames": 360,
    "text": "[Fixed Outro music]"
  }
]

def run(args):
    subprocess.run([str(a) for a in args], check=True)

def parse_ass(path):
    def sec(v):
        h, m, s = v.split(":")
        return int(h) * 3600 + int(m) * 60 + float(s)
    cues = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("Dialogue:"):
            p = line.split(":", 1)[1].strip().split(",", 9)
            cues.append((sec(p[1]), sec(p[2]), p[9]))
    return cues

def terminal(text):
    return bool(re.search(r"[。！？!?][」』”’）)]?$", text.strip()))

def validate():
    cues = parse_ass(OUT / "book_psychology_of_money_main.ass")
    for seg in SEGMENTS:
        a, b = seg["start"], seg["end"]
        overlap = [i for i, (s, e, _) in enumerate(cues) if s < b and e > a]
        if seg["name"].startswith("Fixed"):
            assert not overlap, seg
            continue
        assert overlap, seg
        i, j = overlap[0], overlap[-1]
        assert cues[i][0] >= a and cues[j][1] <= b, seg
        assert i == 0 or terminal(cues[i-1][2]), seg
        assert terminal(cues[j][2]), seg
        assert "".join(cues[k][2] for k in overlap) == seg["text"], seg

def sheet(video, times, dest, cols, tw, th):
    font = ImageFont.truetype(FONT, 24)
    label_h = 36
    rows = (len(times) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * tw, rows * (th + label_h)), (12, 18, 30))
    draw = ImageDraw.Draw(canvas)
    def grab(item):
        i, t = item
        p = WORK / f"{dest.stem}_{i:02d}.png"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", video,
             "-frames:v", "1", "-vf", f"scale={tw}:{th}:flags=lanczos", p])
        return p
    with ThreadPoolExecutor(4) as ex:
        paths = list(ex.map(grab, enumerate(times)))
    for i, (t, p) in enumerate(zip(times, paths)):
        x, y = (i % cols) * tw, (i // cols) * (th + label_h)
        with Image.open(p) as im:
            canvas.paste(im.convert("RGB"), (x, y + label_h))
        label = f"{i+1:02d}   {int(t)//60:02d}:{t%60:04.1f}"
        draw.text((x + 12, y + 2), label, font=font, fill=(255, 255, 255))
    canvas.save(dest, quality=92, subsampling=0)

def contact():
    main_times = [3.8, 37.5, 65.0, 91.5, 167.5, 181.0, 256.5, 345.8,
                  446.8, 508.0, 521.5, 583.5, 647.8, 675.2, 810.5, 846.0]
    shorts_times = [1.5, 5.5, 9.5, 14.0, 18.0, 22.0, 24.0, 27.0, 31.5, 35.5]
    sheet(MAIN, main_times, OUT / "qa_main_sheet.jpg", 4, 960, 540)
    sheet(SHORTS, shorts_times, OUT / "qa_shorts_strip.jpg", 5, 432, 768)

def reel():
    validate()
    def render(item):
        i, seg = item
        d = seg["frames"] / 30
        p = WORK / f"reel_{i:02d}.mp4"
        vf = f"fps=30,scale=1920:1080,setsar=1,fade=t=in:st=0:d=0.30,fade=t=out:st={d-.30:.6f}:d=0.30,format=yuv420p"
        af = f"aresample=48000,apad,atrim=duration={d:.6f},afade=t=in:st=0:d=0.30,afade=t=out:st={d-.30:.6f}:d=0.30"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{seg['start']:.6f}", "-i", MAIN,
             "-t", f"{d:.6f}", "-map", "0:v:0", "-map", "0:a:0",
             "-vf", vf, "-af", af, "-frames:v", seg["frames"],
             "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-r", "30",
             "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", p.with_suffix(".mov")])
        return p.with_suffix(".mov")
    with ThreadPoolExecutor(4) as ex:
        paths = list(ex.map(render, enumerate(SEGMENTS)))
    listing = WORK / "concat.txt"
    listing.write_text("".join(f"file '{p}'\n" for p in paths))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", listing,
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
         OUT / "review_reel.mp4"])
    (WORK / "segments.json").write_text(json.dumps(SEGMENTS, ensure_ascii=False, indent=2), encoding="utf-8")

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("all", "contact"):
        contact()
    if mode in ("all", "reel"):
        reel()
