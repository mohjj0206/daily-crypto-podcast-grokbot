#!/usr/bin/env python3
"""Flagship Evergreen 33-36 min Documentary Script for 《加密貨幣深入介紹：XRP 瑞波幣》.

Dual-host: 以太喵 (zh-TW-HsiaoChenNeural) × 比特汪 (zh-TW-YunJheNeural)
Strict Rules:
- ZERO EP0x / EP3 numbering anywhere
- ZERO 老莫 / Laomo anywhere
- ZERO meta words (鉤子, hook, 先講結論, 注意聽, 聽到了嗎, 回顧一下)
- ZERO zh-CN voices
- ZERO duplicate B-roll assets across the entire episode
- ZERO back-to-back identical Canvas templates
- Every fact verified against primary sources (XRPL.org, Ripple, SEC LR-26369, SDNY filings)
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

VOICES = {
    "meow": "zh-TW-HsiaoChenNeural",
    "woof": "zh-TW-YunJheNeural",
}
TTS_RATE = "+8%"

EPISODE_META = {
    "playlist": "加密貨幣深入介紹",
    "title": "XRP 瑞波幣深度解析：銀行救星還是爭議神話？從三秒跨境結算、550億鎖倉機制到四年SEC官司終結全看懂！｜加密貨幣深入介紹",
    "shorts_title": "打完四年SEC世紀官司！為什麼銀行愛用Ripple、散戶卻吵翻天？36秒看懂XRP最大矛盾！｜加密貨幣深入介紹 #Shorts",
    "tags": [
        "XRP", "瑞波幣", "Ripple", "XRPL", "RLUSD", "跨境支付", "SWIFT",
        "SEC官司", "加密貨幣深入介紹", "加密貨幣", "區塊鏈", "幣圈報報",
        "以太喵", "比特汪", "穩定幣", "託管鎖倉", "Escrow", "區塊鏈科普"
    ],
}

# 23 completely unique documentary B-roll clips (each used AT MOST ONCE in the entire Main video)
BROLL_PATHS = {
    "broll_crossborder": "assets/crypto_deep_dive_xrp/broll/xrp_broll_crossborder.mp4",
    "broll_courthouse": "assets/crypto_deep_dive_xrp/broll/xrp_broll_courthouse.mp4",
    "broll_bank_vault": "assets/crypto_deep_dive_xrp/broll/xrp_broll_bank_vault.mp4",
    "broll_stablecoin_terminal": "assets/crypto_deep_dive_xrp/broll/xrp_broll_stablecoin_terminal.mp4",
    "broll_asic_miner": "assets/scene_library/videos/asic_miner.mp4",
    "broll_fed_dallas": "assets/scene_library/videos/federal_reserve_dallas.mp4",
    "broll_manhattan": "assets/scene_library/videos/manhattan_aerial.mp4",
    "broll_nyse_columns": "assets/scene_library/videos/nyse_columns.mp4",
    "broll_phone_trading": "assets/scene_library/videos/phone_trading_btc.mp4",
    "broll_server_room": "assets/scene_library/videos/server_room.mp4",
    "broll_ticker_board": "assets/scene_library/videos/ticker_board.mp4",
    "broll_trading_heatmap": "assets/scene_library/videos/trading_screens_heatmap.mp4",
    "broll_capitol": "assets/scene_library/videos/us_capitol_dome.mp4",
    "broll_wallstreet_street": "assets/scene_library/videos/wall_street_nyse_street.mp4",
    "broll_wallstreet_sign": "assets/scene_library/videos/wall_street_sign.mp4",
    "broll_dc_timelapse": "assets/scene_library/videos/washington_dc_timelapse.mp4",
    "broll_white_house": "assets/scene_library/videos/white_house.mp4",
    "broll_3d_shatter": "assets/broll_3d/broll1_shatter.mp4",
    "broll_3d_wallstreet": "assets/broll_3d/broll2_wallstreet.mp4",
    "broll_3d_vault": "assets/broll_3d/broll3_vault.mp4",
    "broll_3d_bull_bear": "assets/broll_3d/metaphor_bull_vs_bear.mp4",
    "broll_3d_l2_train": "assets/broll_3d/metaphor_l2_train.mp4",
    "broll_3d_nokia_eth": "assets/broll_3d/metaphor_nokia_vs_eth.mp4",
}

CHAPTERS = [
    {"id": "ch1", "num": "01", "title": "沒有挖礦的比特幣？2012 起源與創辦人密碼", "sub": "從「無挖礦支付帳本」論壇貼文到 OpenCoin 誕生"},
    {"id": "ch2", "num": "02", "title": "三秒結算的秘密：XRPL 底層架構與 UNL 共識", "sub": "不靠算力軍備競賽，如何靠投票機制達成最終確認"},
    {"id": "ch3", "num": "03", "title": "1000 億顆供應謎團：託管鎖倉與解鎖真相", "sub": "固定上限、550 億鏈上鎖倉與每月 10 億解鎖的水庫邏輯"},
    {"id": "ch4", "num": "04", "title": "瑞波公司怎麼賺錢？跨境流動性與 RLUSD 穩定幣", "sub": "拆解銀行痛點、ODL 橋接機制與合規美元穩定幣布局"},
    {"id": "ch5", "num": "05", "title": "幣圈世紀大審判：2020 到 2025 SEC 官司全紀錄", "sub": "從 13 億美元起訴、關鍵判決到 2025 年 8 月正式落幕"},
    {"id": "ch6", "num": "06", "title": "去中心化還是銀行私有鏈？治理與籌碼的兩面刃", "sub": "區分「網路驗證權」與「代幣持有集中度」的誠實檢驗"},
    {"id": "ch7", "num": "07", "title": "四路強敵環伺！SWIFT、穩定幣與 XRPL 生態反擊", "sub": "原生 AMM、RLUSD 與 2025 EVM 側鏈能守住護城河嗎？"},
    {"id": "ch8", "num": "08", "title": "穿越牛熊的思考框架：看懂 XRP 的五個核心問題", "sub": "把「公司成功」與「代幣價值捕獲」分開看的長青視角"},
]

# Each beat:
#   id, chapter, speaker ("meow"|"woof"), emotion, visual_kind ("studio"|"broll"|"canvas"),
#   visual_ref (broll key or canvas scene name), visual_params (dict for canvas/broll overlay), text
MAIN_BEATS: list[dict[str, Any]] = [
    # ======================== COLD OPEN (before Fixed Intro) ========================
    {
        "id": "co_01", "chapter": "cold_open", "speaker": "meow", "emotion": "shocked",
        "visual_kind": "canvas", "visual_ref": "xrp_cold_open_paradox",
        "visual_params": {
            "kicker": "加密貨幣深入介紹 ｜ 旗艦深度紀錄片",
            "headline": "銀行最愛，散戶最吵的幣圈異類",
            "stats": [
                {"val": "3–5 秒", "label": "XRPL 帳本結算速度（單位：秒／單筆交易）"},
                {"val": "1,000 億顆", "label": "XRP 創世固定總供應上限（2012 年起零增發）"},
                {"val": "4.5 年", "label": "美國 SEC 訴瑞波世紀官司（2020/12–2025/08）"},
            ],
        },
        "text": "在加密貨幣的世界裡，有一個幣種長得跟所有人都格格不入。它沒有礦機、不能質押生息，被很多極客嫌棄太像傳統金融；但同時，它卻常年穩居全球加密市值前段班，連華爾街銀行高管都願意坐下來談合作，甚至還跟美國證管會打了整整四年半的世紀官司。",
    },
    {
        "id": "co_02", "chapter": "cold_open", "speaker": "woof", "emotion": "banter",
        "visual_kind": "studio", "visual_ref": "studio_dog_shocked_cat_smirk",
        "visual_params": {"badge": "比特汪 × 以太喵", "lower": "XRP 瑞波幣：為什麼它能活過四輪牛熊？"},
        "text": "沒錯，我們今天要深度剖析的主角，就是全幣圈爭議最大、信仰者跟反對者都一樣激動的瑞波幣 XRP！它到底是準備翻轉全球銀行跨境匯款的金融基礎設施，還是只靠故事撐起來的籌碼遊戲？接下來的三十多分鐘，我們把技術、籌碼、商業模式跟官司真相一次講透！",
    },

    # ======================== CHAPTER 1: ORIGIN (2011-2012) ========================
    {
        "id": "c1_01", "chapter": "ch1", "speaker": "meow", "emotion": "explain",
        "visual_kind": "studio", "visual_ref": "studio_cat_talk_dog_listen",
        "visual_params": {"badge": "CHAPTER 01", "lower": "2011 年的關鍵疑問：沒有挖礦也能做比特幣嗎？"},
        "text": "要真正看懂 XRP，千萬不能從交易所的 K 線開始看，我們得把時間倒轉回二零一一年。那一年，比特幣剛誕生兩年多，多數人連區塊鏈三個字都沒聽過，但在舊金山卻有三位工程師每天都在研究比特幣的白皮書，越看越覺得興奮，但也越看越覺得哪裡怪怪的。",
    },
    {
        "id": "c1_02", "chapter": "ch1", "speaker": "woof", "emotion": "serious",
        "visual_kind": "broll", "visual_ref": "broll_asic_miner",
        "visual_params": {"tag": "歷史背景 ｜ 2011 年早期算力與能耗難題", "caption": "工作量證明（PoW）安全強大，但每筆跨境小額支付等十分鐘太慢"},
        "text": "這三位工程師分別是大衛史瓦茲、傑德麥卡勒布，還有亞瑟布里托。他們發現比特幣用工作量證明來防範雙重支付非常天才，可是有一個致命取捨：為了安全，全網必須消耗龐大電力去搶算力，而且平均十分鐘才出一個區塊。如果拿來當數位黃金很棒，但想拿來做全球日常與銀行即時結算，速度跟能耗都會變成瓶頸。",
    },
    {
        "id": "c1_03", "chapter": "ch1", "speaker": "meow", "emotion": "explain",
        "visual_kind": "canvas", "visual_ref": "xrp_kinetic_quote",
        "visual_params": {
            "kicker": "歴史文獻 ｜ 2011 年 5 月比特幣論壇貼文",
            "quote": "「我們能不能打造一個不需要挖礦的比特幣系統？」",
            "sub": "Bitcoin without mining — Jed McCaleb、David Schwartz 與 Arthur Britto 的出發點",
            "source": "資料來源：XRPL.org 官方歷史檔案（2011–2012）",
        },
        "text": "所以在二零一一年五月，他們在早期的比特幣論壇拋出了一個大膽想法，叫做「沒有挖礦的比特幣」。這個點子在當年幾乎等同於挑戰教義，很多早期極客覺得沒有挖礦就不夠去中心化；但這三個人沒有停在嘴上，而是直接動手寫出了一套全新的帳本程式碼。",
    },
    {
        "id": "c1_04", "chapter": "ch1", "speaker": "woof", "emotion": "explain",
        "visual_kind": "canvas", "visual_ref": "xrp_origin_blueprint",
        "visual_params": {
            "title": "XRPL 與 Ripple 誕生時間軸（2011–2013）",
            "nodes": [
                {"date": "2011 年 5 月", "title": "提出無挖礦共識構想", "desc": "三位工程師着手設計低能耗高速支付帳本"},
                {"date": "2012 年 6 月", "title": "XRP Ledger 正式上線", "desc": "創世即發行固定上限 1,000 億顆 XRP，零通膨"},
                {"date": "2012 年 9 月", "title": "創立 NewCoin / OpenCoin", "desc": "金融科技創業者 Chris Larsen 加入並成立公司"},
                {"date": "2013 年", "title": "獲贈 800 億顆 XRP 並更名", "desc": "創辦團隊將 80% 代幣贈予公司，後定名 Ripple"},
            ],
        },
        "text": "二零一二年六月，這條名為 XRP Ledger、簡稱 XRPL 的開源帳本正式上線，而且在創世的第一秒鐘，就一次性鑄造出固定上限一千億顆 XRP，程式碼裡完全沒有通膨增發機制。三個月後，金融科技連續創業者克里斯賴森加入團隊，四個人成立了最初叫做 NewCoin、很快改名為 OpenCoin 的公司，也就是後來大家熟知的瑞波公司 Ripple。",
    },
    {
        "id": "c1_05", "chapter": "ch1", "speaker": "meow", "emotion": "banter",
        "visual_kind": "studio", "visual_ref": "clip02_dog_roast_cat_laugh",
        "visual_params": {"badge": "創世分配真相", "lower": "200 億留給創辦人，800 億贈予瑞波公司"},
        "text": "等等，聽到這裡，很多剛進幣圈的朋友可能已經瞪大眼睛了：創世第一秒就印好一千億顆，其中兩百億顆留給創辦團隊，另外八百億顆直接贈送給瑞波公司用來推動生態與商業合作？難怪後面十幾年，這個開局設計一直被當成幣圈最經典的爭議教科書！",
    },
    {
        "id": "c1_06", "chapter": "ch1", "speaker": "woof", "emotion": "serious",
        "visual_kind": "broll", "visual_ref": "broll_manhattan",
        "visual_params": {"tag": "路線分歧 ｜ 2013–2014 創辦團隊分道揚鑣", "caption": "Ripple 鎖定大型銀行與金融機構，Jed McCaleb 出走另創 Stellar"},
        "text": "而且這還沒完，早期團隊內部對未來路線也爆發了激烈分歧。克里斯賴森主張直接擁抱監管、跟全球大型商業銀行和支付機構合作，幫傳統金融升級底層管道；但另一位共同創辦人傑德麥卡勒布更偏向服務一般消費者與開發中國家普惠金融。最後他在二零一三年離開瑞波，二零一四年另起爐灶創立了恆星幣 Stellar，也就是 XLM。",
    },
    {
        "id": "c1_07", "chapter": "ch1", "speaker": "meow", "emotion": "explain",
        "visual_kind": "studio", "visual_ref": "clip04_cat_point_explain_dog_think",
        "visual_params": {"badge": "關鍵區分", "lower": "XRPL 是開源公共帳本，Ripple 是商業科技公司"},
        "text": "這段歷史超級重要，因為它解釋了 XRP 的基因：從出生第一天起，它就不是為了推翻銀行而存在的反體制貨幣，而是想當「幫銀行把老舊跨境水管換成光纖」的基礎設施。同時大家也要牢記一個基本常識：XRPL 是開源的公共區塊鏈帳本，而 Ripple 是一家建立在這條帳本之上的商業公司，兩者關係緊密，但在技術與法律上是不同的主體。",
    },
    {
        "id": "c1_08", "chapter": "ch1", "speaker": "woof", "emotion": "explain",
        "visual_kind": "broll", "visual_ref": "broll_nyse_columns",
        "visual_params": {"tag": "金融基因 ｜ 與傳統銀行對話的密碼", "caption": "不反體制、專攻合規與結算速度，讓 XRP 走出與眾不同的路線"},
        "text": "你可以把比特幣想成「不信任任何銀行的數位黃金金庫」，把以太坊想成「任何人都能部署應用程式的去中心化世界電腦」，而 XRPL 的原始使命非常單純且專注：就是打造一條全世界最快、最便宜、而且銀行法務部門敢點頭使用的跨境價值高速公路。至於這條高速公路底層到底是怎麼做到三秒結算的？我們馬上進到第二章！",
    },

        {
        "id": "c1_09", "chapter": "ch1", "speaker": "meow", "emotion": "explain",
        "visual_kind": "studio", "visual_ref": "studio_cat_talk_dog_listen",
        "visual_params": {"badge": "早年籌碼考驗", "lower": "前創辦人 Jed McCaleb 透過法院協議分八年有序出售 90 億顆 XRP"},
        "text": "講到這裡一定要補充一段非常經典的早期籌碼歷史：當年出走的共同創辦人傑德麥卡勒布手上握有大約九十億顆 XRP，市場一度擔心他會一口氣砸盤毀掉整個生態。後來經過法律訴訟與和解協議，雙方訂下嚴格的每日成交量百分比上限，他從二零一四年一路有序賣到二零二二年七月才全部清空。這段長達八年的考驗，也成了 XRP 早期社群記憶裡最著名的籌碼消化事件。",
    },
    {
        "id": "c1_10", "chapter": "ch1", "speaker": "woof", "emotion": "explain",
        "visual_kind": "canvas", "visual_ref": "xrp_kinetic_quote",
        "visual_params": {
            "kicker": "亞洲戰略盟友 ｜ 日本 SBI 集團長期合作",
            "quote": "「日本 SBI 集團自 2016 年起與瑞波合資成立 SBI Ripple Asia，成為亞洲跨境匯款走廊核心推手。」",
            "sub": "長期耕耘日本、東南亞與歐洲銀行網路，奠定 XRP 在亞洲極高的機構與散戶辨識度",
            "source": "資料來源：SBI Holdings / Ripple 公開合資與企業公告（2016 起）",
        },
        "text": "而在商業拓展上，瑞波早期最成功的戰略之一，就是從二零一六年開始與日本金融巨頭 SBI 集團深度結盟，合資成立 SBI Ripple Asia。日本與東南亞之間存在龐大的外籍勞工與貿易跨境匯款需求，SBI 集團不只投資瑞波公司，還長期在旗下金融體系測試與導入跨境匯款走廊，這也解釋了為什麼日本跟韓國市場對 XRP 的關注度與交易深度始終名列全球前茅。",
    },

    # ======================== CHAPTER 2: TECH & UNL CONSENSUS ========================
    {
        "id": "c2_01", "chapter": "ch2", "speaker": "meow", "emotion": "explain",
        "visual_kind": "studio", "visual_ref": "studio_cat_talk_dog_listen",
        "visual_params": {"badge": "CHAPTER 02", "lower": "沒有礦機、也沒有質押，XRPL 怎麼防止雙花攻擊？"},
        "text": "很多人第一次接觸 XRPL 都會卡在同一個問題：比特幣靠工作量證明挖礦達成共識，以太坊轉成權益證明靠質押以太幣來投票，那 XRPL 既沒有挖礦也沒有質押，它到底靠什麼讓全世界互不相識的電腦對同一本帳達成一致呢？",
    },
    {
        "id": "c2_02", "chapter": "ch2", "speaker": "woof", "emotion": "explain",
        "visual_kind": "canvas", "visual_ref": "xrp_consensus_network",
        "visual_params": {
            "title": "XRPL 共識演算法（RPCA）運作邏輯",
            "left_title": "比特幣 PoW 算力競賽",
            "left_metrics": ["平均出塊時間：約 10 分鐘／塊", "安全核心：龐大電力與 ASIC 算力成本", "最終確認：通常需等待 3–6 個區塊"],
            "right_title": "XRPL 獨特節點清單（UNL）共識",
            "right_metrics": ["帳本關閉速度：3–5 秒／次（即時最終確認）", "安全核心：受信任驗證者達 80% 超多數同意", "單筆手續費：約 0.00001 XRP（直接銷毀）"],
        },
        "text": "答案叫做瑞波協議共識演算法，英文簡稱 RPCA，核心設計是「獨特節點清單」，也就是 UNL。我們用一個超白話的例子來比喻：比特幣像是全班同學比賽解一道超難的數學題，誰先算出來就由誰記帳；而 XRPL 比較像各國獨立的公證人圍成一個圓桌，每隔三到五秒，大家把收到的交易清單互相核對好幾輪，只要超過八成的受信任驗證節點投下同意票，這本帳就直接蓋章生效、無法回滾！",
    },
    {
        "id": "c2_03", "chapter": "ch2", "speaker": "meow", "emotion": "shocked",
        "visual_kind": "broll", "visual_ref": "broll_server_room",
        "visual_params": {"tag": "性能數據 ｜ XRPL 主網實測特性", "caption": "3–5 秒不可逆結算、零出塊獎勵、手續費直接銷毀防垃圾攻擊"},
        "text": "這個設計帶來三個非常驚人的工程結果。第一，它幾乎不需要誇張的電力消耗，一台普通商業伺服器就能跑驗證節點。第二，結算時間壓縮到三到五秒，而且一旦關閉帳本就是確定性的最終確認，不需要像某些鏈一樣擔心區塊重組。第三，因為沒有礦工要領區塊獎勵，所以單筆交易的手續費低到只有大約十萬分之一顆 XRP！",
    },
    {
        "id": "c2_04", "chapter": "ch2", "speaker": "woof", "emotion": "explain",
        "visual_kind": "studio", "visual_ref": "studio_dog_serious_cat_listen",
        "visual_params": {"badge": "防垃圾機制", "lower": "約 0.00001 XRP 手續費不給節點，而是永久銷毀"},
        "text": "而且這筆極低的手續費不會分給任何驗證節點，也不會進瑞波公司的口袋，而是直接從總供應量裡永久銷毀！它的唯一功能就是防止駭客免費發動垃圾交易塞爆網路：正常人轉一筆帳幾乎無感，但如果有人想在一秒內狂發幾百萬筆垃圾攻擊，網路會自動動態拉高銷毀門檻，讓攻擊者的成本瞬間爆表。",
    },
    {
        "id": "c2_05", "chapter": "ch2", "speaker": "meow", "emotion": "banter",
        "visual_kind": "broll", "visual_ref": "broll_3d_l2_train",
        "visual_params": {"tag": "被忽略的歷史 ｜ 全球最早原生鏈上 DEX", "caption": "早在 2012 年，XRPL 就在底層內建了訂單簿去中心化交易所"},
        "text": "對了，還有一個連很多幣圈老手都不知道的冷知識！現在大家講到去中心化交易所 DEX，第一個想到的都是以太坊上的 Uniswap。但其實早在二零一二年 XRPL 剛上線的時候，它就在協議底層內建了全鏈原生訂單簿 DEX，還支援「路徑尋找」自動換匯功能，可以在同一筆交易裡幫你自動把美元債權換成歐元或日圓。",
    },
    {
        "id": "c2_06", "chapter": "ch2", "speaker": "woof", "emotion": "explain",
        "visual_kind": "canvas", "visual_ref": "xrp_split_swift_vs_xrpl",
        "visual_params": {
            "title": "跨境匯款底層對決：傳統 SWIFT vs. XRPL 橋接結算",
            "left_header": "傳統 SWIFT 代理行體系",
            "left_steps": ["匯款銀行", "中轉行 A", "中轉行 B", "收款銀行"],
            "left_stats": "耗時：3–5 個工作天 ｜ 費用：約 20–50 美元／筆 ｜ 需預存大量閒置外幣（Nostro/Vostro）",
            "right_header": "XRPL 橋接結算路徑",
            "right_steps": ["法幣入金", "XRPL 3–5 秒結算", "當地法幣出金"],
            "right_stats": "耗時：3–5 秒 ｜ 鏈上費：約 0.00001 XRP／筆 ｜ 隨需流動性，大幅降低資金鎖死",
        },
        "text": "把這套技術放到真實金融場景裡，差距瞬間就出來了。傳統跨國匯款透過 SWIFT 電文系統，其實只傳遞「訊息」，錢本身並沒有瞬間飛過去，而是得經過兩三家代理銀行層層扣款對帳，動輒三到五個工作天、手續費二三十美元起跳，遇到週末還會卡住。更痛的是，銀行為了應付跨國清算，必須在全球各國帳戶裡提前存好幾兆美元動彈不得的備付金！",
    },
    {
        "id": "c2_07", "chapter": "ch2", "speaker": "meow", "emotion": "explain",
        "visual_kind": "studio", "visual_ref": "studio_banter_laugh",
        "visual_params": {"badge": "白話比喻", "lower": "SWIFT 像傳真機對帳，XRPL 想把訊息流與資金流合一"},
        "text": "簡單講，傳統 SWIFT 體系像是銀行之間互相傳真說「我欠你一百萬，禮拜三再把現金運過去」，訊息跟資金是分開跑的；而 XRPL 的設計目標，就是讓訊息跟資金在三到五秒內同步完成交割，把銀行卡在海外沉睡的備付金解放出來。順便跟正在看這支紀錄片的朋友說一聲，如果你喜歡這種把硬核底層架構講得像說故事一樣清楚的深度解析，別忘了現在就幫我們點個訂閱、打開小鈴鐺，才不會錯過《幣圈報報》接下來的長青深度特輯！",
    },
    {
        "id": "c2_08", "chapter": "ch2", "speaker": "woof", "emotion": "serious",
        "visual_kind": "studio", "visual_ref": "clip03_cat_shock_dog_smirk",
        "visual_params": {"badge": "技術代價", "lower": "驗證節點沒有區塊獎勵，靠什麼誘因長期維護網路？"},
        "text": "不過我們做深度介紹一向有一說一，絕不只講好話。XRPL 的無獎勵投票設計也有一個常被質疑的弱點：既然跑驗證節點沒有挖礦獎勵、也分不到手續費，那誰有動機花錢維護節點呢？目前主要是交易所、大學、基礎設施公司、錢包商和瑞波自己，為了讓整個生態穩定運作而自發維護。這種模式在商業機構多起來之後很穩，但在去中心化純粹主義者眼裡，確實跟比特幣的經濟博弈完全不同。",
    },

        {
        "id": "c2_09", "chapter": "ch2", "speaker": "meow", "emotion": "explain",
        "visual_kind": "canvas", "visual_ref": "xrp_kinetic_quote",
        "visual_params": {
            "kicker": "安全設計 ｜ XRPL 原生帳戶儲備金（Account Reserve）",
            "quote": "「每個啟用的 XRPL 地址都需鎖定少量基礎儲備 XRP，防止惡意建立數億個空帳戶塞爆帳本。」",
            "sub": "連託管鎖倉、支付通道、多簽與鏈上支票都直接寫在協議底層，大幅降低智能合約漏洞風險",
            "source": "資料來源：XRPL.org 官方技術規格文件（Reserves & Native Primitives）",
        },
        "text": "另外有一個新手第一次轉帳 XRP 常常會納悶的設計，叫做「帳戶儲備金」。在以太坊上你可以免費無限生成幾百萬個空錢包，但 XRPL 為了讓全節點的帳本資料庫永遠保持精簡高速，規定每個啟用的錢包地址都必須保留一小筆基礎儲備 XRP，不能全部轉空。除此之外，像多重簽章、時間鎖託管、鏈上支票跟支付通道，全都直接寫死在第一層協議核心裡，不用靠外部複雜的智能合約就能安全執行。",
    },
    {
        "id": "c2_10", "chapter": "ch2", "speaker": "woof", "emotion": "banter",
        "visual_kind": "studio", "visual_ref": "studio_dog_talk_cat_listen",
        "visual_params": {"badge": "工程哲學對比", "lower": "以太坊把功能交給開發者寫合約，XRPL 把金融元件直接做進底層"},
        "text": "如果用蓋房子來比喻，以太坊像是一塊什麼都能蓋的開放空地，你想蓋銀行或遊樂園都自己寫合約，自由度超高但也常發生合約漏洞被駭；而 XRPL 比較像銀行專用的預鑄鋼構大樓，把匯款、換匯、託管跟多簽這些最常用的金融元件直接焊死在底層鋼筋裡，換取十幾年來極高的穩定性與幾乎零重大協議停擺的紀錄。",
    },

    # ======================== CHAPTER 3: TOKENOMICS & ESCROW ========================
    {
        "id": "c3_01", "chapter": "ch3", "speaker": "meow", "emotion": "serious",
        "visual_kind": "broll", "visual_ref": "broll_bank_vault",
        "visual_params": {"tag": "CHAPTER 03 ｜ 1,000 億顆供應與託管鎖倉", "caption": "固定上限、零增發，但市場最在意瑞波手上的龐大儲備"},
        "text": "聊完技術，接下來要進入全網散戶吵得最兇、也最容易被網路謠言誤導的核心戰場：XRP 的代幣經濟學與五百五十億顆加密託管鎖倉機制！很多新手一看到總量一千億顆就嚇到，心想瑞波公司手裡握著這麼多幣，會不會哪天心情不好就全部砸盤倒貨給市場？",
    },
    {
        "id": "c3_02", "chapter": "ch3", "speaker": "woof", "emotion": "explain",
        "visual_kind": "canvas", "visual_ref": "xrp_escrow_waterfall",
        "visual_params": {
            "title": "XRP 1,000 億總供應與 2017 年鏈上託管鎖倉（Escrow）機制",
            "total_label": "創世固定上限：1,000 億顆 XRP（2012 年起不可增發）",
            "escrow_label": "2017 年 12 月鎖入鏈上加密託管：550 億顆（佔總量 55%）",
            "monthly_unlock": "每月合約解鎖上限：10 億顆 XRP／月（分 55 個月排程）",
            "relock_note": "歷史實務慣例：約 70%–80% 未動用額度重新鎖回隊列尾端",
            "net_note": "實際淨釋出市場／機構：約 20%–30%（約 2–3 億顆／月，視當月需求浮動）",
        },
        "text": "這正是二零一七年十二月，瑞波首席技術官大衛史瓦茲推出「鏈上加密託管鎖倉」的根本原因。為了給市場一個寫死在區塊鏈程式碼裡、連瑞波董事會都無法反悔的供應上限保證，瑞波把高達五百五十億顆 XRP，也就是佔總供應量百分之五十五的代幣，放進了五十五個獨立的鏈上智能託管合約，由全網共識強制執行。",
    },
    {
        "id": "c3_03", "chapter": "ch3", "speaker": "meow", "emotion": "explain",
        "visual_kind": "studio", "visual_ref": "studio_cat_talk_dog_listen",
        "visual_params": {"badge": "水庫排程邏輯", "lower": "每月最多解鎖 10 億顆，用不完就重新鎖到隊伍最後面"},
        "text": "這套水庫機制非常透明。每個月一號，合約會自動解鎖最多十億顆 XRP 作為當月上限，瑞波就算想提前多拿一顆也辦不到。更重要的是，從二零一八年以來的歷史紀錄來看，瑞波通常只會動用當月解鎖額度的兩成到三成，用來支援機構流動性、做市與生態營運，剩下高達七成到八成沒用完的 XRP，會立刻被重新鎖進新的託管合約，排到未來好幾年後沒有排程的隊伍最後面！",
    },
    {
        "id": "c3_04", "chapter": "ch3", "speaker": "woof", "emotion": "banter",
        "visual_kind": "broll", "visual_ref": "broll_3d_vault",
        "visual_params": {"tag": "安全治理 ｜ 鏈上多重簽章保護", "caption": "解鎖帳戶受 XRPL 原生多重簽章保護，杜絕單點內部風險"},
        "text": "而且在鎖倉的同時，瑞波也把託管解鎖對應的帳戶升級成 XRPL 原生多重簽章保護，避免單一私鑰外洩或內部風險。聽起來設計得很嚴謹對吧？但身為理性分析者，我們必須問一個最尖銳的問題：就算每個月只淨流出兩億到三億顆，長期累積下來，這到底算不算壓在幣價頭上的結構性供給壓力？",
    },
    {
        "id": "c3_05", "chapter": "ch3", "speaker": "meow", "emotion": "serious",
        "visual_kind": "studio", "visual_ref": "studio_serious_analysis",
        "visual_params": {"badge": "籌碼誠實評估", "lower": "無通膨上限是優點，但長期穩定解鎖確實需要真實買盤吸收"},
        "text": "答案是非常誠實的：當然算！我們要同時看到硬幣的兩面。好的一面是，XRP 總量固定一千億顆且每筆交易會微幅銷毀，不像某些無限增發的公鏈會稀釋總量，而且鏈上託管讓每一顆幣的動向都在區塊鏈瀏覽器上公開透明，誰都查得到。但現實的另一面是，每月數億顆等級的穩定釋出，意味著市場必須有持續成長的真實需求或機構吸收能力，才能消化這些新增流通籌碼。",
    },
    {
        "id": "c3_06", "chapter": "ch3", "speaker": "woof", "emotion": "explain",
        "visual_kind": "broll", "visual_ref": "broll_ticker_board",
        "visual_params": {"tag": "流通量視角 ｜ 看懂市值與完全稀釋估值", "caption": "評估高總量代幣時，必須同步檢視流通比例與未來解鎖節奏"},
        "text": "這也是為什麼很多老手看 XRP 的時候，不會只看「單顆幣價好像很便宜」這種新手常見的單位偏誤！很多剛入圈的朋友會想：「比特幣一顆那麼貴，XRP 一顆才幾塊美元，漲到一百美元我就財富自由了吧？」千萬別掉進這個算術陷阱！把單價乘上一千億顆總供應量，一百美元就代表十兆美元市值，比好幾個科技巨頭加起來還大。看任何加密貨幣，永遠要看市值、流通率跟解鎖節奏，這才是長青不敗的基本功。",
    },

        {
        "id": "c3_07", "chapter": "ch3", "speaker": "meow", "emotion": "explain",
        "visual_kind": "canvas", "visual_ref": "xrp_competition_matrix",
        "visual_params": {
            "title": "三大主流公鏈供應與發行機制橫向對比（Evergreen 結構）",
            "rows": [
                {"name": "Bitcoin (BTC)", "speed": "固定上限 2,100 萬顆", "cost": "每 4 年減半逐步挖出", "moat": "無預挖、完全去中心化發行", "risk": "長期須靠手續費接棒安全預算"},
                {"name": "Ethereum (ETH)", "speed": "無硬性固定上限", "cost": "PoS 質押增發 ＋ EIP-1559 銷毀", "moat": "高活躍度時可進入淨通縮", "risk": "發行率隨網路手續費與質押量浮動"},
                {"name": "XRP (XRPL)", "speed": "固定上限 1,000 億顆", "cost": "創世全額鑄造 ＋ 鏈上託管釋出", "moat": "零通膨、微幅交易費永久銷毀", "risk": "瑞波託管餘額帶來長期籌碼釋出"},
                {"name": "常見高通膨新公鏈", "speed": "多採每年 3%–8% 增發", "cost": "補貼質押節點與生態激勵", "moat": "初期高年化質押收益吸引資金", "risk": "未質押持幣者持續被通膨稀釋"},
            ],
        },
        "text": "把 XRP 放進整個幣圈的供應模型光譜裡，你會看得更清楚。比特幣是沒有預挖、靠算力每四年減半一路挖到兩千一百萬顆；以太坊則是動態發行，靠質押增發跟交易銷毀互相拉扯；而 XRP 走的是第三條路：創世一次性定死一千億顆上限，永遠不增發，再把一半以上的量鎖進鏈上託管合約，按月上限釋放。每種模型都有它的取捨，沒有哪一種完美無缺，重點是看懂誰在承擔稀釋、誰在掌握供給節奏。",
    },
    {
        "id": "c3_08", "chapter": "ch3", "speaker": "woof", "emotion": "serious",
        "visual_kind": "studio", "visual_ref": "clip02_dog_roast_cat_laugh",
        "visual_params": {"badge": "迷思破解", "lower": "每筆 0.00001 XRP 銷毀量極小，不要誤以為能靠銷毀快速通縮"},
        "text": "順便幫大家破除一個社群裡超常見的誇大迷思！常常有人說「XRP 每筆交易都會永久銷毀，遲早會被燒到只剩一半、幣價衝上天！」我們拿計算機實際按一下就知道：單筆交易只燒十萬分之一顆，就算全網每天跑兩百萬筆交易，一年也才燒掉大約七千多顆 XRP，對比一千億顆總量根本是九牛一毛。交易銷毀的真正目的是防堵垃圾攻擊，而不是拿來炒作通縮敘事，數字一定要實事求是！",
    },

    # ======================== CHAPTER 4: BUSINESS MODEL, ODL & RLUSD ========================
    {
        "id": "c4_01", "chapter": "ch4", "speaker": "meow", "emotion": "explain",
        "visual_kind": "broll", "visual_ref": "broll_crossborder",
        "visual_params": {"tag": "CHAPTER 04 ｜ 瑞波商業模式與全球支付走廊", "caption": "銀行導入 Ripple 軟體，到底會不會真的買入並使用 XRP？"},
        "text": "接下來這個問題，堪稱整個 XRP 研究裡最值錢的一題：瑞波公司在全球簽了這麼多銀行跟支付機構，它到底是怎麼賺錢的？更關鍵的是——當一家銀行宣布「跟瑞波合作」的時候，它到底只是買了瑞波的企業軟體，還是真的會用到 XRP 這顆代幣？",
    },
    {
        "id": "c4_02", "chapter": "ch4", "speaker": "woof", "emotion": "explain",
        "visual_kind": "canvas", "visual_ref": "xrp_odl_rlusd_flow",
        "visual_params": {
            "title": "Ripple Payments（ODL）與 RLUSD 企業跨境流動性路徑",
            "step1": "匯款端法幣（如 USD / EUR）",
            "step2": "橋接資產：XRP 或 RLUSD（2024/12 NYDFS 合規發行）",
            "step3": "XRPL 3–5 秒跨境結算",
            "step4": "收款端當地法幣（如 MXN / PHP / JPY）",
            "rev_note": "瑞波多元營收：企業支付軟體授權 ＋ 機構數位資產託管（Metaco/Standard Custody）＋ RLUSD 儲備收益 ＋ 國庫 XRP 銷售",
        },
        "text": "早期瑞波把產品分成只傳訊息不用幣的 xCurrent，跟會用到 XRP 橋接的 xRapid，後來全部整合成一套企業級方案，也就是現在的 Ripple Payments 與按需流動性 ODL。它的商業邏輯是這樣的：假設一家美國匯款公司要把美元即時匯給墨西哥的收款方，傳統做法得在墨西哥銀行先押一大筆披索；透過 ODL，系統在幾秒鐘內把美元換成橋接資產，在 XRPL 上三秒跨國傳到墨西哥當地合規交易所，立刻換成披索入帳！",
    },
    {
        "id": "c4_03", "chapter": "ch4", "speaker": "meow", "emotion": "shocked",
        "visual_kind": "studio", "visual_ref": "clip01_cat_welcome_dog_nod",
        "visual_params": {"badge": "重要分水嶺", "lower": "不是每個合作夥伴都用 XRP，ODL 走廊才真正消耗橋接流動性"},
        "text": "哇，這裡就有一個超級關鍵的觀念要幫大家畫重點！很多大型傳統銀行因為法規限制或風險控管，初期可能只使用瑞波的清算訊息軟體或數位資產託管系統，完全不碰波動較大的 XRP。反而是拉丁美洲、東南亞、日本、中東這些外匯備付金成本很高的中小型支付商與跨境匯款走廊，最願意使用 ODL 來節省資金成本。",
    },
    {
        "id": "c4_04", "chapter": "ch4", "speaker": "woof", "emotion": "serious",
        "visual_kind": "broll", "visual_ref": "broll_stablecoin_terminal",
        "visual_params": {"tag": "2024 年 12 月里程碑 ｜ RLUSD 美元穩定幣上線", "caption": "獲紐約金融服務局（NYDFS）核准，於 2024/12/17 全球推出"},
        "text": "而且瑞波自己也很清楚，很多機構客戶在跨境結算時，就是不希望哪怕這幾秒鐘內承受加密貨幣價格波動的風險。所以瑞波在二零二四年十二月十七日，正式推出獲得美國紐約金融服務局 NYDFS 嚴格監管核准的企業級美元穩定幣 RLUSD！它百分百由美元存款、短期美國國債與現金等價物儲備支撐，同時發行在 XRPL 與以太坊兩條鏈上。",
    },
    {
        "id": "c4_05", "chapter": "ch4", "speaker": "meow", "emotion": "banter",
        "visual_kind": "studio", "visual_ref": "studio_dog_shocked_cat_smirk",
        "visual_params": {"badge": "靈魂拷問", "lower": "RLUSD 出來之後，是幫 XRP 助攻，還是搶走 XRP 的飯碗？"},
        "text": "等等，比特汪，我幫觀眾問一個最犀利的問題：既然瑞波自己都發行了完全錨定一美元、又受紐約監管的穩定幣 RLUSD，那以後銀行跨境支付直接用 RLUSD 就好了啊，這到底是幫 XRP 生態助攻，還是直接搶走 XRP 的橋接飯碗？",
    },
    {
        "id": "c4_06", "chapter": "ch4", "speaker": "woof", "emotion": "explain",
        "visual_kind": "broll", "visual_ref": "broll_wallstreet_street",
        "visual_params": {"tag": "雙資產協同 vs 替代風險", "caption": "RLUSD 帶來機構流動性與合規入口，每筆 XRPL 交易仍需銷毀 XRP"},
        "text": "這確實是研究 XRP 必看的雙面刃。從正面看，RLUSD 幫 XRPL 補上了一直最缺的「頂級合規美元錨」，讓機構資金願意留在 XRPL 鏈上做去中心化交易、抵押與清算，而且在 XRPL 上每一次轉帳、掛單跟建帳戶，底層都必須消耗 XRP 當作燃料與帳戶儲備。但從反面看，對於原本期待「全球所有跨國匯款都非用 XRP 不可」的極端多頭來說，RLUSD 的確分走了一部分原本想像中的純橋接需求。",
    },
    {
        "id": "c4_07", "chapter": "ch4", "speaker": "meow", "emotion": "explain",
        "visual_kind": "broll", "visual_ref": "broll_fed_dallas",
        "visual_params": {"tag": "企業版圖 ｜ 從支付走向機構託管與主經紀服務", "caption": "併購瑞士 Metaco 等託管商，讓瑞波收入來源不再只靠賣幣"},
        "text": "同時，瑞波近幾年還透過併購瑞士老牌銀行託管技術商 Metaco 與美國 Standard Custody 等公司，把業務擴張到銀行級數位資產託管。換句話說，瑞波正在從一家「靠國庫賣 XRP 養團隊的新創」，轉型成一家「同時賺軟體授權、託管年費、穩定幣美債利息與流動性服務」的金融基礎設施集團。公司體質越來越強，但這份價值怎麼傳導到 XRP 代幣本身，我們第八章會給出完整的檢驗清單。",
    },

        {
        "id": "c4_08", "chapter": "ch4", "speaker": "woof", "emotion": "explain",
        "visual_kind": "studio", "visual_ref": "studio_dog_talk_cat_listen",
        "visual_params": {"badge": "落地案例", "lower": "日本 SBI Remit 導入 ODL 服務菲律賓、越南、印尼移工匯款走廊"},
        "text": "舉一個真實落地的例子讓大家更有畫面：日本 SBI Remit 長年服務大量在日本工作的菲律賓、越南與印尼移工，過去每次把薪水匯回家鄉，銀行手續費高又得等好幾天。導入瑞波的按需流動性走廊之後，資金可以在幾秒內完成跨國橋接並對接當地銀行帳戶入帳，大幅減少中轉行扣費與外幣備付金占用。這類「高匯差、高摩擦的新興市場走廊」，才是跨境區塊鏈結算最能展現真實價值的舞台。",
    },
    {
        "id": "c4_09", "chapter": "ch4", "speaker": "meow", "emotion": "serious",
        "visual_kind": "studio", "visual_ref": "studio_cat_talk_dog_listen",
        "visual_params": {"badge": "企業財報視角", "lower": "觀察瑞波的轉型：從單一賣幣走向支付、託管與穩定幣三引擎"},
        "text": "所以當你未來再看到瑞波發布季度市場報告或企業併購新聞時，可以用這三個維度去檢驗它的真實含金量：第一，企業支付走廊的總結算量有沒有成長；第二，銀行數位資產託管客戶數有沒有擴大；第三，合規穩定幣 RLUSD 在機構清算跟交易所的真實採用率有沒有穩步攀升。這三件事才是支撐瑞波這家公司長期護城河的硬骨頭。",
    },

    # ======================== CHAPTER 5: SEC VS RIPPLE (2020-2025) ========================
    {
        "id": "c5_01", "chapter": "ch5", "speaker": "woof", "emotion": "shocked",
        "visual_kind": "broll", "visual_ref": "broll_courthouse",
        "visual_params": {"tag": "CHAPTER 05 ｜ 2020–2025 幣圈世紀大審判", "caption": "美國 SEC 訴瑞波案，整整四年半改寫整個美國加密監管史"},
        "text": "如果說有一件事徹底改變了 XRP 的命運，甚至改寫了整個美國加密貨幣產業的法律邊界，那就是從二零二零年底打到二零二五年八月的「美國證管會 SEC 訴瑞波世紀官司」。這場官司不只決定 XRP 能不能留在美國主流交易所，更是全幣圈第一次在聯邦法院正面迎戰「代幣到底是不是未註冊證券」的核心命題！",
    },
    {
        "id": "c5_02", "chapter": "ch5", "speaker": "meow", "emotion": "serious",
        "visual_kind": "canvas", "visual_ref": "xrp_sec_courtroom_timeline",
        "visual_params": {
            "title": "美國 SEC 訴瑞波（Ripple）案完整司法時間軸（2020–2025）",
            "events": [
                {"date": "2020/12/22", "title": "SEC 正式起訴", "desc": "指控瑞波與兩名高管非法販售 13 億美元未註冊證券，美國主流交易所緊急下架 XRP"},
                {"date": "2023/07/13", "title": "Torres 法官關鍵判決", "desc": "二級市場交易所盲單銷售不構成證券；直接對機構銷售構成未註冊證券"},
                {"date": "2024/08/07", "title": "地方法院最終判罰", "desc": "判處瑞波 1.25035 億美元民事罰款（遠低於 SEC 原求償近 20 億美元）"},
                {"date": "2025/08/07", "title": "雙邊撤回上訴落幕", "desc": "SEC 發布 LR-26369：雙方簽署聯合撤訴協議，維持原判，四年半大戰正式終結"},
            ],
        },
        "text": "我們把這四年半最關鍵的四個時間座標一次排開。二零二零年十二月二十二日，美國證管會突然在耶誕節前夕投下震撼彈，向紐約南區聯邦法院起訴瑞波公司、執行長布萊德加林豪斯與共同創辦人克里斯賴森，指控他們從二零一三年起透過銷售 XRP 非法募資超過十三億美元。消息一出，Coinbase 等美國主流交易所為了避險紛紛暫停 XRP 交易，市值瞬間蒸發大半，整個市場哀鴻遍野。",
    },
    {
        "id": "c5_03", "chapter": "ch5", "speaker": "woof", "emotion": "explain",
        "visual_kind": "broll", "visual_ref": "broll_dc_timelapse",
        "visual_params": {"tag": "法理攻防 ｜ 豪威測試（Howey Test）核心戰場", "caption": "投資人把錢投入共同事業、並期待靠他人努力獲利，才構成投資契約"},
        "text": "為什麼當時大家覺得瑞波完蛋了？因為美國證管會過去打加密項目幾乎百戰百勝，多數團隊燒不起幾億美元律師費，只能乖乖繳罰款認罪。但瑞波選擇硬剛到底！雙方圍繞一九四六年最高法院確立的「豪威測試」展開長達兩年半的證據攻防，連當年證管會前官員欣曼關於以太坊的內部演講草稿都被法院勒令公開，戲劇張力比好萊塢法庭片還精彩。",
    },
    {
        "id": "c5_04", "chapter": "ch5", "speaker": "meow", "emotion": "excited",
        "visual_kind": "canvas", "visual_ref": "xrp_kinetic_quote",
        "visual_params": {
            "kicker": "紐約南區聯邦法院 ｜ 2023 年 7 月 13 日關鍵判例",
            "quote": "「XRP 本身並不是投資契約；交易所上的公開盲單買家，無從得知自己把錢付給了瑞波。」",
            "sub": "Analisa Torres 法官確立「資產本身」與「銷售情境」分離的歷史性框架",
            "source": "資料來源：S.D.N.Y. Case No. 1:20-cv-10832 Summary Judgment (2023/07/13)",
        },
        "text": "轉折點發生在二零二三年七月十三日！主審法官安娜莉莎托雷斯做出了震動全球幣圈的歷史性簡易判決：她把瑞波的銷售行為切成兩塊——直接簽合約賣給對沖基金與金融機構的七點二八億美元，屬於未註冊證券發行；但是在公開交易所上透過演算法撮合的「程式化銷售」，一般散戶根本不知道對手方是誰，因此不構成證券交易！而且法官明確指出，XRP 這串數位程式碼本身並不是證券！",
    },
    {
        "id": "c5_05", "chapter": "ch5", "speaker": "woof", "emotion": "banter",
        "visual_kind": "studio", "visual_ref": "clip05_dog_hype_cat_wink",
        "visual_params": {"badge": "監管破冰", "lower": "2024 年 8 月判罰 1.25 億美元，遠低於 SEC 原先近 20 億求償"},
        "text": "判決一出，美國各大交易所火速重新上架 XRP。接著在二零二四年八月七日，法院正式宣判最終罰金：瑞波必須支付一億兩千五百零三萬五千一百五十美元的民事罰款，外加不得再違規進行未註冊機構銷售的禁制令。雖然一億多美元聽起來很多，但別忘了證管會原本要求追繳加罰款逼近二十億美元！這等於砍掉超過九成，市場直接把這當成重大勝利。",
    },
    {
        "id": "c5_06", "chapter": "ch5", "speaker": "meow", "emotion": "serious",
        "visual_kind": "broll", "visual_ref": "broll_capitol",
        "visual_params": {"tag": "2025 年 8 月 7 日 ｜ SEC LR-26369 正式落幕", "caption": "雙方在第二巡迴上訴法院共同撤回上訴與交叉上訴，原判最終定讞"},
        "text": "而最後一塊拼圖，在二零二五年八月七日正式落定。根據美國證管會官方發布的第兩萬六千三百六十九號訴訟公告，SEC 與瑞波以及兩位高管正式向聯邦第二巡迴上訴法院提交聯合撤訴協議，雙方同步撤回上訴與交叉上訴，維持一億兩千五百萬美元罰款與禁制令的原審判決。至此，這場拖了整整四年半、消耗數億美元法律資源的世紀官司，終於畫下永久句點！",
    },
    {
        "id": "c5_07", "chapter": "ch5", "speaker": "woof", "emotion": "explain",
        "visual_kind": "studio", "visual_ref": "studio_dog_talk_cat_listen",
        "visual_params": {"badge": "長青意義", "lower": "官司終結帶來罕見司法清晰度，但接下來市場要看基本面"},
        "text": "大家想想這件事對長青投資視角的意義：過去四年，XRP 最大的陰影是「不知道會不會被美國監管宣判死刑」，所以很多美國銀行跟資產管理機構就算有興趣也不敢碰。現在法律不確定性正式解除，XRP 成了極少數經過美國聯邦法院實質判決、獲得明確二級市場法理定位的大型加密資產。但也正因如此，未來市場不再只炒「官司題材」，而是會更嚴格檢驗它的真實採用數據！看到這裡已經過半了，如果這份把法院原檔和技術邏輯串起來的解析對你有幫助，現在順手幫我們按讚加訂閱，我們接著拆解最敏感的治理爭議！",
    },

        {
        "id": "c5_08", "chapter": "ch5", "speaker": "meow", "emotion": "explain",
        "visual_kind": "studio", "visual_ref": "clip04_cat_point_explain_dog_think",
        "visual_params": {"badge": "產業外溢效應", "lower": "Torres 法官判例成為全美國加密交易所抗衡監管擴權的重要武器"},
        "text": "其實不只 XRP 持幣者要感謝這場四年半的硬仗，整個美國加密產業都間接借了這場官司的光。在托雷斯法官做出「二級市場交易所公開撮合買賣不構成投資契約」的判決之前，美國證管會幾乎把所有非比特幣的代幣都貼上未註冊證券標籤。這份判例第一次在聯邦法院白紙黑字區分了「早期直接向機構募資的合約」跟「市場上流通的數位資產本身」，替後來的交易所合規抗辯與美國國會推動加密市場結構立法打下了關鍵基礎。",
    },
    {
        "id": "c5_09", "chapter": "ch5", "speaker": "woof", "emotion": "serious",
        "visual_kind": "studio", "visual_ref": "studio_serious_analysis",
        "visual_params": {"badge": "理性提醒", "lower": "法律障礙清除代表「可以上場比賽」，不代表自動拿冠軍"},
        "text": "但我們也要給大家潑一點健康的冷水：官司正式結束、不再有被美國交易所下架的達摩克利斯之劍，這代表 XRP 終於拿到一張跟比特幣、以太坊一樣能堂堂正正走進華爾街資產配置清單的入場券。拿到入場券非常珍貴，但入場之後能不能吸引長期機構資金、能不能在跨境支付與 RWA 市場拿下市占率，才是真正考驗實力的下半場！",
    },

    # ======================== CHAPTER 6: GOVERNANCE & CENTRALIZATION ========================
    {
        "id": "c6_01", "chapter": "ch6", "speaker": "meow", "emotion": "serious",
        "visual_kind": "studio", "visual_ref": "studio_cat_talk_dog_listen",
        "visual_params": {"badge": "CHAPTER 06", "lower": "最常被攻擊的痛點：XRP 到底算不算中心化？"},
        "text": "好，官司打完了，我們來直球對決幣圈批評 XRP 最常講的一句話：「XRP 就是瑞波公司自己開的中心化銀行私有鏈，瑞波想改帳就改帳、想凍結就凍結！」這句話到底是真的，還是流傳了十年的過時迷思？我們必須把「協議層驗證權」跟「代幣籌碼分布」這兩件完全不同的事分開來驗算！",
    },
    {
        "id": "c6_02", "chapter": "ch6", "speaker": "woof", "emotion": "explain",
        "visual_kind": "canvas", "visual_ref": "xrp_unl_governance_meter",
        "visual_params": {
            "title": "XRPL 去中心化雙維度誠實檢驗（協議治理 vs. 代幣籌碼）",
            "left_title": "維度一：網路驗證與共識權",
            "left_score": "高度分散（持續去中心化）",
            "left_points": [
                "預設 UNL 約 35 個獨立驗證節點（涵蓋大學、交易所、基礎設施商）",
                "瑞波公司自身僅營運其中約 1–2 個節點（佔比低於 6%）",
                "任何協議升級須獲 80% 驗證者連續兩週投票支持，瑞波無法單方硬改",
            ],
            "right_title": "維度二：代幣籌碼與生態影響力",
            "right_score": "高度集中（結構性爭議點）",
            "right_points": [
                "瑞波仍透過託管合約與國庫掌握約 35%–40% 以上總供應量",
                "核心程式碼開發、企業商務拓展與基金會補助高度仰賴瑞波",
                "網路不會因瑞波倒閉而停擺，但代幣估值與敘事高度綁定瑞波表現",
            ],
        },
        "text": "先看第一個維度：網路驗證權。十年前 XRPL 剛起步時，瑞波確實跑了超過一半的驗證節點，所以當年說它中心化一點都沒錯。但經過十多年演進，目前預設 UNL 名單裡大約有三十五個左右來自全球大學、交易所與獨立機構的驗證節點，瑞波自己只營運其中大約一到兩個，佔比低到不到百分之六！也就是說，就算瑞波公司今天突然想竄改帳本、增發 XRP，或者單方面凍結別人的 XRP 餘額，全網八成以上獨立驗證者根本不會同意，程式碼層面做不到。",
    },
    {
        "id": "c6_03", "chapter": "ch6", "speaker": "meow", "emotion": "explain",
        "visual_kind": "broll", "visual_ref": "broll_3d_shatter",
        "visual_params": {"tag": "修正機制 ｜ 80% 門檻持續兩週才生效", "caption": "2024 年 XLS-30 與各項功能升級皆由獨立驗證節點投票決定"},
        "text": "甚至連 XRPL 的功能升級，都必須經過「修正案投票機制」，需要超過百分之八十的受信任驗證者連續兩週維持投贊成票才會啟動。如果今天瑞波公司明天意外消失，XRPL 這條開源帳本依然會每隔三到五秒繼續關閉下一個區塊、照常轉帳運作，這一點是寫在開源協議裡的事實。",
    },
    {
        "id": "c6_04", "chapter": "ch6", "speaker": "woof", "emotion": "serious",
        "visual_kind": "broll", "visual_ref": "broll_wallstreet_sign",
        "visual_params": {"tag": "誠實面對 ｜ 協議去中心化 ≠ 籌碼去中心化", "caption": "瑞波仍是最大單一持幣者與生態推手，品牌與籌碼影響力不容忽視"},
        "text": "但是！我們轉過來講第二個維度：籌碼與生態話語權。即便協議層已經相當去中心化，瑞波公司依然是全宇宙最大的單一 XRP 持有方，透過託管鎖倉與自有錢包掌握超過三分之一的總供應量，同時也是最核心的商業開發引擎與開發者資助者。所以對比特幣那種「創辦人中本聰徹底消失、沒有任何公司主導」的純粹去中心化標準而言，XRP 的確帶著濃厚的企業生態色彩。",
    },
    {
        "id": "c6_05", "chapter": "ch6", "speaker": "meow", "emotion": "banter",
        "visual_kind": "studio", "visual_ref": "studio_banter_laugh",
        "visual_params": {"badge": "客觀定位", "lower": "不是零分也不是滿分，而是「機構友好型混合光譜」"},
        "text": "把這兩個維度分開看，網路上九成的口水戰其實就迎刃而解了。支持者只盯著第一個維度說「瑞波只佔不到百分之六的驗證節點，超去中心化」，反對者只盯著第二個維度說「瑞波拿著幾百億顆幣，根本公司幣」。真正成熟的分析者會同時看見兩者：XRPL 是一條抗單點竄改的公共金融帳本，同時背後有一家資本雄厚、利益與它深度綁定的商業巨頭在推動落地。",
    },
    {
        "id": "c6_06", "chapter": "ch6", "speaker": "woof", "emotion": "explain",
        "visual_kind": "broll", "visual_ref": "broll_white_house",
        "visual_params": {"tag": "合規視角 ｜ 銀行為什麼反而偏好這種結構？", "caption": "傳統金融機構需要「找得到窗口簽約負責」的技術夥伴"},
        "text": "而且換個角度想，對傳統銀行董事會來說，這種結構反而是一種優勢。一家跨國銀行要導入跨境清算系統，法務跟資安部門不可能跟一個匿名社群簽服務合約；他們需要找得到總部、有合規牌照、有企業客服跟法務背書的公司來對接。瑞波正好填補了「開源區塊鏈」與「合規傳統銀行」中間那座橋樑，這也是它能跟對手拉開差異的定位。",
    },

        {
        "id": "c6_07", "chapter": "ch6", "speaker": "meow", "emotion": "explain",
        "visual_kind": "studio", "visual_ref": "studio_cat_talk_dog_listen",
        "visual_params": {"badge": "獨立治理組織", "lower": "XRPL Foundation 負責維護預設驗證清單，降低單一公司主導色彩"},
        "text": "另外值得一提的是，為了進一步降低外界對單一企業干預共識清單的疑慮，社群在二零二零年成立了獨立運作的非營利組織 XRPL Foundation，專門維護其中一套廣受採用、不隸屬於瑞波公司的預設驗證節點推薦清單。任何開發者、銀行或個人，都可以自由下載開源程式碼架設自己的驗證節點，甚至自訂信任清單，只是要確保跟多數網路節點有足夠重疊，才能維持全網帳本一致不分叉。",
    },

    # ======================== CHAPTER 7: COMPETITION & 2024-2025 ECOSYSTEM ========================
    {
        "id": "c7_01", "chapter": "ch7", "speaker": "meow", "emotion": "serious",
        "visual_kind": "broll", "visual_ref": "broll_3d_nokia_eth",
        "visual_params": {"tag": "CHAPTER 07 ｜ 殘酷現實：跨境支付早就不只有 XRP", "caption": "十年前 XRP 幾乎沒有對手，但今天四路強敵正全面圍攻"},
        "text": "不過，千萬別以為官司贏了、技術穩了，XRP 就能躺著稱霸全球跨境支付！我們必須把鏡頭拉遠，看看二零二五年以後的真實競爭版圖。十年前 XRPL 剛推出的時候，傳統銀行系統慢得像牛車，區塊鏈圈也沒什麼穩定幣，XRP 幾乎一枝獨秀；但今天，四路強大到可怕的競爭對手已經全面殺進來了！",
    },
    {
        "id": "c7_02", "chapter": "ch7", "speaker": "woof", "emotion": "explain",
        "visual_kind": "canvas", "visual_ref": "xrp_competition_matrix",
        "visual_params": {
            "title": "全球跨境結算四路競爭版圖對比（Evergreen 結構分析）",
            "rows": [
                {"name": "XRPL / Ripple", "speed": "3–5 秒最終確認", "cost": "極低（約 0.00001 XRP）", "moat": "合規牌照、ODL 走廊、RLUSD 雙軌", "risk": "需持續擴大真實機構用量"},
                {"name": "SWIFT GPI + ISO 20022", "speed": "多數 30 分鐘內到帳", "cost": "仍依賴代理行抽成", "moat": "覆蓋全球逾 11,000 家銀行網路", "risk": "底層仍受限於銀行預存備付金"},
                {"name": "USDT / USDC 穩定幣", "speed": "1–15 秒（Solana/Tron/Base）", "cost": "極低（幾美分以內）", "moat": "全球數千億美元流通與零波動優勢", "risk": "跨鏈碎片化與各地牌照差異"},
                {"name": "銀行私鏈與 CBDC", "speed": "秒級（封閉聯盟）", "cost": "機構內部極低", "moat": "央行主權背書（如 mBridge、JPM Coin）", "risk": "跨體系互通難、中小機構難接入"},
            ],
        },
        "text": "第一位強敵，就是原本大家以為會被淘汰的 SWIFT 本身！SWIFT 這幾年可沒有坐以待斃，它推出了 SWIFT GPI 追蹤與 ISO 20022 報文升級，讓很多主要貨幣走廊的匯款速度從三天大幅縮短到幾十分鐘甚至幾分鐘，而且它手上握著全球超過一萬一百家金融機構的既得網路效應，銀行換系統的轉換成本極高。",
    },
    {
        "id": "c7_03", "chapter": "ch7", "speaker": "meow", "emotion": "shocked",
        "visual_kind": "broll", "visual_ref": "broll_phone_trading",
        "visual_params": {"tag": "最強變數 ｜ 美元穩定幣已成為事實上的跨境現金", "caption": "USDT 與 USDC 在 Tron、Solana、Base 上每天結算數百億美元"},
        "text": "第二位、也是我覺得對 XRP 威脅最大的對手，就是美元穩定幣 USDT 跟 USDC！在新興市場、跨境電商與中小企業貿易裡，大家現在直接用 Tron、Solana 或 Base 鏈轉 USDC 跟 USDT，一樣幾秒鐘到帳、手續費幾分錢，而且完全沒有匯率波動風險，根本不需要經過一個會漲會跌的第三方橋接代幣。這就是為什麼瑞波自己也不得不火速推出 RLUSD 迎戰！",
    },
    {
        "id": "c7_04", "chapter": "ch7", "speaker": "woof", "emotion": "explain",
        "visual_kind": "broll", "visual_ref": "broll_3d_wallstreet",
        "visual_params": {"tag": "第三與第四對手 ｜ 摩根大通私有鏈與央行數位貨幣", "caption": "大型華爾街銀行與央行正嘗試自建封閉式代幣化存款網路"},
        "text": "第三跟第四路對手，則是摩根大通 Kinexys 這類華爾街銀行自建的代幣化存款私鏈，以及各國央行合作的批發型央行數位貨幣實驗，像是多邊央行數位貨幣橋 mBridge。大銀行心裡最想做的，當然是把利潤留在自家圍牆裡面。不過私鏈有個天生短板：摩根大通的鏈沒辦法隨便連到巴西或菲律賓的小銀行，所以中立公共結算層依然有生存縫隙。",
    },
    {
        "id": "c7_05", "chapter": "ch7", "speaker": "meow", "emotion": "excited",
        "visual_kind": "canvas", "visual_ref": "xrp_tech_evolution_stack",
        "visual_params": {
            "title": "XRPL 2024–2025 生態反擊四層架構堆疊",
            "layers": [
                {"year": "2012 年起", "name": "底層：XRPL 原生高速帳本 ＋ 內建訂單簿 DEX", "desc": "3–5 秒結算、12 年以上零停機穩定運行紀錄"},
                {"year": "2024 年 3 月", "name": "流動性層：XLS-30 原生自動化造市商（AMM）上線", "desc": "將鏈上流動性池與原生訂單簿整合，讓持幣者可提供雙邊流動性"},
                {"year": "2024 年 12 月", "name": "美元資產層：RLUSD 企業級合規穩定幣全球上線", "desc": "NYDFS 監管背書，補足 XRPL 機構級美元清算與抵押資產"},
                {"year": "2025 年 6 月 30 日", "name": "智能合約層：XRPL EVM Sidechain 主網正式上線", "desc": "全面相容以太坊 Solidity 開發工具，以 XRP 作為跨鏈 Gas 費"},
            ],
        },
        "text": "面對四面夾擊，XRPL 生態在二零二四年到二零二五年也打出了一套非常明確的技術組合拳！首先在二零二四年三月，XRPL 主網正式啟動 XLS-30 原生自動化造市商 AMM，讓原本只有傳統訂單簿的鏈上 DEX 擁有了類似 Uniswap 的流動性池深度。接著二零二四年十二月推出合規穩定幣 RLUSD。然後在二零二五年六月三十日，最受開發者期待的「XRPL EVM 側鏈」主網正式上線！",
    },
    {
        "id": "c7_06", "chapter": "ch7", "speaker": "woof", "emotion": "explain",
        "visual_kind": "studio", "visual_ref": "studio_dog_serious_cat_listen",
        "visual_params": {"badge": "EVM 側鏈意義", "lower": "補齊智能合約拼圖，讓以太坊生態開發者能直接遷移"},
        "text": "為什麼 XRPL EVM 側鏈這麼關鍵？因為過去十年，XRPL 為了維持支付帳本的極致安全與簡潔，故意不把複雜的圖靈完備智能合約塞進主網，結果代價就是 DeFi 鎖倉量遠遠落後以太坊和 Solana。現在透過獨立的 EVM 相容側鏈，主網繼續保持銀行最愛的純淨安全，同時以太坊開發者可以用原本熟悉的 Solidity 語言直接把借貸、衍生品與真實世界資產 RWA 協議搬過來，並使用橋接後的 XRP 當作 Gas 燃料！",
    },
    {
        "id": "c7_07", "chapter": "ch7", "speaker": "meow", "emotion": "serious",
        "visual_kind": "broll", "visual_ref": "broll_trading_heatmap",
        "visual_params": {"tag": "冷靜檢驗 ｜ 基礎設施蓋好了，開發者與資金會來嗎？", "caption": "技術上線只是起點，TVL、鏈上活躍度與 RWA 發行量才是真考卷"},
        "text": "當然，基礎設施蓋好了不代表人潮就會自動湧進來。現在市面上相容 EVM 的公鏈跟 Layer 2 多到數不清，XRPL 側鏈真正要證明的，是它能不能憑藉瑞波的機構人脈與 RLUSD 的合規優勢，把真實世界資產代幣化——例如國債、貨幣市場基金跟跨境貿易應收帳款——真正引流到這條鏈上，而不是又變成一條空蕩蕩的幽靈公路。",
    },

        {
        "id": "c7_08", "chapter": "ch7", "speaker": "woof", "emotion": "explain",
        "visual_kind": "studio", "visual_ref": "clip01_cat_welcome_dog_nod",
        "visual_params": {"badge": "機構合規元件", "lower": "XRPL 原生支援 DID 去中心化身分與合規資產發行功能"},
        "text": "還有一個很多散戶沒注意到、但華爾街法務超在意的細節：XRPL 在協議層陸續補上了去中心化身分識別 DID、授權信任線，以及針對受監管發行商設計的合規資產控制選項。這對純粹追求匿名的極客來說可能沒吸引力，但對想把美國國債、基金份額或企業票據搬上區塊鏈的合規金融機構而言，這些開箱即用的監管相容功能，正是它們評估公鏈時最先打勾的必要條件。",
    },

    # ======================== CHAPTER 8: INVESTOR FRAMEWORK & EVERGREEN WRAP ========================
    {
        "id": "c8_01", "chapter": "ch8", "speaker": "woof", "emotion": "explain",
        "visual_kind": "broll", "visual_ref": "broll_3d_bull_bear",
        "visual_params": {"tag": "CHAPTER 08 ｜ 穿越多輪牛熊的思考框架", "caption": "不喊單、不預測幣價，建立能用好幾年的獨立判斷清單"},
        "text": "走到最後一章，不管你是第一次聽說瑞波幣的新手，還是從二零一七年就一路看它起起伏伏的老玩家，我們想送給大家一套不管過了半年、一年還是下一輪牛熊都照樣管用的「XRP 五大核心評估框架」。先聲明，我們《幣圈報報》絕不喊單、也不做短期價格預測，我們只給你最鋒利的思考工具！",
    },
    {
        "id": "c8_02", "chapter": "ch8", "speaker": "meow", "emotion": "explain",
        "visual_kind": "canvas", "visual_ref": "xrp_investor_framework",
        "visual_params": {
            "title": "XRP 長青結構化評估表（順風催化劑 vs. 逆風風險）",
            "bull_title": "結構性順風（看多核心支撐）",
            "bull_points": [
                "司法清晰度護城河：2025/08 美國 SEC 官司落幕，掃清機構合規最大障礙",
                "12 年穩定零停機紀錄 ＋ 3–5 秒低費結算，具深厚金融品牌辨識度",
                "RLUSD 合規穩定幣 ＋ EVM 側鏈 ＋ 銀行託管，補齊企業與 RWA 基礎設施",
                "固定 1,000 億上限且鏈上託管公開透明，無無限增發稀釋",
            ],
            "bear_title": "結構性逆風（不可忽視的風險）",
            "bear_points": [
                "價值捕獲斷層：瑞波公司賺錢（軟體／託管／股權）不等於 XRP 必然大漲",
                "穩定幣替代競爭：USDT/USDC 與自家 RLUSD 可能分流純橋接代幣需求",
                "託管籌碼供給：每月淨釋出數億顆 XRP，需長期強勁真實需求消化",
                "DeFi 與 RWA 生態起步較晚，須面對以太坊與 Solana 激烈搶市",
            ],
        },
        "text": "第一題，也是最重要的一題：你一定要把「瑞波這家公司有多成功」跟「XRP 這顆代幣能捕獲多少價值」分開來看！這就像一家科技公司賣軟體、收託管費、賺美債利息賺得盆滿缽滿，受益最直接的是瑞波的股權股東；至於 XRP 代幣本身，必須靠鏈上交易量、機構流動性需求、EVM 側鏈 Gas 消耗以及現貨金融產品的配置需求，才能形成長期價值支撐。",
    },
    {
        "id": "c8_03", "chapter": "ch8", "speaker": "woof", "emotion": "serious",
        "visual_kind": "studio", "visual_ref": "studio_serious_analysis",
        "visual_params": {"badge": "核心問題 2 & 3", "lower": "看懂穩定幣競爭格局，並追蹤每月鏈上託管淨釋出量"},
        "text": "第二題，持續追蹤穩定幣到底是幫 XRPL 帶來活水，還是搶走 XRP 的橋接地位。你可以每隔一季去查公開的鏈上數據：看看 RLUSD 在 XRPL 主網上的發行量與轉帳筆數有沒有成長、XLS-30 AMM 的流動性池有沒有變深。第三題，定期檢查每個月一號的鏈上託管解鎖與重新鎖倉比例，了解市場每個月到底需要吸收多少淨供給。",
    },
    {
        "id": "c8_04", "chapter": "ch8", "speaker": "meow", "emotion": "explain",
        "visual_kind": "studio", "visual_ref": "clip04_cat_point_explain_dog_think",
        "visual_params": {"badge": "核心問題 4 & 5", "lower": "區分新聞稿備忘錄與真實清算量，並嚴守現貨配置紀律"},
        "text": "第四題，學會分辨「銀行簽署合作備忘錄的新聞稿」跟「真正跑在鏈上的清算交易量」。幣圈最容易被標題黨帶風向，看到某家大銀行名字跟瑞波一起出現，就幻想明天全世界的錢都要經過 XRP。學會看真實落地數據，就能避開九成的情緒追高。第五題，永遠記住資產配置的紀律：在加密世界裡，比特幣依然是最核心的數位價值儲存基石，任何競爭型公鏈或支付代幣都伴隨更高的商業競爭與波動風險，務必用現貨思維、控制倉位，絕不開高槓桿賭新聞消息！",
    },
    {
        "id": "c8_04b", "chapter": "ch8", "speaker": "woof", "emotion": "serious",
        "visual_kind": "canvas", "visual_ref": "xrp_kinetic_quote",
        "visual_params": {
            "kicker": "新手實戰防呆 ｜ 轉帳 XRP 必看的 Destination Tag",
            "quote": "「把 XRP 轉進中心化交易所時，除了地址，務必正確填寫 Destination Tag（目的地標籤）！」",
            "sub": "多數交易所共用同一個 XRP 主地址，靠 Tag 辨識用戶帳戶；漏填可能導致入帳延誤甚至需人工申訴找回",
            "source": "幣圈報報長青安全提醒：大額轉帳前務必先做小額測試",
        },
        "text": "在收尾之前，我還要送給所有實際操作過、或未來打算操作 XRP 轉帳的朋友一個超級實用的長青防呆提醒：如果你要把 XRP 從個人冷錢包轉進任何一家中心化交易所，千萬不能只複製錢包地址！因為大多數交易所會讓所有用戶共用同一個 XRP 儲值地址，專門靠一串叫做 Destination Tag、也就是目的地標籤的數字來分辨這筆錢屬於哪一位客戶。一旦漏填或填錯標籤，資金就會卡在交易所大水池裡，得花好幾天寫客服工單申訴。記得：大額轉帳前先轉一筆極小金額測試，這條鐵律永遠能救你一命！",
    },
    {
        "id": "c8_05", "chapter": "ch8", "speaker": "woof", "emotion": "warm",
        "visual_kind": "studio", "visual_ref": "studio_banter_laugh",
        "visual_params": {"badge": "總結觀點", "lower": "活過四輪牛熊的加密老將，靠的是實用定位與驚人韌性"},
        "text": "回頭看這三十多分鐘，你會發現 XRP 真的是一部活生生的加密金融演化史。二零一二年跟它同期的上百個早期山寨幣，九成九早就消失在歷史灰燼裡了；但 XRP 靠著清晰的跨境金融定位、十二年如一日穩定運行的 XRPL 帳本，硬生生扛過了長達四年半的美國監管大戰，現在還帶著 RLUSD 跟 EVM 側鏈繼續迎戰下一個十年。",
    },
    {
        "id": "c8_06", "chapter": "ch8", "speaker": "meow", "emotion": "warm",
        "visual_kind": "studio", "visual_ref": "clip06_duo_outro_wave",
        "visual_params": {"badge": "幣圈報報 ｜ 感謝收看", "lower": "留言告訴我們：你看好 XRP 的機構路線，還是覺得穩定幣會贏？"},
        "text": "無論你最後選擇看好它的合規護城河，還是對它的籌碼與穩定幣競爭保持謹慎，只要你能用今天這套框架獨立判斷，而不是跟著網路喊單起舞，這支影片就值回票價了！歡迎在底下留言告訴我們你的看法，也別忘了按讚、訂閱《幣圈報報》，並把這支深度解析分享給對 XRP 好奇的朋友。我是以太喵，旁邊是比特汪，我們下一支《加密貨幣深入介紹》見，掰掰！",
    },
]

# Companion 9:16 Shorts (38-42s) — ZERO overlap, <=16 chars phrase-boundary verbatim cues
SHORTS_BEATS: list[dict[str, Any]] = [
    {
        "id": "sh_01", "speaker": "meow", "emotion": "shocked",
        "visual_kind": "shorts_canvas", "visual_ref": "xrp_shorts_hook",
        "text": "打了四年半SEC世紀官司，為什麼銀行愛用瑞波，散戶卻對XRP吵翻天？",
    },
    {
        "id": "sh_02", "speaker": "woof", "emotion": "explain",
        "visual_kind": "shorts_canvas", "visual_ref": "xrp_shorts_swift",
        "text": "傳統SWIFT跨國匯款要等三到五天，XRPL不用挖礦，靠節點投票三秒結算，手續費幾乎歸零！",
    },
    {
        "id": "sh_03", "speaker": "meow", "emotion": "serious",
        "visual_kind": "shorts_canvas", "visual_ref": "xrp_shorts_paradox",
        "text": "但爭議也很真實：瑞波靠鎖倉掌握龐大籌碼，還推出自家美元穩定幣RLUSD，公司賺錢不等於幣價必漲！",
    },
    {
        "id": "sh_04", "speaker": "woof", "emotion": "warm",
        "visual_kind": "shorts_cta", "visual_ref": "xrp_shorts_cta",
        "text": "技術、鎖倉與官司落幕全解析，點擊下方關聯影片看完整版，順手訂閱《幣圈報報》！",
    },
]

SHORTS_PHRASE_CUES: dict[str, list[str]] = {
    "sh_01": [
        "打了四年半SEC世紀官司，",
        "為什麼銀行愛用瑞波，",
        "散戶卻對XRP吵翻天？",
    ],
    "sh_02": [
        "傳統SWIFT跨國匯款",
        "要等三到五天，",
        "XRPL不用挖礦，",
        "靠節點投票三秒結算，",
        "手續費幾乎歸零！",
    ],
    "sh_03": [
        "但爭議也很真實：",
        "瑞波靠鎖倉掌握龐大籌碼，",
        "還推出自家美元穩定幣RLUSD，",
        "公司賺錢不等於幣價必漲！",
    ],
    "sh_04": [
        "技術、鎖倉與官司落幕全解析，",
        "點擊下方關聯影片看完整版，",
        "順手訂閱《幣圈報報》！",
    ],
}

FORBIDDEN_META = ["鉤子", "hook", "先講結論", "注意聽", "聽到了嗎", "回顧一下"]
FORBIDDEN_LAOMO = ["老莫", "laomo", "Laomo"]
EP_RE = re.compile(r"\bEP\s*0?\d+\b", re.IGNORECASE)


def validate_script(repo_root: Path | None = None) -> dict[str, Any]:
    all_texts = [
        EPISODE_META["title"],
        EPISODE_META["shorts_title"],
        *EPISODE_META["tags"],
        *[c["title"] + " " + c["sub"] for c in CHAPTERS],
        *[b["text"] for b in MAIN_BEATS],
        *[b["text"] for b in SHORTS_BEATS],
    ]
    joined = "\n".join(all_texts)

    # 1. ZERO EP0x numbering
    ep_hits = EP_RE.findall(joined)
    assert not ep_hits, f"Forbidden EP numbering found: {ep_hits}"

    # 2. ZERO Laomo
    for w in FORBIDDEN_LAOMO:
        assert w.lower() not in joined.lower(), f"Forbidden Laomo reference: {w}"

    # 3. ZERO meta words
    for w in FORBIDDEN_META:
        assert w.lower() not in joined.lower(), f"Forbidden meta word: {w}"

    # 4. zh-TW voices ONLY
    for sp, v in VOICES.items():
        assert v.startswith("zh-TW-"), f"Non-zh-TW voice: {sp}={v}"
        assert "zh-CN" not in v, f"Forbidden zh-CN voice: {v}"

    # 5. ZERO duplicate B-roll assets
    used_brolls = [b["visual_ref"] for b in MAIN_BEATS if b["visual_kind"] == "broll"]
    assert len(used_brolls) == len(set(used_brolls)), f"Duplicate B-roll detected: {used_brolls}"
    if repo_root is not None:
        for bk in used_brolls:
            p = repo_root / BROLL_PATHS[bk]
            assert p.exists(), f"Missing B-roll file: {p}"

    # 6. ZERO back-to-back identical Canvas template types
    prev_canvas = None
    for b in MAIN_BEATS:
        if b["visual_kind"] == "canvas":
            assert b["visual_ref"] != prev_canvas, f"Back-to-back identical Canvas template: {b['id']} ({b['visual_ref']})"
            prev_canvas = b["visual_ref"]
        else:
            prev_canvas = None

    # 7. Shorts cues 100% verbatim & <= 16 chars
    for sb in SHORTS_BEATS:
        phrases = SHORTS_PHRASE_CUES[sb["id"]]
        assert "".join(phrases) == sb["text"].strip(), f"Shorts cue mismatch on {sb['id']}"
        for ph in phrases:
            assert len(ph) <= 16, f"Shorts cue > 16 chars ({len(ph)}): {ph}"

    total_chars = sum(len(b["text"]) for b in MAIN_BEATS)
    shorts_chars = sum(len(b["text"]) for b in SHORTS_BEATS)
    return {
        "zero_ep_numbering": True,
        "zero_laomo": True,
        "zero_meta_words": True,
        "zh_tw_voice_only": True,
        "zero_duplicate_assets": True,
        "zero_back_to_back_same_canvas": True,
        "main_beats": len(MAIN_BEATS),
        "main_chars": total_chars,
        "est_main_minutes": round(total_chars / 295.0 + 1.1, 1),
        "unique_brolls_used": len(used_brolls),
        "shorts_chars": shorts_chars,
        "est_shorts_sec": round(shorts_chars / 4.8 + 3.5, 1),
    }


if __name__ == "__main__":
    import json
    res = validate_script(Path("/workspace/daily-crypto-podcast-grokbot"))
    print(json.dumps(res, ensure_ascii=False, indent=2))
