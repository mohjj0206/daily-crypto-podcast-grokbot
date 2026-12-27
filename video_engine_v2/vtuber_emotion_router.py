#!/usr/bin/env python3
"""Emotion and speech-state router for 以太喵 / 比特汪 v3 VTuber clips.

Picks a talking clip from Traditional Chinese narration cues (or an explicit
emotion tag), and switches a host to the listening nod whenever that host is
silent or the co-host is the active speaker. Timeline entries carry a short
crossfade and never insert a static hold.
"""
from __future__ import annotations

import math
import re
import wave
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterable, Sequence

CHARACTERS = ("meow", "woof")

# Canonical emotion keys used by the clip library.
MEOW_EMOTIONS = ("excited", "shocked_roast", "serious_warning", "warm_cta")
WOOF_EMOTIONS = ("excited", "shocked_drama", "serious_analysis", "cheerful_laugh")

CLIP_FILES = {
    "meow": {
        "excited": "meow_v3_talk_excited.mp4",
        "shocked_roast": "meow_v3_talk_shocked_roast.mp4",
        "serious_warning": "meow_v3_talk_serious_warning.mp4",
        "warm_cta": "meow_v3_talk_warm_cta.mp4",
        "listen_nod": "meow_v3_listen_nod.mp4",
    },
    "woof": {
        "excited": "woof_v3_talk_confident.mp4",
        "confident": "woof_v3_talk_confident.mp4",
        "shocked_drama": "woof_v3_talk_shocked_drama.mp4",
        "shocked_roast": "woof_v3_talk_shocked_drama.mp4",
        "sarcastic_roast": "woof_v3_talk_cheerful_laugh.mp4",
        "serious_analysis": "woof_v3_talk_serious_analysis.mp4",
        "serious_warning": "woof_v3_talk_serious_analysis.mp4",
        "cheerful_laugh": "woof_v3_talk_cheerful_laugh.mp4",
        "warm_cta": "woof_v3_talk_cheerful_laugh.mp4",
        "listen_nod": "woof_v3_listen_nod.mp4",
    },
}

ALIASES = {
    "meow": {
        "excited": "excited",
        "talk_excited": "excited",
        "happy": "excited",
        "shocked": "shocked_roast",
        "shocked_roast": "shocked_roast",
        "roast": "shocked_roast",
        "serious": "serious_warning",
        "serious_warning": "serious_warning",
        "warning": "serious_warning",
        "warm": "warm_cta",
        "warm_cta": "warm_cta",
        "cta": "warm_cta",
        "listen": "listen_nod",
        "listen_nod": "listen_nod",
    },
    "woof": {
        "excited": "excited",
        "confident": "confident",
        "talk_confident": "confident",
        "shocked": "shocked_drama",
        "shocked_drama": "shocked_drama",
        "shocked_roast": "sarcastic_roast",
        "sarcastic_roast": "sarcastic_roast",
        "sarcastic": "sarcastic_roast",
        "roast": "sarcastic_roast",
        "deadpan": "sarcastic_roast",
        "drama": "shocked_drama",
        "serious": "serious_analysis",
        "serious_analysis": "serious_analysis",
        "serious_warning": "serious_warning",
        "warning": "serious_warning",
        "cheerful": "cheerful_laugh",
        "cheerful_laugh": "cheerful_laugh",
        "warm_cta": "warm_cta",
        "cta": "warm_cta",
        "warm": "warm_cta",
        "listen": "listen_nod",
        "listen_nod": "listen_nod",
    },
}

# Cue lists are scored; longer / stronger cues weigh more.
CUES = {
    "shocked": (
        (3, ("崩盤", "暴跌", "閃崩", "駭客", "被盜", "爆倉", "清算", "歸零", "黑天鵝", "插針", "腰斬")),
        (2, ("竟然", "居然", "嚇", "震驚", "傻眼", "離譜", "誇張", "天啊", "不會吧", "什麼鬼", "吐槽")),
        (2, ("跌破", "暴雷", "跑路", "擠兌", "脫鉤")),
    ),
    "serious": (
        (3, ("風險", "警告", "小心", "注意", "千萬不要", "切勿", "監管", "合規", "槓桿")),
        (2, ("分析", "數據", "鏈上", "資金費率", "支撐", "壓力", "宏觀", "利率", "通膨", "清算價")),
        (2, ("但是要提醒", "重點是", "冷靜", "別衝動", "風險控管")),
    ),
    "warm": (
        (3, ("訂閱", "按讚", "開啟小鈴鐺", "小鈴鐺", "分享給", "留言告訴")),
        (4, ("歡迎回來", "歡迎收看", "大家好", "謝謝收看", "下次見", "我們下集")),
        (1, ("一起來看",)),
        (1, ("朋友們", "觀眾朋友")),
    ),
    "excited": (
        (2, ("暴漲", "大漲", "突破", "新高", "起飛", "衝", "太猛", "厲害", "精彩", "好消息")),
        (2, ("來看看", "重點來了", "馬上", "超", "真的很")),
        (1, ("！", "!")),
    ),
}

TAG_RE = re.compile(
    r"(?:\[|【|\()\s*(?:emotion|情緒)\s*[:=：]\s*([A-Za-z_\u4e00-\u9fff]+)\s*(?:\]|】|\))",
    re.IGNORECASE,
)
INLINE_TAG_RE = re.compile(r"\bemotion\s*[:=]\s*([A-Za-z_]+)", re.IGNORECASE)

ZH_TAG = {
    "興奮": "excited",
    "開心": "excited",
    "驚訝": "shocked",
    "吐槽": "shocked",
    "震驚": "shocked",
    "嚴肅": "serious",
    "警告": "serious",
    "分析": "serious",
    "溫暖": "warm",
    "訂閱": "warm",
    "輕鬆": "warm",
}


def normalize_character(character: str) -> str:
    c = (character or "").strip().lower()
    if c in ("meow", "cat", "以太喵", "喵"):
        return "meow"
    if c in ("woof", "dog", "比特汪", "汪"):
        return "woof"
    raise ValueError(f"unknown character: {character}")


def _canonical_emotion(character: str, emotion: str) -> str:
    ch = normalize_character(character)
    key = (emotion or "").strip().lower()
    key = ZH_TAG.get(emotion.strip(), key) if emotion else key
    if key in ALIASES[ch]:
        return ALIASES[ch][key]
    # map shared buckets onto character-specific clips
    bucket = {"shocked": "shocked_roast" if ch == "meow" else "shocked_drama",
              "serious": "serious_warning" if ch == "meow" else "serious_analysis",
              "warm": "warm_cta" if ch == "meow" else "cheerful_laugh",
              "excited": "excited"}.get(key)
    if bucket:
        return ALIASES[ch].get(bucket, bucket)
    raise ValueError(f"unknown emotion {emotion!r} for {ch}")


def extract_explicit_emotion(text: str) -> str | None:
    if not text:
        return None
    m = TAG_RE.search(text) or INLINE_TAG_RE.search(text)
    if not m:
        return None
    return m.group(1).strip()


def classify_emotion(text: str, character: str = "meow", explicit: str | None = None) -> str:
    """Return the character-specific talking emotion for a narration segment."""
    ch = normalize_character(character)
    tag = explicit or extract_explicit_emotion(text or "")
    if tag:
        return _canonical_emotion(ch, tag)

    scores = {"excited": 0, "shocked": 0, "serious": 0, "warm": 0}
    src = text or ""
    for bucket, groups in CUES.items():
        for weight, words in groups:
            for w in words:
                if w in src:
                    scores[bucket] += weight

    # Prefer a clear winner; ties fall back to excited explanation.
    best = max(scores, key=lambda k: (scores[k], {"warm": 3, "shocked": 2, "serious": 1, "excited": 0}[k]))
    if scores[best] <= 0:
        best = "excited"
    return _canonical_emotion(ch, best)


def lookup_clip(character: str, emotion: str, state: str = "talk", asset_root: str | Path | None = None) -> str:
    """Return clip filename, or an absolute/joined path when asset_root is given."""
    ch = normalize_character(character)
    if state in ("listen", "listening", "pause", "listen_nod"):
        fname = CLIP_FILES[ch]["listen_nod"]
    else:
        emo = _canonical_emotion(ch, emotion)
        if emo == "listen_nod":
            fname = CLIP_FILES[ch]["listen_nod"]
        else:
            fname = CLIP_FILES[ch][emo]
    if asset_root is None:
        return fname
    return str(Path(asset_root) / fname)


@dataclass
class SpeechSpan:
    start: float
    end: float
    speaking: bool


def envelope_from_wav(path: str | Path, window_s: float = 0.05) -> tuple[list[float], float]:
    """Return RMS envelope and window length in seconds."""
    with wave.open(str(path), "rb") as wf:
        channels = wf.getnchannels()
        width = wf.getsampwidth()
        rate = wf.getframerate()
        n = wf.getnframes()
        raw = wf.readframes(n)
    if width != 2:
        raise ValueError("only 16-bit PCM wav is supported")
    import array
    samples = array.array("h")
    samples.frombytes(raw)
    if channels > 1:
        mono = []
        for i in range(0, len(samples), channels):
            mono.append(sum(samples[i:i + channels]) / channels)
    else:
        mono = list(samples)
    win = max(1, int(rate * window_s))
    env = []
    for i in range(0, len(mono), win):
        chunk = mono[i:i + win]
        if not chunk:
            continue
        rms = math.sqrt(sum(s * s for s in chunk) / len(chunk))
        env.append(rms)
    return env, win / rate


def segment_speech(
    envelope: Sequence[float],
    window_s: float,
    threshold: float | None = None,
    min_speech_s: float = 0.12,
    min_pause_s: float = 0.18,
) -> list[SpeechSpan]:
    """Split an RMS envelope into speech bursts and pauses."""
    if not envelope:
        return []
    vals = [float(x) for x in envelope]
    if threshold is None:
        ordered = sorted(vals)
        floor = ordered[max(0, int(len(ordered) * 0.2))]
        peak = ordered[min(len(ordered) - 1, int(len(ordered) * 0.9))]
        threshold = floor + 0.18 * max(peak - floor, 1e-6)
        # absolute silence guard
        threshold = max(threshold, peak * 0.08)

    flags = [v >= threshold for v in vals]
    spans: list[SpeechSpan] = []
    cur = flags[0]
    start_i = 0
    for i, f in enumerate(flags[1:], start=1):
        if f != cur:
            spans.append(SpeechSpan(start_i * window_s, i * window_s, cur))
            start_i = i
            cur = f
    spans.append(SpeechSpan(start_i * window_s, len(flags) * window_s, cur))

    # merge tiny opposite blips into neighbors
    changed = True
    while changed and len(spans) > 1:
        changed = False
        merged: list[SpeechSpan] = []
        i = 0
        while i < len(spans):
            sp = spans[i]
            dur = sp.end - sp.start
            limit = min_speech_s if sp.speaking else min_pause_s
            if dur < limit and merged:
                prev = merged[-1]
                merged[-1] = SpeechSpan(prev.start, sp.end, prev.speaking)
                changed = True
                i += 1
                continue
            if dur < limit and i + 1 < len(spans):
                nxt = spans[i + 1]
                spans[i + 1] = SpeechSpan(sp.start, nxt.end, nxt.speaking)
                changed = True
                i += 1
                continue
            merged.append(sp)
            i += 1
        # coalesce adjacent same-state
        compact: list[SpeechSpan] = []
        for sp in merged:
            if compact and compact[-1].speaking == sp.speaking:
                compact[-1] = SpeechSpan(compact[-1].start, sp.end, compact[-1].speaking)
            else:
                compact.append(sp)
        spans = compact
    return spans


@dataclass
class TimelineEvent:
    character: str
    start: float
    end: float
    state: str  # talk | listen
    emotion: str
    clip: str
    speaker: str | None
    crossfade_s: float

    def to_dict(self) -> dict:
        return asdict(self)


def _active_speaker_at(t: float, speaker_spans: Sequence[dict]) -> str | None:
    for sp in speaker_spans:
        if float(sp["start"]) <= t < float(sp["end"]):
            who = sp.get("speaker")
            if who:
                return normalize_character(str(who)) if str(who).lower() != "none" else str(who)
            return None
    return None


def _emotion_at(t: float, speaker_spans: Sequence[dict], character: str) -> str:
    for sp in speaker_spans:
        if float(sp["start"]) <= t < float(sp["end"]):
            if sp.get("emotion"):
                try:
                    return _canonical_emotion(character, str(sp["emotion"]))
                except ValueError:
                    pass
            return classify_emotion(str(sp.get("text") or ""), character)
    return classify_emotion("", character)


def build_character_timeline(
    character: str,
    speaker_spans: Sequence[dict],
    speech_spans: Sequence[SpeechSpan] | None = None,
    crossfade_s: float = 0.18,
    asset_root: str | Path | None = None,
) -> list[TimelineEvent]:
    """Build talk/listen timeline for one host.

    speaker_spans: dicts with start, end, speaker, optional text and emotion.
    speech_spans: optional audio speech/pause segmentation. A pause forces listen
    even if the script says this host is speaking.
    """
    ch = normalize_character(character)
    if not speaker_spans and not speech_spans:
        return []

    cuts = set()
    for sp in speaker_spans:
        cuts.add(round(float(sp["start"]), 3))
        cuts.add(round(float(sp["end"]), 3))
    if speech_spans:
        for sp in speech_spans:
            cuts.add(round(float(sp.start), 3))
            cuts.add(round(float(sp.end), 3))
    times = sorted(cuts)
    if len(times) < 2:
        return []

    def speech_active(t: float) -> bool:
        if not speech_spans:
            return True
        for sp in speech_spans:
            if sp.start <= t < sp.end:
                return bool(sp.speaking)
        return False

    events: list[TimelineEvent] = []
    for a, b in zip(times, times[1:]):
        if b - a < 1e-3:
            continue
        mid = (a + b) / 2
        speaker = _active_speaker_at(mid, speaker_spans)
        audible = speech_active(mid)
        talking = audible and speaker == ch
        state = "talk" if talking else "listen"
        emotion = _emotion_at(mid, speaker_spans, ch) if talking else "listen_nod"
        clip = lookup_clip(ch, emotion if talking else "listen_nod", state=state, asset_root=asset_root)
        if events and events[-1].state == state and events[-1].emotion == emotion and events[-1].clip == clip:
            events[-1].end = b
            continue
        events.append(TimelineEvent(
            character=ch,
            start=a,
            end=b,
            state=state,
            emotion=emotion,
            clip=clip,
            speaker=speaker,
            crossfade_s=crossfade_s,
        ))

    # Drop zero static holds: merge sub-crossfade slivers into the previous event
    # only when they are shorter than the crossfade and would flash.
    cleaned: list[TimelineEvent] = []
    for ev in events:
        if cleaned and (ev.end - ev.start) < min(0.08, crossfade_s * 0.5):
            cleaned[-1].end = ev.end
            continue
        cleaned.append(ev)
    return cleaned


def route_dialogue(
    segments: Sequence[dict],
    envelope: Sequence[float] | None = None,
    window_s: float = 0.05,
    crossfade_s: float = 0.18,
    asset_root: str | Path | None = None,
) -> dict:
    """Route both hosts.

    segments: [{start, end, speaker, text, emotion?}, ...]
    """
    speech = segment_speech(envelope, window_s) if envelope is not None else None
    out = {}
    for ch in CHARACTERS:
        out[ch] = [e.to_dict() for e in build_character_timeline(
            ch, segments, speech, crossfade_s=crossfade_s, asset_root=asset_root
        )]
    return out


def crossfade_filter(events: Sequence[TimelineEvent | dict], fps: int = 30) -> str:
    """Describe short crossfades between consecutive clip states.

    Returns a compact plan string the canvas/ffmpeg compositor can follow.
    Each boundary overlaps by crossfade_s; clips keep playing (loop) so there
    is no static hold.
    """
    parts = []
    for ev in events:
        d = ev.to_dict() if isinstance(ev, TimelineEvent) else ev
        parts.append(
            f"{d['start']:.2f}-{d['end']:.2f}:{Path(str(d['clip'])).name}:{d['state']}:xfade={d['crossfade_s']:.2f}"
        )
    return " | ".join(parts)


# Safe forward-only maximum slice durations (seconds) to avoid reverse-motion
# artifacts on ping-pong looped v3 clips and seam jumps on 6s legacy 30fps clips.
FORWARD_SAFE_MAX_DUR: dict[str, float] = {
    # New v3 30fps clips (strictly < source_duration - 0.25s AND within forward half for ping-pong clips)
    "woof_v3_talk_confident.mp4": 5.5,
    "woof_v3_talk_shocked_drama.mp4": 4.6,  # source 4.867s -> 4.60s strictly < dur - 0.25s
    "woof_v3_talk_serious_analysis.mp4": 5.4,
    "woof_v3_talk_cheerful_laugh.mp4": 5.5,
    "woof_v3_listen_nod.mp4": 5.3,
    "meow_v3_talk_excited.mp4": 5.3,
    "meow_v3_talk_shocked_roast.mp4": 4.6,
    "meow_v3_talk_serious_warning.mp4": 4.6,
    "meow_v3_talk_warm_cta.mp4": 5.3,
    "meow_v3_listen_nod.mp4": 5.3,
    # Existing fluid 30fps clips (forward-only 6.033s clips -> 5.5s strictly < dur - 0.25s)
    "dog_solo_excited.mp4": 5.5,
    "dog_solo_analyze.mp4": 5.5,
    "dog_solo_deadpan.mp4": 5.5,
    "dog_solo_summarize.mp4": 5.5,
    "dog_solo_warn.mp4": 1.9,  # turnaround at 2.0s; keep strictly forward-only
    "dog_solo_deadpan_mci30.mp4": 5.5,
    "cat_solo_explain.mp4": 5.5,
    "cat_solo_roast.mp4": 5.5,
    "cat_solo_shocked.mp4": 5.5,
    "cat_solo_emphasize.mp4": 5.5,
    "cat_solo_curious.mp4": 5.5,
}

# Fluid 30fps mixed pools combining BOTH new v3 clips AND existing 30fps clips.
# Every pool contains ONLY clips whose visual emotion & body language match that category.
MIXED_30FPS_POOLS: dict[str, dict[str, tuple[str, ...]]] = {
    "woof": {
        "shocked_drama": (
            "assets/vtuber_v3/woof_v3_talk_shocked_drama.mp4",
            "assets/vtuber_speaker_bound_clips/dog_solo_excited.mp4",
            "assets/vtuber_speaker_bound_clips/dog_solo_warn.mp4",
        ),
        "sarcastic_roast": (
            "assets/vtuber_speaker_bound_clips/dog_solo_deadpan.mp4",
            "assets/vtuber_v3/woof_v3_talk_cheerful_laugh.mp4",
        ),
        "serious_analysis": (
            "assets/vtuber_v3/woof_v3_talk_serious_analysis.mp4",
            "assets/vtuber_speaker_bound_clips/dog_solo_analyze.mp4",
        ),
        "serious_warning": (
            "assets/vtuber_speaker_bound_clips/dog_solo_warn.mp4",
            "assets/vtuber_v3/woof_v3_talk_serious_analysis.mp4",
            "assets/vtuber_speaker_bound_clips/dog_solo_analyze.mp4",
        ),
        "confident": (
            "assets/vtuber_v3/woof_v3_talk_confident.mp4",
            "assets/vtuber_speaker_bound_clips/dog_solo_summarize.mp4",
        ),
        "excited": (
            "assets/vtuber_speaker_bound_clips/dog_solo_excited.mp4",
            "assets/vtuber_v3/woof_v3_talk_confident.mp4",
        ),
        "warm_cta": (
            "assets/vtuber_v3/woof_v3_talk_cheerful_laugh.mp4",
            "assets/vtuber_speaker_bound_clips/dog_solo_summarize.mp4",
        ),
        "cheerful_laugh": (
            "assets/vtuber_v3/woof_v3_talk_cheerful_laugh.mp4",
            "assets/vtuber_speaker_bound_clips/dog_solo_excited.mp4",
        ),
        "listen_nod": (
            "assets/vtuber_v3/woof_v3_listen_nod.mp4",
        ),
    },
    "meow": {
        "excited": (
            "assets/vtuber_v3/meow_v3_talk_excited.mp4",
            "assets/vtuber_speaker_bound_clips/cat_solo_explain.mp4",
            "assets/vtuber_speaker_bound_clips/cat_solo_curious.mp4",
        ),
        "shocked_roast": (
            "assets/vtuber_v3/meow_v3_talk_shocked_roast.mp4",
            "assets/vtuber_speaker_bound_clips/cat_solo_shocked.mp4",
            "assets/vtuber_speaker_bound_clips/cat_solo_roast.mp4",
        ),
        "serious_warning": (
            "assets/vtuber_v3/meow_v3_talk_serious_warning.mp4",
            "assets/vtuber_speaker_bound_clips/cat_solo_emphasize.mp4",
        ),
        "warm_cta": (
            "assets/vtuber_v3/meow_v3_talk_warm_cta.mp4",
            "assets/vtuber_speaker_bound_clips/cat_solo_explain.mp4",
        ),
        "listen_nod": (
            "assets/vtuber_v3/meow_v3_listen_nod.mp4",
        ),
    },
}

# Content-level body-language scoring cues for each clip filename (eliminates blind round-robin).
CLIP_CONTENT_CUES: dict[str, tuple[str, ...]] = {
    "woof_v3_talk_shocked_drama.mp4": (
        "蒸發", "歸零", "駭客", "掏空", "被捕", "起訴", "暫停", "幽靈", "Willy", "昏倒", "荒唐", "失竊", "破產", "震驚", "哭著感謝",
    ),
    "dog_solo_deadpan.mp4": (
        "諧音", "法胖", "換輪胎", "PHP", "星巴克", "冰咖啡", "撿回", "五百塊", "防手癢", "定存", "吐槽", "魔幻", "中風", "掉進溝裡", "荒謬",
    ),
    "dog_solo_analyze.mp4": (
        "鏈上", "鑑識", "WizSec", "假匿名", "公開帳本", "轉賣", "版本控制", "法庭", "數據", "拆解", "受託人", "公告", "時間線",
    ),
    "woof_v3_talk_serious_analysis.mp4": (
        "法庭", "版本控制", "官方公告", "小林信明", "還款期限", "二零二七", "審理", "結構", "紀錄", "冷靜", "合規",
    ),
    "dog_solo_warn.mp4": (
        "Not your keys", "冷錢包", "私鑰", "保命鐵律", "大到不能倒", "警告", "小心", "千萬不要", "風險",
    ),
    "dog_solo_summarize.mp4": (
        "濃縮", "三條", "保命鐵律", "截圖", "說穿了", "災難級", "總結", "重點", "核心",
    ),
    "woof_v3_talk_confident.mp4": (
        "我是比特汪", "翻開來", "凡走過必留下痕跡", "真功夫", "撮合", "歷史", "檔案",
    ),
    "dog_solo_excited.mp4": (
        "暴漲", "二十倍", "百倍", "周杰倫", "瘋狂", "逆轉奇蹟", "飆到", "搶", "大賺",
    ),
    "woof_v3_talk_cheerful_laugh.mp4": (
        "歡迎回到", "訂閱", "小鈴鐺", "按讚", "留言", "掰掰", "開心", "笑", "山溝",
    ),
}


def forward_safe_max_dur(clip_path: str | Path, default: float = 5.3) -> float:
    """Return the maximum safe forward-only slice duration (seconds) for a clip."""
    name = Path(clip_path).name
    return float(FORWARD_SAFE_MAX_DUR.get(name, default))


def select_mixed_30fps_clip(
    character: str,
    text: str = "",
    state: str = "talk",
    shot_index: int = 0,
    explicit: str | None = None,
    repo_root: str | Path | None = None,
    required_dur: float | None = None,
    preferred_clip: str | None = None,
    prev_clip: str | None = None,
) -> tuple[Path, float, str]:
    """Select a fluid 30fps clip driven by narration emotion & body language (NO blind round-robin).

    Returns (resolved_clip_path, forward_safe_max_duration_sec, canonical_emotion).
    """
    ch = normalize_character(character)
    root = Path(repo_root) if repo_root is not None else Path(__file__).resolve().parent.parent
    if state == "listen":
        emo = "listen_nod"
    else:
        emo = classify_emotion(text, character=ch, explicit=explicit)

    # 1. Explicit per-shot clip override (when safe for required_dur)
    if preferred_clip:
        pref_path = Path(preferred_clip)
        if not pref_path.is_absolute():
            pref_path = root / pref_path
        if pref_path.exists():
            pref_max = forward_safe_max_dur(pref_path)
            if required_dur is None or required_dur <= pref_max + 1e-6:
                return pref_path, pref_max, emo

    pool = MIXED_30FPS_POOLS[ch].get(emo) or MIXED_30FPS_POOLS[ch]["excited"]
    existing = [root / rel for rel in pool if (root / rel).exists()]
    if not existing:
        fallback = root / "assets" / "vtuber_v3" / lookup_clip(ch, emo, state=state)
        return fallback, forward_safe_max_dur(fallback), emo

    # 2. Filter strictly by forward-safe duration when required_dur is given
    if required_dur is not None:
        fitting = [p for p in existing if forward_safe_max_dur(p) >= required_dur - 1e-6]
        candidates = fitting if fitting else [max(existing, key=forward_safe_max_dur)]
    else:
        candidates = existing

    # 3. Content-driven scoring (body-language match + avoid immediate back-to-back repeat)
    src = text or ""
    prev_name = Path(prev_clip).name if prev_clip else None

    def _score(idx_p: tuple[int, Path]) -> tuple[int, int, int]:
        pos, p = idx_p
        cues = CLIP_CONTENT_CUES.get(p.name, ())
        cue_hits = sum(1 for w in cues if w in src)
        not_repeat = 0 if (prev_name and p.name == prev_name and len(candidates) > 1) else 1
        # Primary: semantic body-language hits; Secondary: avoid immediate repeat; Tertiary: pool priority
        return (cue_hits, not_repeat, -pos)

    _, chosen = max(enumerate(candidates), key=_score)
    return chosen, forward_safe_max_dur(chosen), emo
