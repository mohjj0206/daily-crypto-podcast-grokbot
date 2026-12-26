#!/usr/bin/env python3
"""Assemble book_ep05_layered_money_v9_script.json with all 75 beats + 6 Shorts beats."""
from __future__ import annotations
import json
from pathlib import Path
from _ep05_part1 import BEATS_PART1
from _ep05_part2 import BEATS_PART2, SHORTS_BEATS
from _ep05_extra import EXTRA_BY_AFTER_ID, EXTRA_SHORTS_BEAT

REPO = Path("/workspace/daily-crypto-podcast-grokbot")
OUT = REPO / "video_engine_v2" / "book_ep05_layered_money_v9_script.json"

beats = []
for b in (BEATS_PART1 + BEATS_PART2):
    beats.append(b)
    if b["id"] in EXTRA_BY_AFTER_ID:
        beats.extend(EXTRA_BY_AFTER_ID[b["id"]])

shorts_beats = []
for sb in SHORTS_BEATS:
    shorts_beats.append(sb)
    if sb["id"] == "sh02":
        shorts_beats.append(EXTRA_SHORTS_BEAT)

# Validate B-roll uniqueness
used_broll: list[str] = []
for b in beats:
    for sh in b.get("shots", []):
        if sh.get("type") == "broll":
            used_broll.append(sh["asset"])

dups = [a for a in set(used_broll) if used_broll.count(a) > 1]
assert not dups, f"Duplicate B-roll assets found: {dups}"

total_chars = sum(len(b["tts"]) for b in beats)
shorts_chars = sum(len(b["tts"]) for b in shorts_beats)

doc = {
    "episode_id": "book_ep05_layered_money_v9",
    "series": "好書深潛",
    "episode_num": "EP05",
    "title": "【好書深潛 EP05】你的存款只是銀行欠條？《分層貨幣 Layered Money》深度拆解：從1252佛羅倫斯金幣到2026穩定幣美債與比特幣現貨ETF真相！",
    "shorts_title": "你的銀行存款其實只是「第二層欠條」？《分層貨幣》揭開美債、USDT與比特幣ETF真相！｜好書深潛 EP05 #Shorts #比特幣 #幣圈報報",
    "chapters": [
        {"id": "cold_open", "title": "開場：你的銀行存款，其實只是第二層欠條？", "start_beat": "b01"},
        {"id": "ch1", "title": "第一章：1252 佛羅倫斯金弗羅林——什麼是 Layer 1 第一層貨幣？", "start_beat": "b03"},
        {"id": "ch2", "title": "第二章：匯票、安特衛普貼現與 1609 阿姆斯特丹銀行破產啟示", "start_beat": "b10"},
        {"id": "ch3", "title": "第三章：英格蘭銀行到 1913 聯準會——Fedwire 與四層貨幣金字塔", "start_beat": "b18"},
        {"id": "ch4", "title": "第四章：1933 沒收黃金到 1971 尼克森衝擊——美債如何篡位當上 Layer 1？", "start_beat": "b24"},
        {"id": "ch5", "title": "第五章：失修的美元大廈——歐洲美元、2008 海嘯與 2019 回購市場驚魂", "start_beat": "b31"},
        {"id": "ch6", "title": "第六章：貨幣文藝復興——書中如何把比特幣定位為新世代 Layer 1？", "start_beat": "b36"},
        {"id": "ch7", "title": "第七章：【2021書中 vs. 2026現實】美國禁 CBDC、GENIUS Act 與 USDT 狂買 1,410 億美債", "start_beat": "b41"},
        {"id": "ch8", "title": "第八章：【2021書中 vs. 2026現實】貝萊德 IBIT 現貨 ETF、閃電網路與 2026 雙金字塔", "start_beat": "b47"},
        {"id": "ch9", "title": "第九章：老莫深度剖析——普通投資人的「跨層級」風控與三尺配置法", "start_beat": "b54"},
        {"id": "ch10", "title": "第十章：全書濃縮三大實戰檢核清單與結尾", "start_beat": "b58"},
    ],
    "beats": beats,
    "shorts_beats": shorts_beats,
}

OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Wrote {OUT}")
print(f"Main beats: {len(beats)}, total TTS chars: {total_chars}")
print(f"Unique B-roll count: {len(used_broll)} (0 duplicates)")
print(f"Shorts beats: {len(shorts_beats)}, total TTS chars: {shorts_chars}")
