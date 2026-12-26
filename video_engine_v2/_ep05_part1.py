#!/usr/bin/env python3
"""Part 1 (Cold Open + Chapters 1-5) of Book Deep Dive EP05: Layered Money."""

BEATS_PART1 = [
    # ==================== COLD OPEN (0:00 - 0:28) ====================
    {
        "id": "b01",
        "chapter": "cold_open",
        "speaker": "cat",
        "emotion": "shocked_roast",
        "sfx": "impact",
        "tts": "先問大家一個超扎心的問題：你現在打開手機網銀，看到裡面那串辛辛苦苦存下來的台幣或美金數字，你真的以為那些錢是實打實躺在你的保險箱裡嗎？如果我告訴你，你帳戶裡的存款，在金融學上其實只是銀行寫給你的一張「第二層欠條」，你會不會瞬間背後一涼？",
        "display_sub": "你以為手機網銀裡的存款，都是實打實躺在保險箱裡的錢嗎？在金融學上，它其實只是銀行寫給你的「第二層欠條」！",
        "shots": [
            {"type": "broll", "asset": "us_dollar_banknotes", "headline": "你的銀行存款，其實是「第二層欠條」？", "accent": [245, 158, 11]},
            {"type": "vtuber", "kicker": "好書深潛 EP05", "headline": "打開網銀看到的數字，真的是你的錢嗎？"},
            {"type": "html", "scene": "v9_funnel_cascade", "params": {
                "tag": "LAYERED MONEY｜貨幣金字塔", "accent": "#f59e0b",
                "headline": "《分層貨幣》揭開現代金融最殘酷的建築結構",
                "stages": [
                    {"title": "第一層 Layer 1（最終結算）", "value": "黃金／美債／比特幣", "sub": "沒有交易對手風險的底層硬資產", "color": "#f59e0b", "width_pct": 0.92},
                    {"title": "第二層 Layer 2（機構欠條）", "value": "商業銀行存款／穩定幣", "sub": "你每天在網銀看到的數字，本質是銀行負債", "color": "#38bdf8", "width_pct": 0.72},
                    {"title": "第三層 Layer 3（衍生通道）", "value": "交易所餘額／支付 App", "sub": "最方便流通，但交易對手風險最高", "color": "#f43f5e", "width_pct": 0.52},
                ],
                "verdict": "搞懂你的錢落在哪一層，才不會在擠兌時變韭菜！"
            }},
        ],
    },
    {
        "id": "b02",
        "chapter": "cold_open",
        "speaker": "dog",
        "emotion": "cheerful_laugh",
        "sfx": "whoosh",
        "tts": "哈哈哈，他喵的，難怪人家說《分層貨幣》聽起來很像甜點店的千層蛋糕，結果傳統銀行端出來的卻常常是「空氣千層派」！今天《好書深潛》第五集，我們就要帶你一口氣拆解前華爾街美債交易員尼克・巴提亞的經典神書《分層貨幣》，而且不光講書裡的 2021 年預言，還要直接對決 2025 到 2026 年的真實金融現況！",
        "display_sub": "《分層貨幣》聽起來像千層蛋糕，銀行端出來的卻是空氣千層派！今天帶你深潛經典原著，更要直球對決 2026 真實金融現況！",
        "shots": [
            {"type": "vtuber", "kicker": "以太喵 × 比特汪", "headline": "《分層貨幣》不只是千層蛋糕，而是財富生存地圖！"},
            {"type": "broll", "asset": "wallstreet_3d", "headline": "從 1252 年佛羅倫斯金幣，一路拆解到 2026 華爾街現貨 ETF", "accent": [56, 189, 248]},
        ],
    },

    # ==================== CHAPTER 1: 1252 佛羅倫斯金弗羅林 ====================
    {
        "id": "b03",
        "chapter": "ch1",
        "speaker": "cat",
        "emotion": "excited",
        "sfx": "chime",
        "tts": "歡迎回到幣圈報報《好書深潛》！我是以太喵！在正式進到書本第一章之前，我們先來認識一下這位作者尼克・巴提亞。他可不是那種只會喊口號的幣圈網紅，人家原本是在華爾街第一線操盤美國公債的資深交易員，現在則是南加州大學的金融學教授。",
        "display_sub": "作者尼克・巴提亞曾是華爾街第一線美國公債交易員，也是南加州大學金融學教授，從底層結算視角寫下這本神書！",
        "shots": [
            {"type": "vtuber", "kicker": "第一章｜認識作者與核心命題", "headline": "前華爾街美債交易員，為何寫出這本幣圈必讀神書？"},
            {"type": "broll", "asset": "nyse_columns", "headline": "從華爾街債市核心，重新解剖人類八百年貨幣史", "accent": [245, 158, 11]},
        ],
    },
    {
        "id": "b04",
        "chapter": "ch1",
        "speaker": "dog",
        "emotion": "confident",
        "sfx": "tick",
        "tts": "沒錯！所以這本 2021 年出版的《Layered Money 分層貨幣》，最厲害的地方在於他完全不用「幣圈必勝」的盲目信仰來洗腦你，而是用最冷靜的「資產負債表」跟「貨幣分層金字塔」幫你開天眼。讀完之後你會發現，過去八百年的金融史，其實都在重複同一套劇本！",
        "display_sub": "巴提亞不講盲目信仰，而是用冷靜的「資產負債表」與「分層金字塔」，帶你看見過去八百年不斷重演的金融劇本！",
        "shots": [
            {"type": "vtuber", "kicker": "書中核心方法論", "headline": "不用信仰洗腦，用「資產負債表」看穿八百年金融史"},
            {"type": "html", "scene": "v9_editorial_quote", "params": {
                "tag": "LAYERED MONEY｜2021 CLASSIC", "accent": "#facc15",
                "headline": "為什麼《分層貨幣》至今仍是幣圈必讀經典？",
                "kicker": "NIK BHATIA 核心視角",
                "quote": "「貨幣從來不是單一平面，而是一座層層堆疊的金字塔——越底層越安全，越高層越方便。」",
                "sub": "讀懂金字塔的每一層，就能看懂黃金、美元、穩定幣與比特幣的真實定位"
            }},
        ],
    },
    {
        "id": "b05",
        "chapter": "ch1",
        "speaker": "cat",
        "emotion": "excited",
        "sfx": "whoosh",
        "tts": "好啦，那我們直接翻開書裡第一章《Fiorino d'Oro 佛羅倫斯金幣》！巴提亞把時光機直接拉回西元 1252 年的義大利佛羅倫斯。當時歐洲各個城邦各自為政，每個地方鑄的銀幣金幣成色都不一樣，甚至很多國王缺錢時，就會偷偷在金幣裡混銅、把幣邊削薄來偷工減料。",
        "display_sub": "第一章回到 1252 年佛羅倫斯：當時歐洲各國常偷偷在金幣裡混銅、削薄偷料，唯有佛羅倫斯走出一條截然不同的路！",
        "shots": [
            {"type": "vtuber", "kicker": "第一章｜1252 佛羅倫斯金幣", "headline": "時光倒流八百年：為何各國金幣越鑄越縮水？"},
            {"type": "broll", "asset": "gold_bar", "headline": "中世紀貨幣亂象：君主缺錢就偷混雜質、稀釋含金量", "accent": [245, 158, 11]},
        ],
    },
    {
        "id": "b06",
        "chapter": "ch1",
        "speaker": "dog",
        "emotion": "cheerful_laugh",
        "sfx": "tick",
        "tts": "聽起來是不是跟現在手搖飲一樣？價格越賣越貴，結果杯子偷偷變小、冰塊還加到七分滿！不過佛羅倫斯當時幹了一件超級反人性的事：他們在 1252 年鑄造了一款純金三點五克的「弗羅林金幣」，並且立下鐵律——數百年來堅持不減重、不摻水、含金量永遠維持純金標準！",
        "display_sub": "佛羅倫斯在 1252 年鑄造 3.5 克純金「弗羅林金幣」，數百年堅持不減重、不摻水，硬生生鑄出全歐洲的信任！",
        "shots": [
            {"type": "vtuber", "kicker": "硬通貨的誕生", "headline": "數百年不縮水、不摻水：弗羅林金幣怎麼贏得全歐洲？"},
            {"type": "html", "scene": "v9_kpi_slam", "params": {
                "tag": "CHAPTER 1｜FIORINO D'ORO", "accent": "#f59e0b",
                "headline": "1252 年佛羅倫斯金弗羅林：歐洲第一代最強 Layer 1",
                "kpi_top": "標準純金重量（數百年不變）", "kpi_value": "3.5 克", "kpi_num": 3.5, "kpi_decimals": 1, "kpi_suffix": " g",
                "kpi_sub": "成為全歐洲跨國貿易公認的終極結算貨幣",
                "kpi_note": "書中定義：不依賴任何人承諾的「第一層貨幣」",
                "points": [
                    {"label": "發行年份", "val": "西元 1252 年佛羅倫斯共和國", "color": "#f59e0b"},
                    {"label": "最大護城河", "val": "堅持不稀釋純度，建立跨國共識", "color": "#10b981"},
                    {"label": "分層定位", "val": "無交易對手風險的 Layer 1 基石", "color": "#38bdf8"},
                ]
            }},
        ],
    },
    {
        "id": "b07",
        "chapter": "ch1",
        "speaker": "cat",
        "emotion": "serious_warning",
        "sfx": "whoosh",
        "tts": "結果這枚金弗羅林靠著「絕對不搞小動作」的硬派信用，直接變成了中世紀歐洲的「美元霸權」！不管你是在法國買紅酒、在德國買羊毛，只要掏出佛羅倫斯金幣，大家二話不說都收。在巴提亞的理論裡，這就是最標準的「第一層貨幣 Layer 1」——你拿到手的那一刻，交易就徹底結清，完全不需要相信任何銀行的承諾。",
        "display_sub": "巴提亞將金弗羅林定義為「第一層貨幣 Layer 1」：拿到手即完成最終結算，不依賴任何第三方的信用承諾！",
        "shots": [
            {"type": "vtuber", "kicker": "什麼是 Layer 1？", "headline": "拿到手就徹底結清，零交易對手風險的最終結算層"},
            {"type": "broll", "asset": "gold_vault_nara", "headline": "實體黃金的終極信任：沒有任何發行方會倒閉賴帳", "accent": [245, 158, 11]},
        ],
    },
    {
        "id": "b08",
        "chapter": "ch1",
        "speaker": "dog",
        "emotion": "shocked_drama",
        "sfx": "impact",
        "tts": "可是問題來了！黃金雖然穩到不行，但實際做生意超級不方便啊！想像一下，你今天是佛羅倫斯的大布商，要去比利時批貨，難道要扛著兩百公斤的金幣騎馬翻過阿爾卑斯山嗎？還沒走到一半，山賊看到你閃閃發光的馬車，大概比你還開心！",
        "display_sub": "但第一層貨幣有個致命痛點：扛著兩百公斤黃金跨國做生意，速度太慢、運費太高，半路還會被山賊打劫！",
        "shots": [
            {"type": "vtuber", "kicker": "Layer 1 的物理瓶頸", "headline": "扛兩百公斤黃金翻山越嶺？還沒做生意先被山賊劫走！"},
            {"type": "html", "scene": "v9_split_compare", "params": {
                "tag": "THE SCALING DILEMMA｜貨幣的兩難", "accent": "#f59e0b",
                "headline": "為什麼人類不能只靠「第一層黃金」過日子？",
                "left_color": "#10b981", "left_icon": "★", "left_title": "Layer 1 實體金幣的優勢", "left_kpi": "安全性 100%",
                "left_items": ["無交易對手風險，收到即結清", "不會因為銀行倒閉而歸零", "數百年不稀釋的硬通貨共識"],
                "right_color": "#f43f5e", "right_icon": "!", "right_title": "Layer 1 實體金幣的致命痛點", "right_kpi": "效率極低",
                "right_items": ["跨國搬運成本與搶劫風險極高", "很難切成極小面額買日常用品", "商業貿易爆發時，結算速度嚴重卡關"]
            }},
        ],
    },
    {
        "id": "b09",
        "chapter": "ch1",
        "speaker": "cat",
        "emotion": "excited",
        "sfx": "chime",
        "tts": "哈哈，這就是巴提亞在第一章埋下的神伏筆！他告訴我們：貨幣之所以會「分層」，從來不是因為銀行家想騙人，而是因為商業文明為了同時追求「底層安全」與「高層效率」，必然會演化出來的架構！各位先把這個畫面記在心裡，因為七百年後比特幣遇到的擴容難題，跟 1252 年的金幣一模一樣！",
        "display_sub": "書中核心洞見：貨幣之所以「分層」，是為了兼顧底層安全與高層效率——這跟七百年後比特幣的難題一模一樣！",
        "shots": [
            {"type": "vtuber", "kicker": "跨時代神伏筆", "headline": "安全 vs. 效率：八百年前的黃金難題，正是今日比特幣的縮影"},
            {"type": "broll", "asset": "broll3_vault", "headline": "底層守住安全，高層追求流通：分層貨幣正式揭開序幕", "accent": [56, 189, 248]},
        ],
    },

    # ==================== CHAPTER 2: 匯票、安特衛普與 1609 阿姆斯特丹銀行 ====================
    {
        "id": "b10",
        "chapter": "ch2",
        "speaker": "dog",
        "emotion": "confident",
        "sfx": "whoosh",
        "tts": "接著進入第二章《分層貨幣的崛起》！既然扛黃金出門太危險，聰明的義大利商人——特別是大名鼎鼎的美第奇家族——就發明了一種改變人類金融史的黑科技，叫做「匯票」，英文是 Bill of Exchange！",
        "display_sub": "第二章：為了不再扛黃金冒險，義大利商人發明了金融史黑科技——「匯票（Bill of Exchange）」！",
        "shots": [
            {"type": "vtuber", "kicker": "第二章｜第二層貨幣誕生", "headline": "不想扛黃金？美第奇家族把「欠條」變成了新貨幣！"},
            {"type": "html", "scene": "v9_checklist_cards", "params": {
                "tag": "CHAPTER 2｜BILLS OF EXCHANGE", "accent": "#38bdf8",
                "headline": "一張「匯票」如何把黃金變成第二層貨幣？",
                "cards": [
                    {"num": "01", "title": "原地存金幣", "desc": "佛羅倫斯商人在本地錢莊存入 100 枚金弗羅林，換取一張蓋章匯票", "badge": "黃金留在原地", "color": "#f59e0b"},
                    {"num": "02", "title": "輕裝跨國飛奔", "desc": "只帶薄薄一張紙去比利時，就算遇上山賊也搶不走真正的黃金", "badge": "運送成本趨近於零", "color": "#38bdf8"},
                    {"num": "03", "title": "異地兌現結算", "desc": "抵達當地合作錢莊，憑匯票直接領取等值金幣完成跨國貿易", "badge": "Layer 2 信用誕生", "color": "#10b981"},
                ]
            }},
        ],
    },
    {
        "id": "b11",
        "chapter": "ch2",
        "speaker": "cat",
        "emotion": "excited",
        "sfx": "tick",
        "tts": "哇，等一下！大家有沒有發現這裡發生了一個超關鍵的質變？當你手裡拿著這張匯票的時候，你拿的已經不是黃金本身了，而是「對錢莊的債權憑證」——也就是白話說的「欠條」！黃金繼續乖乖躺在 Layer 1，而這張滿天飛的匯票，就成了人類史上第一代大規模流通的 Layer 2 第二層貨幣！",
        "display_sub": "關鍵質變：匯票不再是黃金本身，而是對錢莊的債權憑證——人類史上第一代 Layer 2 第二層貨幣就此誕生！",
        "shots": [
            {"type": "vtuber", "kicker": "質變時刻", "headline": "你手上的不再是黃金，而是對錢莊的「債權憑證」！"},
            {"type": "broll", "asset": "hong_kong_skyline", "headline": "跨國金融樞紐的雛形：信用憑證開始跑得比實體黃金更快", "accent": [56, 189, 248]},
        ],
    },
    {
        "id": "b12",
        "chapter": "ch2",
        "speaker": "dog",
        "emotion": "serious_analysis",
        "sfx": "whoosh",
        "tts": "更精彩的是到了 16 世紀，比利時的安特衛普交易所把匯票玩出了新高度！當時商人們發明了「貼現（Discounting）」——假設你手裡有一張三個月後才到期、面額一百枚金幣的欠條，但你現在急著用錢，就可以用九十八枚金幣賣給交易所裡的買家！",
        "display_sub": "16 世紀安特衛普交易所發明「貼現」：還沒到期的欠條可以打折提前換現金，現代利率與貨幣市場正式發芽！",
        "shots": [
            {"type": "vtuber", "kicker": "安特衛普的金融魔術", "headline": "欠條還沒到期也能變現金？「貼現」催生了現代利率！"},
            {"type": "html", "scene": "v9_versus_bars", "params": {
                "tag": "ANTWERP｜DISCOUNTING", "accent": "#38bdf8",
                "headline": "貼現魔術：一張三個月後到期的 100 金幣匯票值多少？",
                "bars": [
                    {"label": "到期兌付面額（三個月後）", "value": 100, "display": "100 金幣", "color": "#f59e0b", "note": "最終承諾金額"},
                    {"label": "安特衛普即時貼現價（今日現金）", "value": 98, "display": "98 金幣", "color": "#38bdf8", "note": "折價 2 枚＝時間價值＋違約風險溢價"},
                ],
                "verdict": "欠條可以自由轉手買賣的那一刻，現代「貨幣市場」就誕生了！"
            }},
        ],
    },
    {
        "id": "b13",
        "chapter": "ch2",
        "speaker": "cat",
        "emotion": "shocked_roast",
        "sfx": "tick",
        "tts": "喔！原來「時間就是金錢」這句話，真的是安特衛普商人算出來的！那個被扣掉的兩枚金幣，不就剛好包含了「等待三個月的利息」加上「擔心對方三個月後跑路的信用風險」嗎？一旦匯票能像現金一樣在市場上轉手買賣，商人們連去換回實體黃金都懶了！",
        "display_sub": "匯票折價隱含「時間利息＋違約風險」，一旦能像現金般轉手買賣，市場對第二層貨幣的依賴就回不去了！",
        "shots": [
            {"type": "vtuber", "kicker": "信用風險定價", "headline": "越容易跑路的欠條折價越狠——這就是現代利率的本質！"},
        ],
    },
    {
        "id": "b14",
        "chapter": "ch2",
        "speaker": "dog",
        "emotion": "confident",
        "sfx": "impact",
        "tts": "接著書裡迎來了第二章的最高潮：1609 年，荷蘭成立了大名鼎鼎的「阿姆斯特丹銀行」！當時荷蘭是海上馬車夫，全歐洲八百多種雜七雜八的金銀幣全湧進阿姆斯特丹，連老練的換錢商都被搞到頭昏眼花。於是阿姆斯特丹市政府拍板：大家把各種金銀幣全部存進阿姆斯特丹銀行，銀行統一幫你記帳成標準的「銀行弗羅林存款」！",
        "display_sub": "1609 年阿姆斯特丹銀行成立：收進歐洲數百種雜亂硬幣，統一記帳為「銀行存款」，打造人類史上第一座準央行！",
        "shots": [
            {"type": "vtuber", "kicker": "1609 阿姆斯特丹銀行", "headline": "八百種硬幣太混亂？荷蘭直接打造史上第一座「準央行」！"},
            {"type": "html", "scene": "v9_ledger_breakdown", "params": {
                "tag": "BANK OF AMSTERDAM｜1609", "accent": "#f59e0b",
                "headline": "阿姆斯特丹銀行的資產負債表：原本 100% 儲備的完美神話",
                "center_val": "100%", "center_label": "早期純金銀儲備",
                "slices": [
                    {"label": "金庫實體金銀幣（資產）", "pct": 100, "color": "#f59e0b"},
                ],
                "rows": [
                    {"label": "資產端（Assets）", "value": "實體金銀幣", "desc": "各國商人存入的真金白銀（Layer 1）", "color": "#f59e0b"},
                    {"label": "負債端（Liabilities）", "value": "銀行弗羅林存款", "desc": "發給商人的記帳憑證（Layer 2）", "color": "#38bdf8"},
                    {"label": "早期鐵律", "value": "嚴禁挪用放貸", "desc": "因此信用極高，存款甚至比實體金幣更有溢價！", "color": "#10b981"},
                ]
            }},
        ],
    },
    {
        "id": "b15",
        "chapter": "ch2",
        "speaker": "cat",
        "emotion": "shocked_roast",
        "sfx": "impact",
        "tts": "聽起來超棒對不對？百分之百儲備、絕不挪用客戶資產！但各位常看我們頻道的老觀眾一定已經猜到結局了——只要把一大堆錢鎖在同一個中心化金庫裡，人性遲早會手癢！阿姆斯特丹銀行後來到底幹了什麼事？",
        "display_sub": "只要把巨額資產鎖在中心化金庫裡，人性遲早會手癢！阿姆斯特丹銀行這個百年神話，最後是怎麼崩盤的？",
        "shots": [
            {"type": "vtuber", "kicker": "中心化的宿命", "headline": "100% 儲備神話破滅！人性一旦手癢會發生什麼事？"},
            {"type": "broll", "asset": "broll1_shatter", "headline": "當秘密挪用曝光，百年金融帝國一夕之間擠兌崩塌", "accent": [244, 63, 94]},
        ],
    },
    {
        "id": "b16",
        "chapter": "ch2",
        "speaker": "dog",
        "emotion": "serious_analysis",
        "sfx": "tick",
        "tts": "被你料中了！阿姆斯特丹銀行後來先是暫停了隨意提領實體黃金的窗口，讓大家只能靠轉帳結算；更致命的是，他們竟然偷偷把金庫裡的儲備挪用出去，借給了當時陷入戰爭泥淖的荷蘭東印度公司（VOC）跟市政府！等到 1790 年代英荷戰爭打輸、秘密放貸曝光，銀行存款瞬間大暴跌，撐了近兩百年的阿姆斯特丹銀行就這樣轟然倒閉！",
        "display_sub": "阿姆斯特丹銀行秘密挪用儲備借給荷蘭東印度公司，戰爭失利後虧空曝光，撐了近兩百年的金融神話就此擠兌破產！",
        "shots": [
            {"type": "vtuber", "kicker": "史上第一次央行式擠兌", "headline": "偷挪客戶儲備去救大企業！是不是像極了四百年後的 FTX？"},
            {"type": "html", "scene": "v9_split_compare", "params": {
                "tag": "HISTORY RHYMES｜歷史總是押韻", "accent": "#f43f5e",
                "headline": "從 1790 阿姆斯特丹銀行到 2022 FTX：一樣的劇本！",
                "left_color": "#f59e0b", "left_icon": "1790", "left_title": "阿姆斯特丹銀行崩盤", "left_kpi": "秘密借給 VOC",
                "left_items": ["號稱 100% 實體金銀儲備", "暗中挪用儲備放貸給荷蘭東印度公司", "帳目不透明，消息曝光瞬間信用歸零"],
                "right_color": "#f43f5e", "right_icon": "2022", "right_title": "現代中心化交易所暴雷", "right_kpi": "挪用客戶存款",
                "right_items": ["號稱 1:1 託管用戶加密資產", "暗中挪用去補關聯機構黑洞", "只要是中心化 Layer 2，就永遠存在挪用誘惑"]
            }},
        ],
    },
    {
        "id": "b17",
        "chapter": "ch2",
        "speaker": "cat",
        "emotion": "warm_cta",
        "sfx": "whoosh",
        "tts": "天啊，四百年前的荷蘭人就在演 FTX 挪用客戶資金去救 Alameda 的戲碼！巴提亞在書裡寫這段真的太神了，他等於用歷史告訴我們：只要把第一層硬資產交給中心化機構保管、換成第二層欠條，這個「透明與信任的脆弱點」就永遠不會消失！",
        "display_sub": "四百年前的阿姆斯特丹銀行，早就預演了現代中心化機構挪用資產的劇本——第二層欠條永遠藏著信任弱點！",
        "shots": [
            {"type": "vtuber", "kicker": "第二章啟示", "headline": "太陽底下沒有新鮮事：中心化託管的脆弱點四百年不變"},
        ],
    },

    # ==================== CHAPTER 3: 英格蘭銀行到 1913 聯準會 ====================
    {
        "id": "b18",
        "chapter": "ch3",
        "speaker": "dog",
        "emotion": "confident",
        "sfx": "chime",
        "tts": "好，接著我們把鏡頭從荷蘭切到英國，進入書裡的第三章《中央銀行》跟第四章《聯邦準備系統》！1694 年，英國國王因為打仗缺錢，批准成立了「英格蘭銀行」。以前是倫敦的金匠收你的黃金、給你一張「金匠收據」；英格蘭銀行直接把這件事國家化，開始大量發行印著面額的「英格蘭銀行鈔票」！",
        "display_sub": "第三、四章：1694 年英格蘭銀行成立，把私人金匠收據國家化，正式開啟「中央銀行＋紙鈔」的新時代！",
        "shots": [
            {"type": "broll", "asset": "bank_of_england", "headline": "1694 年英格蘭銀行成立：現代中央銀行的真正起點", "accent": [56, 189, 248]},
            {"type": "vtuber", "kicker": "第三章｜中央銀行誕生", "headline": "從金匠收據變成國家紙鈔：為什麼銀行敢印比黃金還多的鈔票？"},
        ],
    },
    {
        "id": "b19",
        "chapter": "ch3",
        "speaker": "cat",
        "emotion": "serious_warning",
        "sfx": "tick",
        "tts": "而且這裡開始出現「部分準備金制度」啦！銀行發現，存一百公斤黃金進來的人，平常根本不會同一天跑來把黃金全領光，頂多只有一兩成的人會來換黃金。於是銀行就大膽印出五倍、十倍的紙鈔借出去收利息！平時大家相安無事，但只要哪天傳出風聲說銀行要倒了，所有存戶衝去銀行門口排隊領黃金，銀行就立刻死給你看！",
        "display_sub": "「部分準備金」讓銀行印出遠超黃金儲備的紙鈔與存款——平時賺爆利息，一旦爆發恐慌擠兌就會瞬間崩盤！",
        "shots": [
            {"type": "vtuber", "kicker": "部分準備金的秘密", "headline": "金庫只有 10% 黃金，卻敢印 100% 欠條？平時沒事，擠兌必死！"},
            {"type": "html", "scene": "v9_versus_bars", "params": {
                "tag": "FRACTIONAL RESERVE｜部分準備金", "accent": "#f43f5e",
                "headline": "銀行敢印超額欠條的賭注：大家不會同一天來領錢",
                "bars": [
                    {"label": "銀行發出的所有存款欠條（Layer 2 總額）", "value": 100, "display": "100%", "color": "#f43f5e", "note": "存戶在網銀看到的全部餘額"},
                    {"label": "金庫裡實際隨時可兌現的底層準備金", "value": 10, "display": "約 10%", "color": "#f59e0b", "note": "其餘全被拿去放貸或買債券賺利息"},
                ],
                "verdict": "只要超過一成人同時擠兌，商業銀行就得求救央行！"
            }},
        ],
    },
    {
        "id": "b20",
        "chapter": "ch3",
        "speaker": "dog",
        "emotion": "serious_analysis",
        "sfx": "whoosh",
        "tts": "這就是書裡講的「最後貸款人（Lender of Last Resort）」概念！為了防止一家商業銀行倒閉引發火燒連環船，英格蘭銀行學會了一招：在危機爆發時，由中央銀行印出緊急流動性去救那些暫時周轉不靈的銀行。結果層級又多了一層——黃金在第一層，央行的鈔票與準備金在第二層，商業銀行的存款被推到了第三層！",
        "display_sub": "為防止擠兌引發火燒連環船，央行化身「最後貸款人」印鈔救市，貨幣金字塔也正式長出第三層結構！",
        "shots": [
            {"type": "vtuber", "kicker": "最後貸款人誕生", "headline": "商業銀行快倒了怎麼辦？央行跳出來印鈔救火！"},
            {"type": "broll", "asset": "federal_reserve_eccles_building", "headline": "1913 年美國聯準會成立：把這套央行分層模式推向全球巔峰", "accent": [56, 189, 248]},
        ],
    },
    {
        "id": "b21",
        "chapter": "ch3",
        "speaker": "cat",
        "emotion": "excited",
        "sfx": "tick",
        "tts": "沒錯！緊接著 1907 年美國爆發嚴重銀行恐慌，華爾街大老們跑到哲基爾島秘密開會，最後催生了 1913 年的「美國聯邦準備系統」，也就是我們每天在新聞上聽到的聯準會 Fed！巴提亞特別點出一個大家平常完全沒聽過、卻撐起整個美元帝國的關鍵系統——叫做 **Fedwire**！",
        "display_sub": "1913 年美國聯準會成立，更打造了鮮為人知卻撐起美元帝國的底層結算網——Fedwire！",
        "shots": [
            {"type": "vtuber", "kicker": "第四章｜美國聯準會與 Fedwire", "headline": "普通人完全進不去的 VIP 通道：Fedwire 到底是什麼？"},
            {"type": "broll", "asset": "federal_reserve_dallas", "headline": "聯準會系統內部：商業銀行之間的終極美元結算大動脈", "accent": [56, 189, 248]},
        ],
    },
    {
        "id": "b22",
        "chapter": "ch3",
        "speaker": "dog",
        "emotion": "confident",
        "sfx": "whoosh",
        "tts": "Fedwire 簡單來說，就是「只有大銀行才有資格開戶的聯準會內部轉帳系統」！你平常刷卡或轉帳給朋友，兩家銀行之間不是真的派運鈔車載現金過去，而是在聯準會的帳本上，把甲銀行的「聯準會準備金」扣掉一筆、加到乙銀行的帳上。你我普通老百姓，這輩子都不可能直接在聯準會開戶！",
        "display_sub": "Fedwire 是只有銀行能用的聯準會專屬結算系統；普通老百姓這輩子都沒資格碰底層準備金，只能用銀行給的次級帳戶！",
        "shots": [
            {"type": "vtuber", "kicker": "誰有資格碰第一層？", "headline": "銀行之間用聯準會準備金結算，普通人卻只能被擋在門外！"},
            {"type": "html", "scene": "v9_funnel_cascade", "params": {
                "tag": "CHAPTER 4｜THE FED PYRAMID", "accent": "#38bdf8",
                "headline": "1913–1971 聯準會時代的經典「四層貨幣金字塔」",
                "stages": [
                    {"title": "Layer 1（最底層基石）", "value": "實體黃金", "sub": "各國央行與聯準會金庫裡的終極儲備", "color": "#f59e0b", "width_pct": 0.94},
                    {"title": "Layer 2（央行發行）", "value": "聯準會準備金 & 美元紙鈔", "sub": "透過 Fedwire 僅限銀行之間結算", "color": "#38bdf8", "width_pct": 0.78},
                    {"title": "Layer 3（商業銀行）", "value": "一般人的銀行存款", "sub": "我們每天網銀看到的數字，屬於商業銀行負債", "color": "#a855f7", "width_pct": 0.62},
                    {"title": "Layer 4（金融衍生）", "value": "信用卡／貨幣基金／支票", "sub": "最貼近日常消費，但離底層資產最遠", "color": "#f43f5e", "width_pct": 0.46},
                ],
                "verdict": "你以為你在用黃金或央行錢？其實你早就站在第三、第四層！"
            }},
        ],
    },
    {
        "id": "b23",
        "chapter": "ch3",
        "speaker": "cat",
        "emotion": "warm_cta",
        "sfx": "chime",
        "tts": "看到這張金字塔有沒有覺得腦袋瞬間通電？原來我們平常以為的「存錢」，根本從頭到尾都在第三層晃悠！如果聽到這裡你已經覺得《分層貨幣》把你過去對銀行跟聯準會的迷思一次打通，別忘了先幫幣圈報報按下訂閱跟開啟小鈴鐺，因為接下來 1971 年「黃金被一腳踢出金字塔」的那一幕，才是徹底改寫你我薪水購買力的真正大爆炸！",
        "display_sub": "看到這張金字塔是不是瞬間打通任督二脈？記得先訂閱「幣圈報報」開啟小鈴鐺，接下來 1971 年黃金退場才是最大震撼彈！",
        "shots": [
            {"type": "vtuber", "kicker": "訂閱幣圈報報", "headline": "這張金字塔打通你的金融任督二脈了嗎？下一章更震撼！"},
        ],
    },

    # ==================== CHAPTER 4: 1944 布雷頓森林到 1971 尼克森衝擊 ====================
    {
        "id": "b24",
        "chapter": "ch4",
        "speaker": "dog",
        "emotion": "shocked_drama",
        "sfx": "impact",
        "tts": "好戲上場！翻開書裡第五章《Retiring Gold 讓黃金退休》！二次世界大戰快結束前的 1944 年，44 個同盟國齊聚美國新罕布夏州的布雷頓森林，簽下了一紙改變全人類命運的協議：全球貨幣全部掛鉤美元，而美國政府拍胸脯保證——每 35 美元，隨時可以找美國換回 1 盎司純黃金！",
        "display_sub": "第五章：1944 年布雷頓森林體系確立——全球貨幣掛鉤美元，美國保證每 35 美元可兌換 1 盎司純黃金！",
        "shots": [
            {"type": "vtuber", "kicker": "第五章｜1944 布雷頓森林", "headline": "35 美元換 1 盎司黃金！美國拍胸脯接管全球金融霸權"},
            {"type": "broll", "asset": "washington_dc_timelapse", "headline": "二戰後的美國坐擁全球過半黃金，正式建立美元金本位秩序", "accent": [245, 158, 11]},
        ],
    },
    {
        "id": "b25",
        "chapter": "ch4",
        "speaker": "cat",
        "emotion": "shocked_roast",
        "sfx": "tick",
        "tts": "聽起來超霸氣對吧？結果到了 1960 年代，美國又是打越戰、又是搞大社會福利計畫，美元越印越多，印到法國總統戴高樂都看不下去了！法國直接派軍艦載著滿船的美元紙鈔開去紐約，大喊「少囉嗦，我要把這些紙通通換成真黃金運回巴黎！」",
        "display_sub": "1960 年代美國狂印美元打越戰，法國總統戴高樂直接派軍艦載著美元去紐約，要求全數換回實體黃金！",
        "shots": [
            {"type": "vtuber", "kicker": "史上最大宗「跨國擠兌」", "headline": "法國直接開軍艦來領黃金！美國金庫眼看就要被搬空！"},
            {"type": "html", "scene": "v9_curve_trajectory", "params": {
                "tag": "1944–1971｜GOLD DRAIN", "accent": "#f43f5e",
                "headline": "美元越印越多，美國黃金儲備遭到各國瘋狂擠兌",
                "points": [
                    {"x": 0.0, "y": 0.88, "label": "1945 戰後巔峰"},
                    {"x": 0.35, "y": 0.72, "label": "1958 貿易逆差"},
                    {"x": 0.68, "y": 0.42, "label": "1965 法國運金"},
                    {"x": 1.0, "y": 0.16, "label": "1971 黃金窗口關閉"},
                ]
            }},
        ],
    },
    {
        "id": "b26",
        "chapter": "ch4",
        "speaker": "dog",
        "emotion": "cheerful_laugh",
        "sfx": "impact",
        "tts": "於是 1971 年 8 月 15 日晚上，美國總統尼克森上了全國電視，一臉嚴肅地宣布：「為了捍衛美元穩定，我們決定『暫時』關閉美元兌換黃金的窗口！」哈哈哈，各位聽聽那個「暫時」兩個字——從 1971 年到今天 2026 年，一「暫時」就超過五十五年！簡直像極了我們幣圈人睡前說「我就看五分鐘 K 線」，結果一看看到天亮！",
        "display_sub": "1971 年 8 月 15 日尼克森宣布「暫時」關閉黃金兌換窗口——結果一暫時就是 55 年，全球正式進入純法幣時代！",
        "shots": [
            {"type": "broll", "asset": "white_house", "headline": "1971.08.15 尼克森衝擊：「暫時」脫鉤黃金，一關就是半世紀", "accent": [244, 63, 94]},
            {"type": "vtuber", "kicker": "史上最久的「暫時」", "headline": "說好「暫時」關閉黃金窗口，結果關到 2026 年還沒開！"},
        ],
    },
    {
        "id": "b27",
        "chapter": "ch4",
        "speaker": "cat",
        "emotion": "serious_warning",
        "sfx": "whoosh",
        "tts": "好啦，笑歸笑，接下來這段是整本《分層貨幣》最核心、價值十萬塊的關鍵洞察！大家一定要豎起耳朵聽：1971 年黃金被一腳踢出貨幣金字塔之後，全球美元體系的「第一層 Layer 1 寶座」空出來了——請問是誰坐上了這個寶座？",
        "display_sub": "全書含金量最高的一問：1971 年黃金退位後，究竟是誰坐上了現代美元金字塔的「Layer 1 寶座」？",
        "shots": [
            {"type": "vtuber", "kicker": "全書最核心洞察", "headline": "黃金退位後，誰坐上了現代金融金字塔的第一層寶座？"},
            {"type": "broll", "asset": "us_treasury_building", "headline": "答案不是鈔票，而是「美國國債（U.S. Treasuries）」與央行準備金！", "accent": [245, 158, 11]},
        ],
    },
    {
        "id": "b28",
        "chapter": "ch4",
        "speaker": "dog",
        "emotion": "serious_analysis",
        "sfx": "impact",
        "tts": "巴提亞給出了一個讓無數華爾街新手拍案叫絕的答案：坐上現代美元金字塔 **Layer 1 第一層寶座的，是「美國國債（U.S. Treasuries）」加上「聯準會準備金」**！因為沒有黃金了，全世界銀行、各國央行、大型基金最信任、流動性最好、違約風險最低的終極抵押品，就是美國財政部發行的國債！",
        "display_sub": "書中揭秘：黃金退休後，美國國債與聯準會準備金聯手坐上現代美元金字塔的 Layer 1 寶座，成為全球終極抵押品！",
        "shots": [
            {"type": "html", "scene": "v9_kpi_slam", "params": {
                "tag": "CHAPTER 5｜THE NEW LAYER 1", "accent": "#38bdf8",
                "headline": "後 1971 時代：美國國債正式篡位，取代黃金成為 Layer 1",
                "kpi_top": "現代美元金字塔新地基", "kpi_value": "U.S. DEBT",
                "kpi_sub": "美國國債（Treasuries）＋ 聯準會準備金",
                "kpi_note": "書中核心觀點：現代全球金融系統，其實是建立在美國政府的欠條上",
                "points": [
                    {"label": "Layer 1（新地基）", "val": "美國國債 & 聯準會準備金", "color": "#f59e0b"},
                    {"label": "Layer 2（銀行體系）", "val": "商業銀行存款 & 貨幣市場基金", "color": "#38bdf8"},
                    {"label": "最大隱患", "val": "地基本身就是「政府的負債」，必須靠舉債印鈔續命", "color": "#f43f5e"},
                ]
            }},
            {"type": "vtuber", "kicker": "華爾街債市真相", "headline": "你的安全地基，其實是美國政府印出來的「國家級欠條」！"},
        ],
    },
    {
        "id": "b29",
        "chapter": "ch4",
        "speaker": "cat",
        "emotion": "shocked_roast",
        "sfx": "tick",
        "tts": "等一下，仔細品一品這句話有多魔幻！以前的第一層黃金，是不欠任何人錢的「純資產」；結果 1971 年以後，整個地球的第一層地基，竟然換成了「美國政府的債務欠條」！這也順便解釋了，為什麼你在銀行存一百萬，銀行根本不會把你的鈔票鎖起來，而是立刻拿去買美國國債或放貸賺利差！",
        "display_sub": "以前第一層是純資產黃金，1971 年後卻換成「美國政府的欠條」；銀行收你存款，轉頭就拿去買美債或放貸！",
        "shots": [
            {"type": "vtuber", "kicker": "資產負債表魔術", "headline": "銀行帳戶不是保險箱！在銀行帳本上，你的存款叫做「負債」"},
            {"type": "html", "scene": "v9_ledger_breakdown", "params": {
                "tag": "BANKING ANATOMY｜銀行帳本真相", "accent": "#f43f5e",
                "headline": "2023 矽谷銀行（SVB）為何 48 小時就爆雷？用分層一眼看穿！",
                "center_val": "Layer 2", "center_label": "你的存款本質",
                "slices": [
                    {"label": "長天期美債＆放貸（資產）", "pct": 85, "color": "#38bdf8"},
                    {"label": "即時現金準備（資產）", "pct": 15, "color": "#10b981"},
                ],
                "rows": [
                    {"label": "你以為的銀行", "value": "保管箱", "desc": "以為我的錢乖乖躺在銀行金庫裡等我領", "color": "#94a3b8"},
                    {"label": "真實的銀行帳本", "value": "銀行欠你錢", "desc": "存款是銀行負債；銀行把錢全拿去買長債賺息差", "color": "#f59e0b"},
                    {"label": "利率飆升＋擠兌", "value": "48 小時爆雷", "desc": "長債帳面大虧、現金不夠付，Layer 2 欠條瞬間卡死！", "color": "#f43f5e"},
                ]
            }},
        ],
    },
    {
        "id": "b30",
        "chapter": "ch4",
        "speaker": "dog",
        "emotion": "serious_analysis",
        "sfx": "whoosh",
        "tts": "對！像 2023 年美國矽谷銀行（SVB）倒閉就是最血淋淋的教科書示範！矽谷銀行明明買的是「最安全的 Layer 1 美國國債」，但因為買的是長天期美債，碰到聯準會暴力升息導致債券市價暴跌，存戶一恐慌衝去領錢，第二層欠條就在 48 小時內直接卡死，最後還得靠聯準會緊急出手印鈔兜底！",
        "display_sub": "2023 矽谷銀行連買最安全的長天期美債都能 48 小時爆雷——只要是 Layer 2 欠條，就永遠躲不掉流動性擠兌！",
        "shots": [
            {"type": "vtuber", "kicker": "現實印證", "headline": "連買美債都能擠兌倒閉？這就是第二層欠條的宿命！"},
            {"type": "broll", "asset": "goldman_sachs_200_west_street", "headline": "商業銀行的商業模式，本質上就是借短放長的槓桿遊戲", "accent": [56, 189, 248]},
        ],
    },

    # ==================== CHAPTER 5: 歐洲美元、2008 金融海嘯與零利率時代 ====================
    {
        "id": "b31",
        "chapter": "ch5",
        "speaker": "cat",
        "emotion": "excited",
        "sfx": "chime",
        "tts": "接著我們翻開第六章《失修的美元大廈 Dollar in Disrepair》！這一章巴提亞聊到了一個九成散戶完全聽不懂、但卻主宰全球金融命脈的神秘名詞——叫做「歐洲美元」，英文是 Eurodollars！先聲明喔，它跟歐元一點關係都沒有！",
        "display_sub": "第六章揭開最神秘的影子金融怪物——「歐洲美元（Eurodollars）」，它跟歐元毫無關係，卻主宰全球美元流動性！",
        "shots": [
            {"type": "vtuber", "kicker": "第六章｜失修的美元大廈", "headline": "「歐洲美元」不是歐元！連聯準會都管不到的影子美元！"},
            {"type": "broll", "asset": "european_central_bank", "headline": "存在美國境外銀行的美元帳目，規模早已龐大到難以精算", "accent": [168, 85, 247]},
        ],
    },
    {
        "id": "b32",
        "chapter": "ch5",
        "speaker": "dog",
        "emotion": "serious_analysis",
        "sfx": "tick",
        "tts": "沒錯！「歐洲美元」其實就是**存在美國本土以外的銀行裡、以美元計價的存款與放貸**！最早是冷戰時期蘇聯怕美元存在美國會被凍結，乾脆存到倫敦跟巴黎的銀行。結果幾十年滾下來，倫敦、東京、新加坡、開曼群島的銀行每天都在憑空創造出幾十兆美元的「境外美元欠條」，完全不在美國聯準會的直接監管範圍內！",
        "display_sub": "歐洲美元是存在美國境外的美元存款與放貸，規模高達數十兆美元，成為連聯準會都看不清全貌的第三層影子美元！",
        "shots": [
            {"type": "vtuber", "kicker": "影子美元帝國", "headline": "冷戰蘇聯怕被凍結意外催生：全球境外銀行狂造影子美元！"},
            {"type": "html", "scene": "v9_funnel_cascade", "params": {
                "tag": "CHAPTER 6｜EURODOLLAR SHADOW", "accent": "#a855f7",
                "headline": "美元大廈越蓋越高：連聯準會都數不清到底有多少層！",
                "stages": [
                    {"title": "Layer 1（美國核心）", "value": "美債 & 聯準會準備金", "sub": "聯準會與財政部直接掌控的底層", "color": "#f59e0b", "width_pct": 0.90},
                    {"title": "Layer 2（美國本土銀行）", "value": "美國商業銀行存款", "sub": "受聯準會與 FDIC 直接監管", "color": "#38bdf8", "width_pct": 0.74},
                    {"title": "Layer 3（海外影子銀行）", "value": "歐洲美元 Eurodollars", "sub": "散落倫敦、東京、離岸中心的巨量境外美元信用", "color": "#a855f7", "width_pct": 0.58},
                ],
                "verdict": "2008 金融海嘯之所以一發不可收拾，就是因為第三層影子美元瞬間結冰！"
            }},
        ],
    },
    {
        "id": "b33",
        "chapter": "ch5",
        "speaker": "cat",
        "emotion": "shocked_roast",
        "sfx": "impact",
        "tts": "喔！難怪 2008 年雷曼兄弟一倒，全世界突然爆發「美元荒」！書裡把 2008 金融海嘯形容得超精準：平常大家都在第三層快樂借錢、加槓桿，結果雷曼一爆雷，銀行之間誰也不相信誰手上的抵押品，整個歐洲美元市場瞬間凍結！最後聯準會只好打開史無前例的印鈔機——也就是大家耳熟能詳的 QE 量化寬鬆！",
        "display_sub": "2008 雷曼倒閉讓全球影子美元瞬間結冰，聯準會被迫祭出史上首次 QE 量化寬鬆大印鈔來替整座金字塔續命！",
        "shots": [
            {"type": "broll", "asset": "wall_street_nyse_street", "headline": "2008 全球金融海嘯：信任瞬間蒸發，華爾街陷入美元流動性冰河期", "accent": [244, 63, 94]},
            {"type": "vtuber", "kicker": "2008 金融海嘯真相", "headline": "不是沒錢，是沒人相信別人的欠條！於是 QE 大印鈔來了！"},
        ],
    },
    {
        "id": "b34",
        "chapter": "ch5",
        "speaker": "dog",
        "emotion": "serious_analysis",
        "sfx": "tick",
        "tts": "更誇張的是到了 2020 年疫情爆發，全球央行聯手把利率壓到零、歐洲跟日本甚至出現超過十幾兆美元規模的「負利率公債」——也就是你借錢給政府，不但沒利息，到期還要倒貼錢！巴提亞在書裡感嘆：這代表「靠債務撐起來的美元金字塔」已經年久失修，只能靠不斷透支未來、稀釋普通人的購買力來維持表面平靜。",
        "display_sub": "2020 零利率與天量印鈔，讓巴提亞直言：建立在債務上的美元金字塔已年久失修，正不斷稀釋普通人的購買力！",
        "shots": [
            {"type": "broll", "asset": "jerome_powell", "headline": "每逢危機就降息印鈔救市，成了現代央行戒不掉的止痛藥", "accent": [244, 63, 94]},
            {"type": "vtuber", "kicker": "失修的美元大廈", "headline": "借錢給政府還要倒貼利息？法幣系統已經發出刺耳警訊！"},
        ],
    },
    {
        "id": "b35",
        "chapter": "ch5",
        "speaker": "cat",
        "emotion": "excited",
        "sfx": "chime",
        "tts": "聽到這裡大家應該能感受到那種窒息感了吧？一邊是 1252 年的黃金太重太慢，另一邊是 1971 年後的美債美元越印越膨脹、欠條越疊越高。難道全人類就沒有一種「既像黃金一樣不可隨意增發、又能像網路資訊一樣光速傳遍全球」的全新第一層貨幣嗎？嘿嘿，2009 年，那位神秘的男人帶著一份九頁白皮書登場了！",
        "display_sub": "黃金太重、法幣越印越薄，難道沒有兼顧硬通貨與數位光速的新 Layer 1 嗎？2009 年，中本聰帶著比特幣登場！",
        "shots": [
            {"type": "vtuber", "kicker": "時代的轉折點", "headline": "黃金太慢、法幣狂印——2009 年中本聰端出了什麼破局解答？"},
            {"type": "broll", "asset": "physical_bitcoin", "headline": "貨幣文藝復興：比特幣作為全新世代 Layer 1 正式登場！", "accent": [245, 158, 11]},
        ],
    },
]
