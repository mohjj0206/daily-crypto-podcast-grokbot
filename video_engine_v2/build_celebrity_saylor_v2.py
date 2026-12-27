#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Rebuild 《名人訪談 · 喵解讀：麥可・塞勒（Michael Saylor / Strategy）》 (v2)
Strictly adheres to CHANNEL_SOUL_RULES_HUB.md Section 3.6 & erchuang locked architecture:
- Real 1080p Bloomberg Crypto (2026-10-13) interview clips as evidence (8 unique clips, <=13.5s each)
- ZERO "拆解", ZERO "EP0x/EPx", ZERO Laomo, ZERO custom charts/infographics, ZERO meta phrasing
- 以太喵 solo (zh-TW-HsiaoChenNeural, +20% / 1.2x speed) bottom-right ONLY while explaining; HIDDEN during interview clips
- Dual-color 100% verbatim synced subtitles: Yellow (#FFD700) commentary / White (#FFFFFF) interview translation
- Official channel Fixed Intro (info.mp3) & Fixed Outro (outro.mp3)
- Uniform -15 LUFS loudness across all narration and interview clips
- Companion 9:16 vertical traffic Shorts (1080x1920, ~40s) + ~85s Multi-Segment Review Reel
"""
import asyncio
import json
import os
import re
import subprocess
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

import edge_tts

REPO = Path("/workspace/daily-crypto-podcast-grokbot")
OUT = REPO / "out_celebrity_saylor_v2"
WORK = OUT / "work"
ASSETS_ARCHIVE = REPO / "assets" / "celebrity_saylor_v2"
SRC_INTERVIEW = Path("/tmp/saylor_sources/bloomberg_2026.mp4")

W, H = 1920, 1080
FPS = 30

FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
if not os.path.exists(FONT_B):
    FONT_B = "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc"
FONT_R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
if not os.path.exists(FONT_R):
    FONT_R = FONT_B

CAT_CLIPS = {
    "curious": REPO / "assets/vtuber_speaker_bound_clips/cat_solo_curious.mp4",
    "emphasize": REPO / "assets/vtuber_speaker_bound_clips/cat_solo_emphasize.mp4",
    "explain": REPO / "assets/vtuber_speaker_bound_clips/cat_solo_explain.mp4",
    "roast": REPO / "assets/vtuber_speaker_bound_clips/cat_solo_roast.mp4",
    "shocked": REPO / "assets/vtuber_speaker_bound_clips/cat_solo_shocked.mp4",
}

BANNED_WORDS = [
    "拆解", "EP0", "EP1", "EP2", "EP3", "EP4", "EP5", "EP6", "EP7", "EP8", "EP9",
    "老莫", "鉤子", "hook", "先講結論", "注意聽", "聽到了嗎", "回顧一下",
]

COLORS = {
    "W": (245, 248, 255),
    "C": (102, 224, 255),
    "Y": (255, 214, 68),
    "R": (255, 104, 104),
    "G": (106, 242, 168),
    "M": (175, 188, 210),
}

# ==============================================================================
# COMPLETE EDITORIAL SCRIPT — 100% FACT-CHECKED (Bloomberg Crypto 2026-10-13 +
# Strategy Official Investor Briefing as of 2026-12-06 + Fed Chair Kevin Warsh)
# ==============================================================================
SCENES = [
    # --- COLD OPEN (before Fixed Intro) ---
    {
        "id": "cold_open",
        "kind": "N",
        "chapter": "開場直擊",
        "emo": "shocked",
        "title": "喊了六年「永不賣幣」\n塞勒竟然破戒了？",
        "lines": [
            ("2026 年 10 月 Bloomberg 專訪親口證實", "C"),
            ("先賣 32 顆試水溫，接著賣出數千顆 BTC", "R"),
            ("這台「10% 印鈔機」到底是神話還是壓力？", "Y"),
        ],
        "text": (
            "喊了整整六年「永遠不要賣掉你的比特幣」，全球最大比特幣企業大戶麥可塞勒，竟然在彭博專訪親口承認，公司今年夏天賣掉了數千顆比特幣！"
            "更誇張的是，他還把自家產品比喻成「年息百分之十、又不用立刻繳稅的銀行帳戶」。"
            "他到底是轉型成華爾街金融魔術師，還是八十五萬顆比特幣背後的配息壓力終於藏不住了？"
        ),
    },
    # --- FIXED INTRO INSERTED AUTOMATICALLY AFTER COLD OPEN ---

    # --- CHAPTER 1 ---
    {
        "id": "n01",
        "kind": "N",
        "chapter": "01｜破戒賣幣：給市場打預防針？",
        "emo": "explain",
        "title": "Bloomberg Crypto 獨家專訪\n2026 年 10 月華盛頓現場",
        "lines": [
            ("受訪者：Strategy 創辦人兼執行董事長 麥可塞勒", "W"),
            ("訪談背景：華盛頓 DC Fintech Week 世界銀行現場", "M"),
            ("焦點質問：為什麼打破「永遠持有」承諾賣出比特幣？", "Y"),
        ],
        "text": (
            "歡迎回到名人訪談喵解讀，我是以太喵！今天要帶大家一起看懂的，是二零二六年十月十三號，彭博加密節目在華盛頓金融科技週現場，對 Strategy 創辦人兼執行董事長麥可塞勒做的獨家專訪。"
            "對台灣幣圈觀眾來說，塞勒過去幾乎就是「死抱比特幣不放」的代名詞，每次公司改名、發債、募資，大家看到的都是買買買。"
            "所以當主持人直接逼問，為什麼他們在夏天突然賣出比特幣，甚至引發市場短線恐慌時，塞勒的回答，讓整個華爾街跟幣圈都瞬間清醒了。我們直接聽他本人的原話！"
        ),
    },
    {
        "id": "i01",
        "kind": "I",
        "chapter": "01｜破戒賣幣：給市場打預防針？",
        "source": "Bloomberg Crypto · 2026/10/13",
        "start": 476.8,
        "end": 490.0,
        "subs": [
            (0.0, 3.0, "我們是在給市場打預防針，", "We were inoculating the market,"),
            (3.0, 6.2, "第一次賣出 32 顆比特幣時大家過度反應，", "and the first move of 32 Bitcoin people overreacted to,"),
            (6.2, 13.2, "但後來我們賣出數千顆比特幣，市場完全沒被嚇到。", "but later on we sold thousands of Bitcoin without the market reacting at all."),
        ],
    },
    {
        "id": "n02",
        "kind": "N",
        "chapter": "01｜破戒賣幣：給市場打預防針？",
        "emo": "roast",
        "title": "「打預防針」背後的真正轉向\n信仰大戶變身結構化金融公司",
        "lines": [
            ("先賣 32 顆測水溫，確認不崩盤再賣數千顆", "R"),
            ("從「只買不賣的囤幣教主」正式切換角色", "Y"),
            ("關鍵定調：任何資產、任何方向都能交易", "C"),
        ],
        "text": (
            "大家有感受到那句「給市場打預防針」有多敢講嗎？以前散戶只要賣個零點一顆就被嘴成紙手，結果教主本人先賣三十二顆測試市場耐受度，發現大家罵完就算了，後面直接賣了數千顆，還笑說市場後來甚至反漲。"
            "不過吐槽歸吐槽，如果我們冷靜下來看他接下來對公司的新定義，你就會明白這根本不是一時興起，而是整家公司商業模式的根本重寫。"
        ),
    },
    {
        "id": "i02",
        "kind": "I",
        "chapter": "01｜破戒賣幣：給市場打預防針？",
        "source": "Bloomberg Crypto · 2026/10/13",
        "start": 392.3,
        "end": 404.1,
        "subs": [
            (0.0, 3.8, "理解我們公司的方式，就是一家結構化金融公司。", "The way to think of our company is we're a structured finance company."),
            (3.8, 7.2, "在任何一天，我們都可能買進或賣出比特幣，", "So on any given day, we might buy Bitcoin or sell Bitcoin."),
            (7.2, 11.8, "買進或賣出美元，也可能買進或賣出自家股票。", "We might buy dollars or sell dollars. We might buy equity or sell equity."),
        ],
    },
    {
        "id": "n03",
        "kind": "N",
        "chapter": "01｜破戒賣幣：給市場打預防針？",
        "emo": "emphasize",
        "title": "這句話為什麼超級重要？\nMSTR 不再等於「純粹的比特幣替身」",
        "lines": [
            ("過去散戶買 MSTR：當成免管私鑰的比特幣現貨", "W"),
            ("2026 新現實：主動在股權、信用、美元、BTC 間套利", "Y"),
            ("好處是更有彈性，壞處是多了公司操作與信用變數", "C"),
        ],
        "text": (
            "這段話其實是整場訪談最值得畫線的重點！以前很多投資人買 MSTR 股票，是把它當成「永遠只進不出的比特幣金庫」。"
            "但現在塞勒把話講明了：Strategy 是一家「結構化金融公司」，今天可以發股票換比特幣，明天也可以賣比特幣換美元、回購特別股或股票，目標是在股權、信用與資本市場之間套利。"
            "如果你也想知道這套金融飛輪在最新財報下到底有多驚人、又藏了哪些散戶最容易忽略的風險，記得先按讚訂閱幣圈報報，我們把後面更硬核的真相一次講透！"
        ),
    },

    # --- CHAPTER 2 ---
    {
        "id": "n04",
        "kind": "N",
        "chapter": "02｜AI 搶走資金？塞勒的稀缺資產論",
        "emo": "curious",
        "title": "全市場資金湧向 AI\n比特幣要靠什麼搶回焦點？",
        "lines": [
            ("主持人直球提問：AI 吸金效應正在排擠加密市場", "W"),
            ("塞勒觀點：AI 反而會摧毀大量人力密集型軟體股", "C"),
            ("資金終點：尋找「機器人無法量產」的稀缺資本", "Y"),
        ],
        "text": (
            "接著主持人拋出一個二零二六年所有投資人都在問的痛點：現在全世界熱錢都在追人工智慧、追算力、追晶片，加密貨幣看起來完全被排擠了，資金到底什麼時候才會回頭？"
            "塞勒的切入角度非常有意思，他認為 AI 雖然火熱，卻同時在摧毀許多依賴數萬名員工與傳統軟體護城河的上市公司，反而讓股票風險變大。來聽聽他對稀缺資產的經典論述！"
        ),
    },
    {
        "id": "i03",
        "kind": "I",
        "chapter": "02｜AI 搶走資金？塞勒的稀缺資產論",
        "source": "Bloomberg Crypto · 2026/10/13",
        "start": 151.4,
        "end": 161.1,
        "subs": [
            (0.0, 4.4, "資本投資人會去尋找機器人無法量產的東西，", "Capital investors are going to look for things that the robots can't make more of."),
            (4.4, 9.7, "而現在大宗商品之王就是比特幣，因為它是數位資本。", "And certainly the king of commodities right now is Bitcoin because it's digital capital."),
        ],
    },
    {
        "id": "n05",
        "kind": "N",
        "chapter": "02｜AI 搶走資金？塞勒的稀缺資產論",
        "emo": "explain",
        "title": "理性檢驗：塞勒說對了一半\n另一半要看 2026 總經現實",
        "lines": [
            ("長期邏輯成立：2,100 萬顆硬上限無法被 AI 複製", "G"),
            ("短期現實考驗：2026 年 5 月聯準會主席華許上任", "Y"),
            ("殖利率與流動性偏緊，敘事再好也要熬過總經週期", "R"),
        ],
        "text": (
            "平心而論，塞勒這句「尋找機器人無法量產的資產」，長期邏輯是站得住腳的。當 AI 讓程式碼、文案、甚至軟體服務的邊際成本一路往下壓，總量永遠鎖死兩千一百萬顆的比特幣，稀缺性確實更突出。"
            "不過我們也不能只聽多頭故事就熱血沸騰！回到二零二六年的總經現實，五月新任聯準會主席華許上任後，市場雖然期待監管環境更友善，但短端美債殖利率與偏鷹派的流動性態度，依然讓比特幣經歷了劇烈震盪。"
            "那塞勒本人怎麼看當下的位階呢？他直接端出了兩百週移動平均線！"
        ),
    },
    {
        "id": "i04",
        "kind": "I",
        "chapter": "02｜AI 搶走資金？塞勒的稀缺資產論",
        "source": "Bloomberg Crypto · 2026/10/13",
        "start": 48.2,
        "end": 60.7,
        "subs": [
            (0.0, 3.8, "我們認為現在正處於新一輪牛市的起點。", "Well, we think we're at the beginning of a bull market."),
            (3.8, 8.8, "我們通常觀察比特幣與 200 週均線的關係，先前略微跌破後反彈，", "We normally look at Bitcoin vs 200-week moving average, and we bounced slightly below it."),
            (8.8, 12.5, "現在正重新往上走。", "Now we're moving up."),
        ],
    },

    {
        "id": "n05b",
        "kind": "N",
        "chapter": "02｜AI 搶走資金？塞勒的稀缺資產論",
        "emo": "roast",
        "title": "華爾街都在瘋 AI\n為什麼塞勒說「數位資本」反而更簡單？",
        "lines": [
            ("AI 軍備競賽：估值高、資本支出龐大、贏家難以預測", "W"),
            ("塞勒觀點：數位資本與數位信用其實沒那麼複雜，只是反共識", "C"),
            ("我們聽聽他對 AI 投資與比特幣投資的直接對比", "Y"),
        ],
        "text": (
            "而且塞勒還補了一刀很扎心的對比：現在大家覺得買 AI 股票很合理、買比特幣很瘋狂，但 AI 產業其實資本支出極高、技術迭代極快、誰會勝出充滿變數。"
            "反過來，他認為數位資本和數位信用本質上並不複雜，只是多數傳統機構還不習慣用這套思維看待資產負債表。我們聽聽他的原話！"
        ),
    },
    {
        "id": "i09",
        "kind": "I",
        "chapter": "02｜AI 搶走資金？塞勒的稀缺資產論",
        "source": "Bloomberg Crypto · 2026/10/13",
        "start": 339.8,
        "end": 354.6,
        "subs": [
            (0.0, 4.4, "他們懂數位智慧，但我要說的是那些投資既昂貴、高風險又複雜。", "They understand digital intelligence, but those investments are expensive, risky and complicated."),
            (4.4, 9.6, "多數市場還沒看懂數位資本、數位信用與數位股權，", "Most of the market doesn't understand digital capital, digital credit, and digital equity."),
            (9.6, 14.8, "這些投資其實沒那麼高風險，也沒有那麼複雜。", "Those investments aren't that risky and they're actually not that complicated."),
        ],
    },

    # --- CHAPTER 3 ---
    {
        "id": "n06",
        "kind": "N",
        "chapter": "03｜數位信用飛輪：10% 配息真是銀行帳戶？",
        "emo": "emphasize",
        "title": "Strategy 真正的核心武器\n把比特幣切成高息特別股與高波動股權",
        "lines": [
            ("比特幣本身：約 40% 年化波動率的數位資本", "W"),
            ("往下切割：發行特別股（STRK/STRF/STRC），壓低波動換 10% 配息", "C"),
            ("往上放大：讓 MSTR 普通股承接更高波動與期權溢價", "Y"),
        ],
        "text": (
            "接下來這一段，是整場訪談技術含量最高、也最容易讓一般投資人聽得一頭霧水的部分，我用最白話的方式幫大家翻譯。"
            "塞勒現在不再把比特幣當成一塊只能擺著不動的金磚，而是把它當成「金融原料」。他透過發行不同層級的特別股，像是 STRK、STRF、STRC，把比特幣原本劇烈的波動率抽離出來，做成號稱低波動、高配息的「數位信用」，賣給想要領息的機構跟保守資金；再把多出來的波動率集中到 MSTR 普通股身上，讓期權市場買單。來聽他怎麼形容這套切蛋糕的工程！"
        ),
    },
    {
        "id": "i05",
        "kind": "I",
        "chapter": "03｜數位信用飛輪：10% 配息真是銀行帳戶？",
        "source": "Bloomberg Crypto · 2026/10/13",
        "start": 262.0,
        "end": 274.1,
        "subs": [
            (0.0, 4.6, "你可以把這塊資本切割降階，做成數位信用產品，", "You can carve that block of capital and step it down into digital credit,"),
            (4.6, 8.2, "創造出波動率不到 10 的工具，", "so you can create something with a volatility less than 10"),
            (8.2, 12.1, "而且以資本返還方式支付 10% 股息。", "that pays a 10% dividend as a return of capital."),
        ],
    },
    {
        "id": "n07",
        "kind": "N",
        "chapter": "03｜數位信用飛輪：10% 配息真是銀行帳戶？",
        "emo": "curious",
        "title": "全場最狂金句出現\n連彭博主持人都忍不住笑出來",
        "lines": [
            ("塞勒把 Strategy 稱為「印鈔機（Money Machine）」", "Y"),
            ("前提條件：比特幣年化報酬必須跑贏約 10% 的門檻利率", "C"),
            ("更直接比喻成「10% 免稅銀行帳戶」——真的這麼甜？", "R"),
        ],
        "text": (
            "講到興奮處，塞勒越講越嗨，直接說只要比特幣每年漲幅超過百分之十的門檻，公司就能靠發行數位信用不斷賺取巨額淨利，甚至把這套產品講成全世界最強的金融商品。聽聽這句讓現場主持人都忍不住笑出聲的超狂發言！"
        ),
    },
    {
        "id": "i06",
        "kind": "I",
        "chapter": "03｜數位信用飛輪：10% 配息真是銀行帳戶？",
        "source": "Bloomberg Crypto · 2026/10/13",
        "start": 815.8,
        "end": 823.4,
        "subs": [
            (0.0, 2.2, "我們認為我們擁有全球最好的產品，就是信用。", "We think we've got the best product in the world, which is credit."),
            (2.2, 5.2, "誰不想要一個年息 10% 又不用繳稅的銀行帳戶？", "I mean, who doesn't want a bank account that pays 10% that doesn't get taxed?"),
            (5.2, 7.6, "我是說，每個人都想要。", "I mean, everybody wants that."),
        ],
    },
    {
        "id": "n08",
        "kind": "N",
        "chapter": "03｜數位信用飛輪：10% 配息真是銀行帳戶？",
        "emo": "roast",
        "title": "冷靜查帳！2026 年 12 月官方簡報真實數字\n特別股絕對不是銀行定存",
        "lines": [
            ("比特幣儲備：853,000 顆 BTC（約佔總供給 4.06%）", "W"),
            ("總儲備 460.5 億美元（含 45.1 億美元現金與美元儲備）", "C"),
            ("優先債權：可轉債 67.1 億 + 特別股 119.4 億 = 186.5 億美元", "R"),
            ("年利息＋股息支出：13.4 億美元｜mNAV 已壓縮至 1.03x", "Y"),
        ],
        "text": (
            "好，這裡以太喵一定要幫大家踩一下煞車！把特別股比喻成「百分之十免稅銀行帳戶」，聽起來超爽，但這根本是頂級業務話術。"
            "銀行帳戶有存款保險，特別股沒有！所謂資本返還只是遞延稅負、降低成本基礎，不是永遠免稅，而且清償順位還排在債權人後面。"
            "我們直接核對 Strategy 二零二六年十二月六號發布的官方投資人簡報：公司目前握有八十五萬三千顆比特幣，約佔全網總供給四點零六趴，加上四十五點一億美元的美元儲備與現金，總儲備四百六十點五億美元。"
            "但帳面另一頭，公司背負了六十七點一億美元的債務，以及高達一百一十九點四億美元的特別股，加起來超過一百八十六億美元的優先求償權！"
            "這代表公司每年要支付高達十三點四億美元的利息與特別股股息，比特幣的門檻年化報酬率高達十點三七趴！更關鍵的是，當年讓投資人瘋狂的 MSTR 淨值溢價 mNAV，到二零二六年十二月已經大幅壓縮到只剩一點零三倍！"
        ),
    },

    # --- CHAPTER 4 ---
    {
        "id": "n09",
        "kind": "N",
        "chapter": "04｜為何必須能賣幣？對加密市場的雙面刃",
        "emo": "emphasize",
        "title": "把前面所有線索串起來\n賣幣不是背叛，而是現金流現實",
        "lines": [
            ("每年固定支出 13.4 億美元，美元儲備約可撐 3.36 年", "Y"),
            ("一旦 mNAV 接近 1x，靠發新股溢價募資的空間大幅縮小", "R"),
            ("主持人二度追問：真的不再永遠持有比特幣了嗎？", "C"),
        ],
        "text": (
            "看到剛剛那份十二月官方簡報，你瞬間就懂為什麼塞勒要在十月專訪裡提前「給市場打預防針」了！"
            "公司現在帳上雖然有約可支撐三點三六年利息股息的美元儲備，但當 mNAV 壓縮到一點零三倍附近，過去那套「高溢價發普通股、無痛買幣」的順風車就沒那麼好搭了。"
            "所以當主持人第二次追問他「是不是真的不再永遠持有比特幣」，塞勒講得非常坦白，我們直接聽原音！"
        ),
    },
    {
        "id": "i07",
        "kind": "I",
        "chapter": "04｜為何必須能賣幣？對加密市場的雙面刃",
        "source": "Bloomberg Crypto · 2026/10/13",
        "start": 696.7,
        "end": 709.3,
        "subs": [
            (0.0, 4.5, "如果公司未來要支撐數十億美元的數位信用、", "So if the company is going to back billions of dollars of digital credit"),
            (4.5, 7.6, "並支付數十億美元的股息，", "and pay billions of dollars of dividends in the future,"),
            (7.6, 12.6, "那在必要時能夠將主要資產變現就非常重要。", "then it's important to be able to monetize our primary asset when and if we need to."),
        ],
    },
    {
        "id": "n10",
        "kind": "N",
        "chapter": "04｜為何必須能賣幣？對加密市場的雙面刃",
        "emo": "shocked",
        "title": "理性評估：Strategy 模式對幣圈的\n真正好處、壞處與實際影響",
        "lines": [
            ("【好處】2026 年截至 12 月募資 224.38 億美元導入買盤", "G"),
            ("【壞處】單一企業握有 4.06% 供給，潛在賣壓高度集中", "R"),
            ("【實際影響】牛市當超級加速器，熊市則成市場緊盯的壓力測試點", "Y"),
        ],
        "text": (
            "講到這裡，我們來幫大家做一個最扎實、不偏頗的影響評估！Strategy 這套模式，對整個加密貨幣市場到底是好事還是壞事？"
            "先講好處：二零二六年截至十二月六號，光是一家 Strategy 就透過普通股和特別股募資高達兩百二十四點三八億美元，把原本買不到、也不敢直接碰比特幣的傳統債市和機構資金，實打實引進了比特幣生態，這絕對強化了比特幣作為機構級儲備資產的地位。"
            "再講壞處：全網超過百分之四的比特幣集中在同一家掛牌公司手裡，而且綁著每年十三點四億美元的配息承諾。這代表未來只要比特幣進入長期盤整或熊市，整個市場都會拿放大鏡盯著它的美元儲備跟 mNAV。"
            "所以實際影響非常明確：牛市時，它是放大買盤的超級引擎；但在高利率或熊市震盪期，它已經從「絕對不會賣的定海神針」，變成了一個會隨週期雙向調節的巨型資金池。"
        ),
    },

    # --- CHAPTER 5 ---
    {
        "id": "n11",
        "kind": "N",
        "chapter": "05｜百年豪賭 vs. 台灣散戶的務實選擇",
        "emo": "curious",
        "title": "比特幣何時重返十萬美元？\n塞勒最經典的「百年格局」閃避球",
        "lines": [
            ("塞勒長期預測：未來 20 年比特幣年化成長 20%–30%", "W"),
            ("主持人追問具體時間點：今年底？還是明年中？", "C"),
            ("大戶可以用百年做規劃，但一般散戶的現金流扛得住嗎？", "Y"),
        ],
        "text": (
            "專訪中塞勒也多次喊出比特幣一定會重返六位數、突破十萬美元，並給出未來二十年年化成長兩成到三成的長期預期。"
            "不過當主持人忍不住追問「到底什麼時候破十萬？今年底還是明年中？」的時候，塞勒直接打出一記教科書等級的太極拳。"
        ),
    },
    {
        "id": "i08",
        "kind": "I",
        "chapter": "05｜百年豪賭 vs. 台灣散戶的務實選擇",
        "source": "Bloomberg Crypto · 2026/10/13",
        "start": 604.4,
        "end": 613.3,
        "subs": [
            (0.0, 3.4, "主持人：麥可，十萬美元大概什麼時候到？", "Anchor: 100,000 by when, Michael?"),
            (3.4, 6.2, "塞勒：我不是短線交易員，", "Saylor: Uh, I'm not a short-term trader."),
            (6.2, 8.9, "我們做規劃，是以世紀為單位的。", "We make plans, you know, in centuries."),
        ],
    },
    {
        "id": "n12",
        "kind": "N",
        "chapter": "05｜百年豪賭 vs. 台灣散戶的務實選擇",
        "emo": "explain",
        "title": "幣圈報報的明確立場\n看懂金融魔術，守住自己的現貨底線",
        "lines": [
            ("比特幣現貨：零交易對手風險，無需扛公司稀釋與配息壓力", "G"),
            ("MSTR 普通股：放大波動，額外承擔股權稀釋與 mNAV 壓縮", "Y"),
            ("高息特別股：絕非定存，本質是承擔比特幣與公司信用的工具", "R"),
        ],
        "text": (
            "「我們以世紀為單位做規劃」，這句話聽起來很霸氣，但以太喵要很誠實地提醒大家：塞勒可以談一百年，因為他背靠華爾街資本市場跟四十五億美元的現金儲備；我們一般上班族和散戶，過生活要付房租、繳帳單，沒有人能拿急用錢去賭一個世紀！"
            "所以幣圈報報的立場非常清楚：如果你認同比特幣長期的稀缺價值，最乾淨、最不需要擔心公司稀釋、債務順位或溢價歸零的方式，永遠是閒錢分批持有比特幣現貨、不開槓桿、不追短線。"
            "至於 MSTR 普通股或百分之十高配息的特別股，它們是華爾街的結構化金融工具，漲的時候很刺激，跌的時候也會加倍考驗心態，千萬不要把它們誤當成穩賺不賠的銀行定存。以上純屬訪談解讀與數據分享，不構成任何投資建議，投資前請務必做好獨立研究！"
            "你覺得塞勒「必要時會賣幣」是走向成熟的聰明轉型，還是信仰鬆動的警訊？歡迎在底下留言跟我們討論，喜歡這集記得按讚、訂閱、分享給身邊關注美股和幣圈的朋友，我們下一集名人訪談喵解讀見！"
        ),
    },
]

# ==============================================================================
# COMPANION 9:16 VERTICAL TRAFFIC SHORTS (~40s)
# ==============================================================================
SHORTS_SEGMENTS = [
    {
        "id": "sh_clip1",
        "kind": "I",
        "source": "Bloomberg Crypto · 2026/10/13",
        "start": 482.5,
        "end": 490.0,
        "subs": [
            (0.0, 3.2, "第一次賣 32 顆大家過度反應，", "first move of 32 Bitcoin people overreacted,"),
            (3.2, 7.5, "後來我們賣出數千顆比特幣，市場完全沒反應！", "later we sold thousands of Bitcoin without the market reacting!"),
        ],
    },
    {
        "id": "sh_nar1",
        "kind": "N",
        "emo": "shocked",
        "kicker": "破戒賣幣真相",
        "headline": "喊了 6 年永不賣幣\n塞勒竟然親口改口？",
        "bullets": [
            ("2026/12 官方簡報：85.3 萬顆 BTC", "W"),
            ("年利息＋股息高達 13.4 億美元", "R"),
            ("mNAV 淨值溢價已壓縮至 1.03x", "Y"),
        ],
        "text": (
            "喊了六年「永遠不要賣比特幣」的麥可塞勒，竟然在彭博專訪親口承認賣了數千顆比特幣！"
            "翻開 Strategy 十二月最新簡報就懂了：公司雖然握有八十五萬三千顆比特幣，但每年利息和特別股股息高達十三點四億美元，溢價更壓縮到只剩一點零三倍！"
        ),
    },
    {
        "id": "sh_clip2",
        "kind": "I",
        "source": "Bloomberg Crypto · 2026/10/13",
        "start": 817.6,
        "end": 823.3,
        "subs": [
            (0.0, 3.4, "誰不想要年息 10% 免稅的銀行帳戶？", "Who doesn't want a 10% tax-free bank account?"),
            (3.4, 5.7, "我是說，每個人都想要！", "I mean, everybody wants that!"),
        ],
    },
    {
        "id": "sh_nar2",
        "kind": "N",
        "emo": "roast",
        "kicker": "別被話術騙了",
        "headline": "10% 配息絕非定存！\n買現貨還是 MSTR？",
        "bullets": [
            ("特別股無存款保險，排在債權人後面", "R"),
            ("點下方關聯影片看完整深度解讀！", "Y"),
        ],
        "text": (
            "聽起來超甜，但特別股絕對不是銀行定存！散戶該抱比特幣現貨還是買 MSTR？點擊下方關聯影片看完整解讀，記得訂閱幣圈報報！"
        ),
    },
]

def run(cmd, check=True):
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if check and res.returncode != 0:
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(map(str, cmd[:8]))}\n{res.stderr[-1000:]}")
    return res


def probe_dur(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        text=True,
    ).strip()
    return float(out)


def fnt(sz: int, bold: bool = True):
    return ImageFont.truetype(FONT_B if bold else FONT_R, sz)


def check_banned():
    for s in SCENES:
        texts = [s.get("chapter", ""), s.get("title", ""), s.get("text", "")]
        texts += [l[0] for l in s.get("lines", [])]
        texts += [sub[2] for sub in s.get("subs", [])]
        joined = " ".join(texts)
        for bw in BANNED_WORDS:
            if bw.lower() in joined.lower():
                raise ValueError(f"BANNED WORD '{bw}' found in Main scene {s['id']}!")
    for s in SHORTS_SEGMENTS:
        texts = [s.get("kicker", ""), s.get("headline", ""), s.get("text", "")]
        texts += [b[0] for b in s.get("bullets", [])]
        texts += [sub[2] for sub in s.get("subs", [])]
        joined = " ".join(texts)
        for bw in BANNED_WORDS:
            if bw.lower() in joined.lower():
                raise ValueError(f"BANNED WORD '{bw}' found in Shorts scene {s['id']}!")
    # Verify no consecutive duplicate cat emotions
    prev_emo = None
    for s in SCENES:
        if s["kind"] == "N":
            if s["emo"] == prev_emo:
                raise ValueError(f"Consecutive duplicate cat emotion '{s['emo']}' at {s['id']}!")
            prev_emo = s["emo"]
    print("[OK] Hard-rule blacklist & zero-consecutive-emotion check passed!")


async def synth_tts_one(text: str, mp3_raw: Path, boundaries_json: Path):
    if mp3_raw.exists() and mp3_raw.stat().st_size > 2000 and boundaries_json.exists():
        return
    comm = edge_tts.Communicate(
        text=text,
        voice="zh-TW-HsiaoChenNeural",
        rate="+20%",
        boundary="SentenceBoundary",
    )
    boundaries = []
    with open(mp3_raw, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] in ("SentenceBoundary", "WordBoundary"):
                boundaries.append({
                    "offset": chunk["offset"] / 1e7,
                    "duration": chunk["duration"] / 1e7,
                    "text": chunk["text"],
                })
    boundaries_json.write_text(json.dumps(boundaries, ensure_ascii=False, indent=2), encoding="utf-8")


def normalize_audio(src: Path, dst: Path):
    if dst.exists() and dst.stat().st_size > 2000:
        return
    # Pad tiny 0.12s tail silence so sentences breathe naturally without clipping
    run([
        "ffmpeg", "-y", "-v", "error", "-i", str(src),
        "-af", "apad=pad_dur=0.14,loudnorm=I=-15:TP=-1.5:LRA=7,aresample=48000",
        "-c:a", "aac", "-b:a", "192k", "-ac", "2", str(dst),
    ])


def ass_ts(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def split_verbatim_chunks(text: str, max_chars: int = 22) -> list[str]:
    """Split text into 100% verbatim subtitle chunks without dropping a single character."""
    parts = [p for p in re.split(r"(?<=[。？！；：，、])", text) if p]
    chunks = []
    buf = ""
    for p in parts:
        if len(buf) + len(p) <= max_chars:
            buf += p
        else:
            if buf:
                chunks.append(buf)
                buf = ""
            while len(p) > max_chars:
                chunks.append(p[:max_chars])
                p = p[max_chars:]
            buf = p
    if buf:
        chunks.append(buf)
    # Verify 100% verbatim preservation
    assert "".join(chunks) == text, "Subtitle chunking dropped characters!"
    return chunks


def build_verbatim_events(text: str, total_dur: float, boundaries_path: Path, max_chars: int = 22, style: str = "Sub"):
    """Align 100% verbatim chunks using edge_tts SentenceBoundary timestamps (with proportional fallback)."""
    bdata = json.loads(boundaries_path.read_text(encoding="utf-8")) if boundaries_path.exists() else []
    speech_dur = max(0.5, total_dur - 0.12)
    events = []
    if bdata and abs(sum(len(b["text"]) for b in bdata) - len(text)) <= max(8, int(len(text) * 0.12)):
        # Use exact sentence timing, then sub-split each sentence proportionally if > max_chars
        # Ensure we still emit 100% of original text verbatim
        rebuilt = []
        cursor = 0
        for idx, b in enumerate(bdata):
            b_start = b["offset"]
            b_end = bdata[idx + 1]["offset"] if idx + 1 < len(bdata) else speech_dur
            b_end = max(b_end, b_start + max(0.25, b["duration"]))
            # Grab matching slice from original text
            bt = b["text"].strip()
            pos = text.find(bt[:6], cursor) if len(bt) >= 2 else cursor
            if pos == -1 or pos > cursor + 10:
                pos = cursor
            end_pos = min(len(text), pos + len(bt))
            # Include any trailing punctuation immediately following
            while end_pos < len(text) and text[end_pos] in "。？！；：，、」』）":
                end_pos += 1
            seg_txt = text[cursor:end_pos]
            cursor = end_pos
            if not seg_txt:
                continue
            rebuilt.append((b_start, min(total_dur, b_end), seg_txt))
        if cursor < len(text):
            if rebuilt:
                s0, s1, st = rebuilt[-1]
                rebuilt[-1] = (s0, total_dur, st + text[cursor:])
            else:
                rebuilt.append((0.0, total_dur, text[cursor:]))
        # Verify 100% verbatim!
        if "".join(r[2] for r in rebuilt) == text:
            for s0, s1, seg_txt in rebuilt:
                sub_chunks = split_verbatim_chunks(seg_txt, max_chars=max_chars)
                span = max(0.2, s1 - s0)
                t = s0
                tot_len = max(1, len(seg_txt))
                for c in sub_chunks:
                    d = span * len(c) / tot_len
                    events.append((t, t + d, style, c, 10))
                    t += d
            return events

    # Fallback: proportional across full speech duration (guaranteed 100% verbatim)
    chunks = split_verbatim_chunks(text, max_chars=max_chars)
    tot_len = max(1, len(text))
    t = 0.0
    for c in chunks:
        d = speech_dur * len(c) / tot_len
        events.append((t, min(total_dur, t + d), style, c, 10))
        t += d
    return events


def write_ass_16x9(path: Path, events: list):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Noto Sans CJK TC,66,&H0000D7FF,&H0000D7FF,&H00000000,&HB0000000,-1,0,0,0,100,100,1,0,1,5,2,2,110,110,44,1
Style: SubOrig,Noto Sans CJK TC,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&HB0000000,-1,0,0,0,100,100,1,0,1,5,2,2,100,100,96,1
Style: SubEn,Noto Sans CJK TC,32,&H00D8E0F0,&H00FFFFFF,&H00000000,&HB0000000,0,0,0,0,100,100,0,0,1,3,1,2,100,100,42,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    body = "".join(
        f"Dialogue: {layer},{ass_ts(a)},{ass_ts(b)},{style},,0,0,0,,{tx}\n"
        for a, b, style, tx, layer in events
    )
    path.write_text(head + body, encoding="utf-8")


def write_ass_9x16(path: Path, events: list):
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: SubY,Noto Sans CJK TC,58,&H0000D7FF,&H0000D7FF,&H14000000,&H14000000,-1,0,0,0,100,100,1,0,3,22,0,5,40,40,0,1
Style: SubW,Noto Sans CJK TC,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&HB8000000,-1,0,0,0,100,100,1,0,1,5,2,5,40,40,0,1
Style: SubEnS,Noto Sans CJK TC,34,&H00D0DCF0,&H00FFFFFF,&H00000000,&HB8000000,0,0,0,0,100,100,0,0,1,3,1,5,40,40,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    body = "".join(
        f"Dialogue: {layer},{ass_ts(a)},{ass_ts(b)},{style},,0,0,0,,{tx}\n"
        for a, b, style, tx, layer in events
    )
    path.write_text(head + body, encoding="utf-8")


# ==============================================================================
# EDITORIAL VISUAL CARDS (Clean, Zero Custom Charts, Zero Overlap, >=90 Craft)
# ==============================================================================
def make_editorial_bg() -> Image.Image:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    bg = np.zeros((H, W, 3), dtype=np.float32)
    bg[:, :, 0] = 7 + 9 * (yy / H)
    bg[:, :, 1] = 11 + 11 * (yy / H)
    bg[:, :, 2] = 22 + 18 * (1.0 - xx / W)
    # Warm subtle amber glow behind right cat studio column
    dist = np.sqrt(((xx - 1540.0) / 520.0) ** 2 + ((yy - 440.0) / 420.0) ** 2)
    glow = np.clip(1.0 - dist, 0.0, 1.0) ** 2.1
    bg[:, :, 0] += glow * 42.0
    bg[:, :, 1] += glow * 26.0
    bg[:, :, 2] += glow * 8.0
    im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid)
    for x in range(0, W, 120):
        gd.line([(x, 0), (x, H)], fill=(80, 115, 165, 22), width=1)
    for y in range(0, H, 120):
        gd.line([(0, y), (W, y)], fill=(80, 115, 165, 18), width=1)
    im = Image.alpha_composite(im, grid)
    return im


def wrap_px(draw, text: str, font_obj, max_w: int) -> list[str]:
    out = []
    for raw_line in text.split("\n"):
        cur = ""
        for tok in re.findall(r"[A-Za-z0-9][A-Za-z0-9.,%/+$-]*|.", raw_line):
            if cur and draw.textlength(cur + tok, font=font_obj) > max_w:
                out.append(cur)
                cur = tok
            else:
                cur += tok
        if cur:
            out.append(cur)
    return out


def make_narration_card(scene: dict, out_path: Path, chapter_idx: int, total_chapters: int):
    im = make_editorial_bg()
    d = ImageDraw.Draw(im)

    # Top bar: Series brand left + Chapter pill right
    d.rounded_rectangle([(72, 46), (480, 98)], radius=12, fill=(20, 32, 54, 225), outline=(232, 184, 110, 160), width=2)
    d.text((94, 56), "名人訪談 · 喵解讀  ｜  幣圈報報", font=fnt(26, True), fill=(238, 198, 122))

    ch_txt = scene["chapter"]
    ch_f = fnt(28, True)
    ch_w = int(d.textlength(ch_txt, font=ch_f))
    d.rounded_rectangle([(W - ch_w - 118, 44), (W - 64, 98)], radius=12, fill=(18, 28, 48, 220), outline=(102, 224, 255, 140), width=2)
    d.text((W - ch_w - 92, 55), ch_txt, font=ch_f, fill=(116, 228, 255))

    # Left editorial column (strictly x=80..1135, y=132..840 — guaranteed ZERO overlap with footer or subs!)
    title_f = fnt(62, True)
    tlines = wrap_px(d, scene["title"], title_f, 1040)
    if len(tlines) >= 3:
        title_f = fnt(52, True)
        tlines = wrap_px(d, scene["title"], title_f, 1040)
    y = 136
    step_t = 68 if len(tlines) >= 3 else 80
    for i, tl in enumerate(tlines):
        col = (255, 214, 72) if i == len(tlines) - 1 else (246, 249, 255)
        d.text((84, y + 3), tl, font=title_f, fill=(0, 0, 0, 180))
        d.text((80, y), tl, font=title_f, fill=col)
        y += step_t

    # Gold accent bar
    d.rounded_rectangle([(82, y + 6), (340, y + 13)], radius=4, fill=(242, 192, 82))
    y += 38

    # Editorial takeaway bullets — auto-compact when 4 bullets or wrapped lines so y stays strictly <= 835
    is_dense = len(scene["lines"]) >= 4 or len(tlines) >= 3
    bullet_f = fnt(32 if is_dense else 35, False)
    line_h = 42 if is_dense else 46
    pad_v = 18 if is_dense else 22
    gap_v = 12 if is_dense else 16
    for text, ck in scene["lines"]:
        col = COLORS.get(ck, COLORS["W"])
        blines = wrap_px(d, text, bullet_f, 985)
        card_h = pad_v + len(blines) * line_h
        d.rounded_rectangle(
            [(80, y), (1135, y + card_h)],
            radius=14,
            fill=(16, 24, 42, 205),
            outline=(col[0], col[1], col[2], 95),
            width=2,
        )
        d.rounded_rectangle([(80, y), (92, y + card_h)], radius=4, fill=col)
        by = y + pad_v // 2
        for bl in blines:
            d.text((114, by), bl, font=bullet_f, fill=col)
            by += line_h
        y += card_h + gap_v

    # Subtle bottom-right host studio frame border (cat will be overlaid cleanly inside x=1220..1850, y=170..800)
    d.rounded_rectangle([(1212, 162), (1858, 808)], radius=24, fill=(10, 14, 24, 230), outline=(232, 184, 110, 175), width=3)
    d.text((1240, 820), "以太喵  ｜  實況解讀", font=fnt(24, False), fill=(195, 205, 222))

    # Clean factual source footer on left (above subtitle safe zone)
    d.text((84, 856), "資料查核｜Bloomberg Crypto (2026/10/13) × Strategy 官方投資人簡報 (2026/12/06)", font=fnt(24, False), fill=(138, 154, 182))

    # Bottom subtitle safe zone dark pill backing (y=915..1055)
    d.rectangle([(0, 895), (W, H)], fill=(5, 8, 16, 205))
    # Subtle chapter progress bar along very bottom edge
    prog = min(1.0, max(0.05, chapter_idx / max(1, total_chapters)))
    d.rectangle([(0, H - 8), (W, H)], fill=(30, 40, 58, 255))
    d.rectangle([(0, H - 8), (int(W * prog), H)], fill=(255, 212, 68, 255))

    im.convert("RGB").save(out_path, quality=93)


def make_interview_overlay_png(source_txt: str, chapter_txt: str, out_path: Path):
    """Transparent 1920x1080 overlay for real Saylor interview clips:
    - Top-left source badge
    - Top-right chapter badge
    - Sleek bottom dark gradient scrim covering Bloomberg's white ticker so white ZH + EN subs pop cleanly!
    """
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Bottom dark scrim (y=830..1080) smoothly covering Bloomberg's white lower-third bar
    for yy in range(815, H):
        t = min(1.0, (yy - 815) / 105.0)
        alpha = 255 if yy >= 920 else int(255 * (t ** 0.8))
        d.line([(0, yy), (W, yy)], fill=(5, 8, 16, alpha))

    # Top-left source attribution pill
    src_f = fnt(28, True)
    src_label = f"原片節錄  ｜  {source_txt}"
    sw = int(d.textlength(src_label, font=src_f))
    d.rounded_rectangle([(44, 34), (44 + sw + 52, 90)], radius=12, fill=(10, 14, 24, 215), outline=(255, 255, 255, 165), width=2)
    d.ellipse([(60, 53), (76, 69)], fill=(235, 52, 52, 255))
    d.text((86, 44), src_label, font=src_f, fill=(248, 250, 255, 255))

    # Top-right chapter pill
    ch_f = fnt(28, True)
    cw = int(d.textlength(chapter_txt, font=ch_f))
    d.rounded_rectangle([(W - cw - 92, 34), (W - 44, 90)], radius=12, fill=(10, 14, 24, 215), outline=(255, 214, 68, 175), width=2)
    d.text((W - cw - 68, 44), chapter_txt, font=ch_f, fill=(255, 214, 68, 255))

    im.save(out_path)


def make_brand_card(name: str, kicker: str, big_lines: list, sub: str, out_path: Path):
    im = make_editorial_bg()
    d = ImageDraw.Draw(im)
    d.rectangle([(28, 28), (W - 28, H - 28)], outline=(232, 184, 110, 220), width=4)
    d.text((104, 180), kicker, font=fnt(40, True), fill=(108, 224, 255))
    y = 266
    for txt, col, sz in big_lines:
        d.text((108, y + 4), txt, font=fnt(sz, True), fill=(0, 0, 0, 180))
        d.text((104, y), txt, font=fnt(sz, True), fill=col)
        y += int(sz * 1.32)
    d.rounded_rectangle([(106, y + 14), (440, y + 22)], radius=4, fill=(238, 192, 86))
    d.text((104, y + 58), sub, font=fnt(42, False), fill=(224, 232, 246))
    # Studio frame for cat on right
    d.rounded_rectangle([(1212, 162), (1858, 808)], radius=24, fill=(10, 14, 24, 230), outline=(232, 184, 110, 190), width=3)
    im.convert("RGB").save(out_path, quality=94)


def make_rounded_mask_png(size: int, radius: int, out_path: Path):
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([(0, 0), (size - 1, size - 1)], radius=radius, fill=255)
    m.save(out_path)


def render_brand_seg(name: str, seconds: float, music: Path, emo: str, card_path: Path, mask_path: Path) -> Path:
    out_mp4 = WORK / f"seg_{name}.mp4"
    if out_mp4.exists() and out_mp4.stat().st_size > 10000:
        return out_mp4
    vf = (
        f"[0:v]scale={W}:{H},fps={FPS},fade=t=in:st=0:d=0.45,fade=t=out:st={seconds - 0.55:.2f}:d=0.55[bg];"
        f"[2:v]crop=1080:1080:420:0,scale=630:630,fps={FPS},format=rgba[catrgb];"
        f"[3:v]scale=630:630,format=gray[catm];"
        f"[catrgb][catm]alphamerge[cat];"
        f"[bg][cat]overlay=1220:170:shortest=1,format=yuv420p[v]"
    )
    af = (
        f"atrim=0:{seconds},asetpts=PTS-STARTPTS,"
        f"afade=t=in:st=0:d=0.45,afade=t=out:st={seconds - 1.1:.2f}:d=1.1,"
        f"loudnorm=I=-15:TP=-1.5:LRA=7,aresample=48000"
    )
    run([
        "ffmpeg", "-y", "-v", "error",
        "-loop", "1", "-i", str(card_path),
        "-i", str(music),
        "-stream_loop", "-1", "-i", str(CAT_CLIPS[emo]),
        "-loop", "1", "-i", str(mask_path),
        "-filter_complex", vf,
        "-map", "[v]", "-map", "1:a", "-af", af,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-t", f"{seconds:.3f}", str(out_mp4),
    ])
    return out_mp4


def render_narration_seg(scene: dict, idx: int, total: int, mask_path: Path) -> tuple[Path, float]:
    sid = scene["id"]
    out_mp4 = WORK / f"seg_{sid}.mp4"
    aud_norm = WORK / f"tts_{sid}_norm.m4a"
    bjson = WORK / f"tts_{sid}.json"
    dur = probe_dur(aud_norm)
    if out_mp4.exists() and out_mp4.stat().st_size > 20000:
        return out_mp4, dur

    card_path = WORK / f"card_{sid}.jpg"
    make_narration_card(scene, card_path, idx, total)
    ass_path = WORK / f"sub_{sid}.ass"
    events = build_verbatim_events(scene["text"], dur, bjson, max_chars=24, style="Sub")
    write_ass_16x9(ass_path, events)

    # Cat clip cleanly cropped around center cat (420..1500 = 1080x1080) with rounded corners, ZERO keying!
    vf = (
        f"[0:v]scale={W}:{H},fps={FPS}[bg];"
        f"[2:v]crop=1080:1080:420:0,scale=630:630,fps={FPS},format=rgba[catrgb];"
        f"[3:v]scale=630:630,format=gray[catm];"
        f"[catrgb][catm]alphamerge[cat];"
        f"[bg][cat]overlay=1220:170:shortest=1,ass={ass_path},format=yuv420p[v]"
    )
    run([
        "ffmpeg", "-y", "-v", "error",
        "-loop", "1", "-i", str(card_path),
        "-i", str(aud_norm),
        "-stream_loop", "-1", "-i", str(CAT_CLIPS[scene["emo"]]),
        "-loop", "1", "-i", str(mask_path),
        "-filter_complex", vf,
        "-map", "[v]", "-map", "1:a",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-t", f"{dur:.3f}", str(out_mp4),
    ])
    return out_mp4, dur


def render_interview_seg(scene: dict) -> tuple[Path, float]:
    sid = scene["id"]
    out_mp4 = WORK / f"seg_{sid}.mp4"
    dur = scene["end"] - scene["start"]
    if out_mp4.exists() and out_mp4.stat().st_size > 20000:
        return out_mp4, dur

    ov_path = WORK / f"ov_{sid}.png"
    make_interview_overlay_png(scene["source"], scene["chapter"], ov_path)
    ass_path = WORK / f"sub_{sid}.ass"
    events = []
    for a, b, zh, en in scene["subs"]:
        events.append((a, b, "SubOrig", zh, 10))
        events.append((a, b, "SubEn", en, 9))
    write_ass_16x9(ass_path, events)

    # Full-frame 1080p Saylor interview (NO 以太喵!), normalized to exact -15 LUFS to match narration!
    vf = f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}[vid];[vid][1:v]overlay=0:0,ass={ass_path},format=yuv420p[v]"
    af = "loudnorm=I=-15:TP=-1.5:LRA=7,aresample=48000"
    run([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{scene['start']:.3f}", "-t", f"{dur:.3f}", "-i", str(SRC_INTERVIEW),
        "-loop", "1", "-i", str(ov_path),
        "-filter_complex", vf,
        "-map", "[v]", "-map", "0:a", "-af", af,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-t", f"{dur:.3f}", str(out_mp4),
    ])
    return out_mp4, dur


# ==============================================================================
# COMPANION 9:16 VERTICAL SHORTS (1080x1920)
# ==============================================================================
def make_shorts_narration_card(seg: dict, out_path: Path):
    SW, SH = 1080, 1920
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    bg = np.zeros((SH, SW, 3), dtype=np.float32)
    bg[:, :, 0] = 8 + 10 * (yy / SH)
    bg[:, :, 1] = 12 + 12 * (yy / SH)
    bg[:, :, 2] = 24 + 20 * (1.0 - yy / SH)
    im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(im)

    # Top brand + crimson kicker pill
    d.text((64, 86), "幣圈報報  ｜  名人訪談 · 喵解讀", font=fnt(34, True), fill=(238, 198, 118))
    kf = fnt(42, True)
    kw = int(d.textlength(seg["kicker"], font=kf))
    d.rounded_rectangle([(64, 152), (64 + kw + 56, 224)], radius=14, fill=(214, 42, 52))
    d.text((92, 162), seg["kicker"], font=kf, fill=(255, 255, 255))

    # Big headline
    hf = fnt(74, True)
    hlines = wrap_px(d, seg["headline"], hf, 950)
    y = 256
    for i, hl in enumerate(hlines):
        col = (255, 214, 68) if i == len(hlines) - 1 else (248, 250, 255)
        d.text((64, y), hl, font=hf, fill=col)
        y += 96

    # Bullets
    y += 18
    bf = fnt(38, True)
    for btxt, ck in seg["bullets"]:
        col = COLORS.get(ck, COLORS["W"])
        d.rounded_rectangle([(64, y), (1016, y + 76)], radius=14, fill=(18, 28, 48, 220), outline=(col[0], col[1], col[2], 120), width=2)
        d.text((90, y + 15), btxt, font=bf, fill=col)
        y += 92

    # Cat studio frame (x=250..830, y=748..1328) leaving room for the yellow subtitle pill beneath it
    d.rounded_rectangle([(242, 740), (838, 1336)], radius=28, fill=(10, 14, 24, 235), outline=(232, 184, 110, 190), width=4)
    # Subtle dark panel behind the raised yellow commentary subtitle pill (safe zone y~1360..1510)
    d.rounded_rectangle([(40, 1356), (1040, 1512)], radius=30, fill=(5, 8, 16, 150))
    im.convert("RGB").save(out_path, quality=93)


SH_IV_Y, SH_IV_H = 656, 608


def make_shorts_interview_overlay(source_txt: str, out_path: Path):
    SW, SH = 1080, 1920
    im = Image.new("RGBA", (SW, SH), (6, 9, 18, 255))
    d = ImageDraw.Draw(im)
    # Transparent window for the full-width 16:9 broadcast frame (1080x608, y=656..1264)
    d.rectangle([(0, SH_IV_Y), (SW, SH_IV_Y + SH_IV_H)], fill=(0, 0, 0, 0))
    # Crisp frame border
    d.rectangle([(0, SH_IV_Y - 4), (SW - 1, SH_IV_Y + SH_IV_H + 3)], outline=(232, 184, 110, 200), width=4)
    # Top dark headline context
    d.rounded_rectangle([(56, 150), (760, 216)], radius=14, fill=(10, 14, 24, 230), outline=(255, 255, 255, 175), width=2)
    d.ellipse([(76, 174), (94, 192)], fill=(235, 52, 52, 255))
    d.text((108, 164), f"原片直擊 ｜ {source_txt}", font=fnt(30, True), fill=(255, 255, 255))
    d.text((58, 250), "麥可・塞勒親口承認賣出數千顆比特幣", font=fnt(52, True), fill=(255, 214, 68))
    d.text((58, 330), "名人訪談 · 喵解讀", font=fnt(36, True), fill=(200, 210, 228))
    # Clean dark bottom subtitle bar directly beneath the 16:9 frame (Bloomberg ticker stays fully inside the frame)
    d.rectangle([(0, SH_IV_Y + SH_IV_H + 4), (SW, SH_IV_Y + SH_IV_H + 250)], fill=(4, 6, 12, 255))
    d.line([(0, SH_IV_Y + SH_IV_H + 250), (SW, SH_IV_Y + SH_IV_H + 250)], fill=(232, 184, 110, 120), width=3)
    im.save(out_path)


def render_shorts(mask_path: Path) -> tuple[Path, float]:
    segs = []
    tot = 0.0
    for seg in SHORTS_SEGMENTS:
        sid = seg["id"]
        out_s = WORK / f"sh_{sid}.mp4"
        if seg["kind"] == "I":
            dur = seg["end"] - seg["start"]
            if not (out_s.exists() and out_s.stat().st_size > 15000):
                ov = WORK / f"sh_ov_{sid}.png"
                make_shorts_interview_overlay(seg["source"], ov)
                ass = WORK / f"sh_sub_{sid}.ass"
                ev = []
                for a, b, zh, en in seg["subs"]:
                    ev.append((a, b, "SubW", "{\\an5\\pos(540,1348)}" + zh, 10))
                    ev.append((a, b, "SubEnS", "{\\an5\\pos(540,1432)}" + en, 9))
                write_ass_9x16(ass, ev)
                # Full 16:9 broadcast frame: entire 1920x1080 source scaled to 1080x608 (ZERO left/right crop)
                vf = (
                    f"[0:v]scale=1080:608,setsar=1[fg];"
                    f"[1:v]format=rgba[ov];"
                    f"[ov][fg]overlay=0:{SH_IV_Y}[comp];"
                    f"[comp]ass={ass},fps={FPS},format=yuv420p[v]"
                )
                run([
                    "ffmpeg", "-y", "-v", "error",
                    "-ss", f"{seg['start']:.3f}", "-t", f"{dur:.3f}", "-i", str(SRC_INTERVIEW),
                    "-loop", "1", "-i", str(ov),
                    "-filter_complex", vf,
                    "-map", "[v]", "-map", "0:a", "-af", "loudnorm=I=-15:TP=-1.5:LRA=7,aresample=48000",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                    "-t", f"{dur:.3f}", str(out_s),
                ])
            segs.append(out_s)
            tot += dur
        else:
            aud = WORK / f"tts_{sid}_norm.m4a"
            bjson = WORK / f"tts_{sid}.json"
            dur = probe_dur(aud)
            if not (out_s.exists() and out_s.stat().st_size > 15000):
                card = WORK / f"sh_card_{sid}.jpg"
                make_shorts_narration_card(seg, card)
                ass = WORK / f"sh_sub_{sid}.ass"
                ev = build_verbatim_events(seg["text"], dur, bjson, max_chars=15, style="SubY")
                ev = [(a, b, st, "{\\an5\\pos(540,1434)}" + tx, ly) for a, b, st, tx, ly in ev]
                write_ass_9x16(ass, ev)
                vf = (
                    f"[0:v]scale=1080:1920,fps={FPS}[bg];"
                    f"[2:v]crop=1080:1080:420:0,scale=580:580,fps={FPS},format=rgba[catrgb];"
                    f"[3:v]scale=580:580,format=gray[catm];"
                    f"[catrgb][catm]alphamerge[cat];"
                    f"[bg][cat]overlay=250:748:shortest=1,ass={ass},format=yuv420p[v]"
                )
                run([
                    "ffmpeg", "-y", "-v", "error",
                    "-loop", "1", "-i", str(card),
                    "-i", str(aud),
                    "-stream_loop", "-1", "-i", str(CAT_CLIPS[seg["emo"]]),
                    "-loop", "1", "-i", str(mask_path),
                    "-filter_complex", vf,
                    "-map", "[v]", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                    "-t", f"{dur:.3f}", str(out_s),
                ])
            segs.append(out_s)
            tot += dur

    concat_list = WORK / "shorts_concat.txt"
    concat_list.write_text("".join(f"file '{p}'\n" for p in segs), encoding="utf-8")
    out_shorts = OUT / "saylor_v2_shorts.mp4"
    run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", str(out_shorts),
    ])
    return out_shorts, probe_dur(out_shorts)


async def generate_all_tts():
    tasks = []
    for s in SCENES:
        if s["kind"] == "N":
            tasks.append((s["id"], s["text"]))
    for s in SHORTS_SEGMENTS:
        if s["kind"] == "N":
            tasks.append((s["id"], s["text"]))
    for sid, txt in tasks:
        raw = WORK / f"tts_{sid}_raw.mp3"
        bjson = WORK / f"tts_{sid}.json"
        norm = WORK / f"tts_{sid}_norm.m4a"
        await synth_tts_one(txt, raw, bjson)
        normalize_audio(raw, norm)
        print(f"  [TTS] {sid}: {probe_dur(norm):.2f}s ({len(txt)} chars)")


def fmt_ch_ts(sec: float) -> str:
    m = int(sec // 60)
    s = int(sec % 60)
    return f"{m:02d}:{s:02d}"


def build_all(test_only: bool = False):
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    ASSETS_ARCHIVE.mkdir(parents=True, exist_ok=True)
    check_banned()

    mask_path = WORK / "cat_round_mask.png"
    make_rounded_mask_png(660, 28, mask_path)

    print("=== Step A: Synthesize & Loudness-Normalize zh-TW TTS (1.2x) ===")
    asyncio.run(generate_all_tts())

    print("=== Step B: Render Official Fixed Intro & Fixed Outro ===")
    intro_card = WORK / "brand_intro_card.jpg"
    outro_card = WORK / "brand_outro_card.jpg"
    make_brand_card(
        "intro",
        "幣圈報報  ·  MEOW WOOF CRYPTO",
        [("名人訪談", (248, 250, 255), 126), ("喵解讀", (255, 212, 68), 126)],
        "一場訪談，帶你看懂加密與總經真相",
        intro_card,
    )
    make_brand_card(
        "outro",
        "幣圈報報  ·  名人訪談 · 喵解讀",
        [("感謝收看", (248, 250, 255), 112), ("請訂閱、按讚、分享", (255, 212, 68), 94)],
        "開啟小鈴鐺，下一場深度訪談見",
        outro_card,
    )
    intro_mp4 = render_brand_seg("intro", 5.0, REPO / "info.mp3", "explain", intro_card, mask_path)
    outro_mp4 = render_brand_seg("outro", 12.0, REPO / "outro.mp3", "emphasize", outro_card, mask_path)

    if test_only:
        print("=== TEST MODE: Rendering sample commentary + sample interview clip ===")
        s_n01, _ = render_narration_seg(SCENES[1], 1, 5, mask_path)
        s_i01, _ = render_interview_seg(SCENES[2])
        # Extract frames for visual Stage-2 modular gate
        for label, mp4, ts in [("intro", intro_mp4, 2.5), ("n01", s_n01, 4.0), ("i01", s_i01, 4.5), ("outro", outro_mp4, 5.0)]:
            run(["ffmpeg", "-y", "-v", "error", "-ss", str(ts), "-i", str(mp4), "-frames:v", "1", str(WORK / f"test_{label}.jpg")])
        run([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(WORK / "test_intro.jpg"), "-i", str(WORK / "test_n01.jpg"),
            "-i", str(WORK / "test_i01.jpg"), "-i", str(WORK / "test_outro.jpg"),
            "-filter_complex", "[0:v][1:v]hstack=inputs=2[top];[2:v][3:v]hstack=inputs=2[bot];[top][bot]vstack=inputs=2,scale=1600:-1",
            str(OUT / "qa_stage2_test.jpg"),
        ])
        print("[OK] Stage 2 modular QA image saved:", OUT / "qa_stage2_test.jpg")
        return

    print("=== Step C: Render All Main 16:9 Segments ===")
    seg_files = []
    timeline = []
    t_cur = 0.0
    chapters = []
    total_scenes = len(SCENES)

    for idx, s in enumerate(SCENES):
        if s["kind"] == "N":
            mp4, dur = render_narration_seg(s, idx + 1, total_scenes, mask_path)
        else:
            mp4, dur = render_interview_seg(s)

        if s["id"] == "cold_open":
            chapters.append((0.0, "開場直擊"))
            seg_files.append(mp4)
            timeline.append({"id": s["id"], "kind": s["kind"], "start": round(t_cur, 2), "dur": round(dur, 2)})
            t_cur += dur
            # Insert official Fixed Branded Intro immediately after Cold Open
            seg_files.append(intro_mp4)
            timeline.append({"id": "fixed_intro", "kind": "BRAND", "start": round(t_cur, 2), "dur": 5.0})
            t_cur += 5.0
        else:
            if not chapters or chapters[-1][1] != s["chapter"]:
                chapters.append((t_cur, s["chapter"]))
            seg_files.append(mp4)
            timeline.append({"id": s["id"], "kind": s["kind"], "start": round(t_cur, 2), "dur": round(dur, 2)})
            t_cur += dur
        print(f"  [SEG] {s['id']} ({s['kind']}): {dur:.2f}s  @ {fmt_ch_ts(t_cur - dur)}")

    # Append official Fixed Branded Outro
    seg_files.append(outro_mp4)
    timeline.append({"id": "fixed_outro", "kind": "BRAND", "start": round(t_cur, 2), "dur": 12.0})
    t_cur += 12.0

    print("=== Step D: Stitch Full Main 16:9 MP4 ===")
    concat_txt = WORK / "main_concat.txt"
    concat_txt.write_text("".join(f"file '{p}'\n" for p in seg_files), encoding="utf-8")
    main_mp4 = OUT / "saylor_v2_main.mp4"
    run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", str(main_mp4),
    ])
    main_dur = probe_dur(main_mp4)
    main_mb = main_mp4.stat().st_size / (1024 * 1024)
    print(f"[OK] Main MP4: {main_mp4} ({main_dur:.1f}s / {main_mb:.1f} MiB)")
    assert main_mb <= 480.0, f"Main MP4 exceeded 480 MiB: {main_mb:.1f}"

    print("=== Step E: Render Companion 9:16 Vertical Shorts ===")
    shorts_mp4, shorts_dur = render_shorts(mask_path)
    shorts_mb = shorts_mp4.stat().st_size / (1024 * 1024)
    print(f"[OK] Shorts MP4: {shorts_mp4} ({shorts_dur:.1f}s / {shorts_mb:.1f} MiB)")

    print("=== Step F: Build ~85s Multi-Segment Review Reel ===")
    # Sample Cold Open (8s) + Fixed Intro (5s) + n01 tail + i01 (13.2s) + n02 head (8s) + i05 (12.1s) + n08 key numbers (12s) + i06 (7.6s) + n12 stance (10s) + Fixed Outro (8s)
    reel_parts = []
    def cut_part(src: Path, ss: float, dur_s: float, tag: str):
        p = WORK / f"reel_{tag}.mp4"
        run([
            "ffmpeg", "-y", "-v", "error", "-ss", f"{ss:.2f}", "-t", f"{dur_s:.2f}", "-i", str(src),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(p),
        ])
        reel_parts.append(p)

    cut_part(WORK / "seg_cold_open.mp4", 0.0, 8.0, "01_cold")
    cut_part(intro_mp4, 0.0, 5.0, "02_intro")
    cut_part(WORK / "seg_n01.mp4", max(0.0, probe_dur(WORK / "seg_n01.mp4") - 6.0), 6.0, "03_n01")
    cut_part(WORK / "seg_i01.mp4", 0.0, 13.2, "04_i01")
    cut_part(WORK / "seg_n02.mp4", 0.0, 8.0, "05_n02")
    cut_part(WORK / "seg_i05.mp4", 0.0, 12.1, "06_i05")
    cut_part(WORK / "seg_n08.mp4", 12.0, 12.0, "07_n08")
    cut_part(WORK / "seg_i06.mp4", 0.0, 7.6, "08_i06")
    cut_part(WORK / "seg_n12.mp4", 0.0, 9.0, "09_n12")
    cut_part(outro_mp4, 0.0, 7.0, "10_outro")

    reel_list = WORK / "reel_concat.txt"
    reel_list.write_text("".join(f"file '{p}'\n" for p in reel_parts), encoding="utf-8")
    reel_mp4 = OUT / "saylor_v2_review_reel.mp4"
    run([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(reel_list),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(reel_mp4),
    ])
    print(f"[OK] Review Reel: {reel_mp4} ({probe_dur(reel_mp4):.1f}s)")

    print("=== Step G: Generate Visual QA Contact Sheets ===")
    # 12 targeted frames spanning Cold Open, Fixed Intro, 4 real Saylor clips (white subs, NO cat), 5 以太喵 scenes (yellow subs), Fixed Outro
    tl_map = {item["id"]: item for item in timeline}
    target_ids = ["cold_open", "fixed_intro", "n01", "i01", "n04", "i03", "n06", "i05", "n08", "i06", "n12", "fixed_outro"]
    mf_paths = []
    for k, tid in enumerate(target_ids):
        it = tl_map[tid]
        ts = it["start"] + min(it["dur"] * 0.5, max(1.5, it["dur"] * 0.45))
        fp = WORK / f"qa_m_{k:02d}.jpg"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(main_mp4), "-frames:v", "1", str(fp)])
        mf_paths.append(fp)
    cmd_m = ["ffmpeg", "-y", "-v", "error"]
    for fp in mf_paths:
        cmd_m += ["-i", str(fp)]
    cmd_m += [
        "-filter_complex",
        "[0:v][1:v][2:v][3:v]hstack=inputs=4[r0];[4:v][5:v][6:v][7:v]hstack=inputs=4[r1];[8:v][9:v][10:v][11:v]hstack=inputs=4[r2];[r0][r1][r2]vstack=inputs=3,scale=1920:-1",
        str(OUT / "qa_main_sheet.jpg"),
    ]
    run(cmd_m)

    # 6 frames across Shorts 9:16, including the 2nd Saylor clip (~0:26-0:32) to verify zero cropped text
    sf_paths = []
    clip2_ts = sum((g["end"] - g["start"]) if g["kind"] == "I" else probe_dur(WORK / f"tts_{g['id']}_norm.m4a") for g in SHORTS_SEGMENTS[:2]) + 2.5
    for k, ts in enumerate([shorts_dur * 0.08, 26.0, clip2_ts, shorts_dur * 0.52, shorts_dur * 0.80, shorts_dur * 0.93]):
        ts = max(0.3, min(shorts_dur - 0.5, ts))
        fp = WORK / f"qa_s_{k:02d}.jpg"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(shorts_mp4), "-frames:v", "1", str(fp)])
        sf_paths.append(fp)
    cmd_s = ["ffmpeg", "-y", "-v", "error"]
    for fp in sf_paths:
        cmd_s += ["-i", str(fp)]
    cmd_s += [
        "-filter_complex", "hstack=inputs=6,scale=2160:-1",
        str(OUT / "qa_shorts_strip.jpg"),
    ]
    run(cmd_s)

    print("=== Step H: Write YouTube Upload Metadata JSON ===")
    ch_lines = "\n".join(f"{fmt_ch_ts(t)} {name}" for t, name in chapters)
    main_title = "破戒賣出數千顆比特幣？麥可・塞勒親口改口「必要時會賣」：Strategy 85.3 萬顆 BTC 是印鈔機還是高風險？｜名人訪談 · 喵解讀"
    shorts_title = "喊了6年永不賣幣，塞勒竟然親口改口賣出數千顆比特幣？｜名人訪談 · 喵解讀 #Shorts"
    main_desc = f"""喊了六年「永遠不要賣掉比特幣」的麥可・塞勒（Michael Saylor），在 2026 年 10 月 13 日 Bloomberg Crypto 獨家專訪中，親口證實 Strategy 今年夏天先賣出 32 顆「給市場打預防針」，接著又賣出數千顆比特幣！

本集《名人訪談 · 喵解讀》直擊 8 段 Bloomberg 專訪原音，並對照 Strategy 2026 年 12 月 6 日官方投資人簡報的真實財報數字（853,000 顆 BTC、186.5 億美元優先債務與特別股、每年 13.4 億美元利息與股息支出、mNAV 壓縮至 1.03x），用最白話的方式帶你看懂：
✅ 為什麼塞勒把公司重新定義為「結構化金融公司」？
✅ AI 搶走資金，比特幣「機器人無法量產」的邏輯哪裡對、哪裡要注意 2026 總經（聯準會主席華許上任後的高利率現實）？
✅ 號稱「10% 免稅銀行帳戶」的數位信用特別股（STRK / STRF / STRC），跟真正定存差在哪？
✅ 對台灣一般投資人來說，比特幣現貨、MSTR 普通股、特別股該怎麼看？

📌 章節時間軸：
{ch_lines}

📚 資料來源與查核：
・Bloomberg Crypto Exclusive Interview with Michael Saylor (2026/10/13, DC Fintech Week / World Bank)
・Strategy Official MSTR Investor Briefing (As of December 6, 2026 / Form 8-K dated Dec 7, 2026)

🔗 幣圈報報常用交易所開戶連結（支持頻道繼續做深度內容）：
・台灣合規台幣出入金 MAX 交易所（推薦碼 31497255）：https://max.maicoin.com/signup?r=31497255
・全球主流 OKX 交易所（推薦碼 56XJG5YH）：https://www.okx.com/join/56XJG5YH

⚠️ 免責聲明：本影片為公開訪談解讀與財報數據整理，純屬資訊與觀點分享，不構成任何投資建議。加密貨幣與相關美股波動劇烈，投資前請務必獨立研究並評估自身風險承受度。

#麥可塞勒 #MichaelSaylor #Strategy #MSTR #比特幣 #Bitcoin #名人訪談喵解讀 #幣圈報報 #加密貨幣 #總體經濟"""

    shorts_desc = """喊了六年「永遠不要賣比特幣」的麥可・塞勒，竟然在 Bloomberg 專訪親口承認賣出數千顆比特幣？背後 85.3 萬顆 BTC 與每年 13.4 億美元配息壓力一次看懂！

👉 點擊下方「關聯影片」看完整《名人訪談 · 喵解讀》深度解析！

🔗 交易所推薦連結：
・MAX 交易所（推薦碼 31497255）：https://max.maicoin.com/signup?r=31497255
・OKX 交易所（推薦碼 56XJG5YH）：https://www.okx.com/join/56XJG5YH

#MichaelSaylor #Strategy #MSTR #比特幣 #幣圈報報 #Shorts"""

    # Double-check metadata against banned words!
    meta_blob = main_title + main_desc + shorts_title + shorts_desc
    for bw in BANNED_WORDS:
        if bw.lower() in meta_blob.lower():
            raise ValueError(f"BANNED WORD '{bw}' found in metadata!")

    meta = {
        "series": "名人訪談 · 喵解讀",
        "playlist": "名人訪談 · 喵解讀",
        "main": {
            "file": str(main_mp4),
            "thumbnail": str(OUT / "thumbnail.jpg"),
            "title": main_title,
            "description": main_desc,
            "tags": [
                "麥可塞勒", "Michael Saylor", "Strategy", "MSTR", "MicroStrategy",
                "比特幣", "Bitcoin", "數位信用", "特別股", "mNAV",
                "名人訪談", "喵解讀", "幣圈報報", "以太喵", "加密貨幣", "華許", "聯準會"
            ],
            "duration_sec": round(main_dur, 2),
            "size_mib": round(main_mb, 2),
            "privacy": "unlisted",
        },
        "shorts": {
            "file": str(shorts_mp4),
            "title": shorts_title,
            "description": shorts_desc,
            "tags": ["Michael Saylor", "Strategy", "MSTR", "比特幣", "幣圈報報", "Shorts"],
            "duration_sec": round(shorts_dur, 2),
            "size_mib": round(shorts_mb, 2),
            "privacy": "unlisted",
        },
        "review_reel": str(reel_mp4),
        "sources": [
            {"title": "Michael Saylor on Bloomberg Crypto (10/13/2026)", "youtube_id": "_524Bq_ew5k", "channel": "Strategy"},
            {"title": "Strategy MSTR Investor Briefing (As of Dec 6, 2026)", "url": "https://assets.contentstack.io/v3/assets/bltf8d808d9b8cebd37/blt36fbde4f9ee6bd70/6b1634a880e5414d9047dfdc/MSTR_Investor_Briefing_As_of_2026-12-06.pdf"},
        ],
        "timeline": timeline,
    }
    (OUT / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    # Archive reusable metadata + thumbnail to assets/celebrity_saylor_v2/
    (ASSETS_ARCHIVE / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    run(["cp", str(OUT / "thumbnail.jpg"), str(ASSETS_ARCHIVE / "thumbnail.jpg")])
    assert_no_forbidden_chaijie()
    print("[DONE] All artifacts built and verified!")


def assert_no_forbidden_chaijie():
    """Hard assertion: the forbidden word must not appear in ANY rendered text artifact."""
    bad = "拆" + "解"
    checked = 0
    for fp in sorted(WORK.glob("*")) + sorted(OUT.glob("*")):
        if fp.is_file() and fp.suffix.lower() in {".ass", ".srt", ".json", ".txt", ".vtt"}:
            txt = fp.read_text(encoding="utf-8", errors="ignore")
            assert bad not in txt, f"Forbidden word found in {fp}"
            checked += 1
    for s_ in SCENES + SHORTS_SEGMENTS:
        blob = json.dumps(s_, ensure_ascii=False)
        assert bad not in blob, f"Forbidden word found in scene {s_['id']}"
    print(f"[OK] Hard assertion passed: forbidden word absent from {checked} rendered text/subtitle/metadata files")


if __name__ == "__main__":
    test_flag = "--test" in sys.argv
    build_all(test_only=test_flag)
