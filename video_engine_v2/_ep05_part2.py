#!/usr/bin/env python3
"""Part 2 (Chapters 6-10 + Shorts) of Book Deep Dive EP05: Layered Money."""

BEATS_PART2 = [
    # ==================== CHAPTER 6: 貨幣文藝復興與分層比特幣 ====================
    {
        "id": "b36",
        "chapter": "ch6",
        "speaker": "dog",
        "emotion": "confident",
        "sfx": "impact",
        "tts": "歡迎進入書裡第七章《貨幣文藝復興》與第八章《分層比特幣》！2009 年 1 月 3 日，中本聰在比特幣創世區塊裡寫下那句流芳百世的泰晤士報頭條：「財政大臣正處於實施第二輪銀行緊急援助的邊緣」。巴提亞在書裡盛讚：比特幣是人類自 1252 年佛羅倫斯金弗羅林以來，第一次重新擁有一個「沒有交易對手風險的原生數位第一層貨幣」！",
        "display_sub": "第七、八章：巴提亞盛讚比特幣是自 1252 年金弗羅林以來，人類首次重新擁有「零交易對手風險的原生數位 Layer 1」！",
        "shots": [
            {"type": "vtuber", "kicker": "第七章｜貨幣文藝復興", "headline": "比特幣不只是數位黃金，而是原生數位的「終極 Layer 1」！"},
            {"type": "broll", "asset": "asic_miner", "headline": "工作量證明與全球節點共識：不靠任何央行背書的最終結算層", "accent": [245, 158, 11]},
        ],
    },
    {
        "id": "b37",
        "chapter": "ch6",
        "speaker": "cat",
        "emotion": "excited",
        "sfx": "tick",
        "tts": "大家仔細對比一下就懂為什麼作者這麼激動了！黃金雖然沒有發行方，但你想驗證真假要拿火燒、想寄到美國要包貨機；美債雖然能電子轉帳，但它本質是政府的債務。只有比特幣同時做到了三件事：第一，總量兩千一百萬顆寫死在程式碼裡；第二，全地球任何角落每十分鐘就能完成不可逆的最終結算；第三，只要你把私鑰握在自己手裡，全世界沒有任何銀行能凍結或沒收！",
        "display_sub": "比特幣同時做到「2100 萬顆上限＋全球 10 分鐘最終結算＋自託管零對手風險」，完美接棒人類新世代 Layer 1！",
        "shots": [
            {"type": "html", "scene": "v9_checklist_cards", "params": {
                "tag": "CHAPTER 7｜BITCOIN AS LAYER 1", "accent": "#f59e0b",
                "headline": "書中定義：為什麼比特幣能成為新世代「第一層貨幣」？",
                "cards": [
                    {"num": "01", "title": "絕對稀缺上限", "desc": "2,100 萬顆發行曲線寫死在開源共識，不受任何央行印鈔稀釋", "badge": "超越黃金的可驗證稀缺", "color": "#f59e0b"},
                    {"num": "02", "title": "原生數位最終結算", "desc": "不需貨機運金條，每 10 分鐘在全球公開帳本完成不可逆清算", "badge": "跨國零國界結算", "color": "#38bdf8"},
                    {"num": "03", "title": "零交易對手風險", "desc": "只要自託管冷錢包私鑰，你的資產不是任何銀行的負債", "badge": "Not Your Keys, Not Your Coins", "color": "#10b981"},
                ]
            }},
            {"type": "broll", "asset": "cold_wallet_trezor", "headline": "自託管私鑰＝真正握有第一層資產，而非任何人的欠條", "accent": [16, 185, 129]},
        ],
    },
    {
        "id": "b38",
        "chapter": "ch6",
        "speaker": "dog",
        "emotion": "cheerful_laugh",
        "sfx": "whoosh",
        "tts": "不過呢，老觀眾這時候一定會舉手發問啦：「比特汪，比特幣主鏈每秒只能處理大概七筆交易，轉一次帳還要等十分鐘、牛市手續費貴到像搶劫，這樣怎麼拿去巷口買珍珠奶茶啦？」嘿嘿，巴提亞在第八章直接笑著說：問對了！你會拿一公斤的金條去巷口買珍奶嗎？不會嘛！第一層本來就不是給你買珍奶的，那是「第二層」的工作！",
        "display_sub": "比特幣主鏈太慢買不了珍奶？書中神回應：第一層本來就不是拿來買咖啡的，高頻支付是 Layer 2 的工作！",
        "shots": [
            {"type": "vtuber", "kicker": "第八章｜分層比特幣", "headline": "你會扛金條去買珍奶嗎？主鏈守安全，支付交給第二層！"},
            {"type": "broll", "asset": "mining_facility", "headline": "比特幣主鏈的使命是「終極安全與去中心化」，而非每秒十萬筆刷卡", "accent": [245, 158, 11]},
        ],
    },
    {
        "id": "b39",
        "chapter": "ch6",
        "speaker": "cat",
        "emotion": "excited",
        "sfx": "tick",
        "tts": "對！所以巴提亞在 2021 年這本書的第八章裡，把最大的篇幅跟期待都押在了「閃電網路（Lightning Network）」身上！閃電網路就像是比特幣這座金字塔上的高鐵第二層：兩個人先在主鏈開一條支付通道，接下來不管你轉一千次、一萬次一塊錢的微支付，都在鏈下毫秒級完成、手續費幾乎是零，最後要關通道時，再把淨額一次寫回比特幣第一層主鏈結算！",
        "display_sub": "巴提亞在 2021 年書中高度押寶「閃電網路」成為比特幣的 Layer 2 支付高鐵：鏈下毫秒微支付，最終回主鏈結算！",
        "shots": [
            {"type": "broll", "asset": "metaphor_l2_train", "headline": "書中藍圖：閃電網路如同比特幣上的支付高鐵，承載日常小額消費", "accent": [56, 189, 248]},
            {"type": "vtuber", "kicker": "2021 年書中推演", "headline": "鏈下秒轉、鏈上結算：巴提亞原本預想的比特幣分層藍圖"},
        ],
    },
    {
        "id": "b40",
        "chapter": "ch6",
        "speaker": "dog",
        "emotion": "serious_analysis",
        "sfx": "whoosh",
        "tts": "而且在書裡的第九章《央行數位貨幣 CBDC》，巴提亞當時在 2021 年做出了一個非常大膽的推演：他認為未來全球貨幣體系會演化成「多層並存」的格局——各國政府會加速推出自己的央行數位貨幣 CBDC，企圖把商業銀行邊緣化、直接讓民眾在央行開戶；而另一邊，比特幣搭配閃電網路會成為對抗央行過度監控的民間自由貨幣！",
        "display_sub": "書中第九章（2021 推演）：作者曾預期各國將加速推出 CBDC 央行數位貨幣，與「比特幣＋閃電網路」分庭抗禮！",
        "shots": [
            {"type": "vtuber", "kicker": "書中第九章推演", "headline": "2021 年作者預言：未來是「各國 CBDC」正面對決「比特幣閃電網路」？"},
            {"type": "html", "scene": "v9_editorial_quote", "params": {
                "tag": "BOOK PREDICTION｜2021 VIEW", "accent": "#38bdf8",
                "headline": "先記住作者 2021 年在書裡畫出的未來劇本",
                "kicker": "書中觀點界線提醒",
                "quote": "「書裡推演各國 CBDC 會快速崛起，而閃電網路將承擔比特幣的日常第二層支付。」",
                "sub": "但請注意：這只是 2021 年書裡的預測！接下來我們立刻切回 2025–2026 真實世界驗證！"
            }},
        ],
    },

    # ==================== CHAPTER 7: 書中預測 vs 2025-2026 真實世界（一）穩定幣 & 美債 ====================
    {
        "id": "b41",
        "chapter": "ch7",
        "speaker": "cat",
        "emotion": "shocked_roast",
        "sfx": "impact",
        "tts": "好！各位觀眾，現在請用力踩下煞車！前面一到六章我們講的，全部都是尼克・巴提亞在 2021 年《分層貨幣》書裡的理論與推演。接下來第七章跟第八章，我們要把「書中觀點」跟「2025 到 2026 年的真實世界運作」切得清清楚楚！因為現實金融市場這五年來，竟然走出了一條連作者當年都沒完全料到的超狂支線！",
        "display_sub": "重要界線！前面是 2021 書中理論，接下來直接切回 2025–2026 真實世界：現實市場走出了連作者都驚訝的超狂劇本！",
        "shots": [
            {"type": "vtuber", "kicker": "第七章｜書中預言 vs. 2026 現實", "headline": "先踩煞車！書裡說的跟 2026 真實世界，到底哪裡大翻轉？"},
            {"type": "broll", "asset": "us_capitol_dome", "headline": "2025–2026 真實世界現場：美國國會與華爾街改寫了貨幣分層劇本", "accent": [56, 189, 248]},
        ],
    },
    {
        "id": "b42",
        "chapter": "ch7",
        "speaker": "dog",
        "emotion": "shocked_drama",
        "sfx": "impact",
        "tts": "第一個超級大反轉就是 **CBDC 央行數位貨幣**！巴提亞在 2021 年寫書時，正值全球央行瘋狂研究 CBDC 的熱潮，所以書裡花了一整章警告大家小心數位美元 CBDC 的監控風險。但是拉回真實世界看看：美國在 2025 年 1 月直接由白宮簽署行政命令，明令禁止聯邦機構開發與推行美國 CBDC！",
        "display_sub": "反轉一：書中曾警告美國可能推出 CBDC，但現實中美國白宮已於 2025 年 1 月簽署行政命令，明令禁止開發美國 CBDC！",
        "shots": [
            {"type": "vtuber", "kicker": "現實衝擊 #1｜美國封殺 CBDC", "headline": "書裡擔心的數位美元 CBDC 沒來，美國反而直接立法封殺！"},
            {"type": "broll", "asset": "us_capitol_building", "headline": "美國政策轉向：拒絕央行直接發幣，改由民間合規穩定幣擴張美元霸權", "accent": [16, 185, 129]},
        ],
    },
    {
        "id": "b43",
        "chapter": "ch7",
        "speaker": "cat",
        "emotion": "excited",
        "sfx": "tick",
        "tts": "沒錯！美國國會後續更透過法案條文明確限制聯準會發行 CBDC（甚至設下至 2030 年的禁止門檻）。那問題來了：美國政府為什麼突然不需要自己發數位美元 CBDC 了？答案太精明了——因為他們發現，民間發行的「美元穩定幣」USDT 跟 USDC，早就幫美元打下全世界的江山了！",
        "display_sub": "美國為何不需要官辦 CBDC？因為民間美元穩定幣 USDT 與 USDC，早已替美元在鏈上打下全球江山！",
        "shots": [
            {"type": "vtuber", "kicker": "穩定幣的降維打擊", "headline": "與其政府花大錢做難用的 CBDC，不如直接招安民間穩定幣！"},
            {"type": "html", "scene": "v9_split_compare", "params": {
                "tag": "BOOK 2021 vs. REALITY 2026", "accent": "#10b981",
                "headline": "第一回合對決：2021 書中預測 vs. 2025–2026 真實世界",
                "left_color": "#94a3b8", "left_icon": "書", "left_title": "2021 年書中推演", "left_kpi": "CBDC 席捲全球",
                "left_items": ["預測主要國家央行加速推出官辦 CBDC", "央行直接向民眾發幣、邊緣化商業銀行", "穩定幣當時仍處灰色地帶、規模較小"],
                "right_color": "#10b981", "right_icon": "實", "right_title": "2025–2026 真實世界", "right_kpi": "穩定幣全面勝出",
                "right_items": ["2025.01 美國行政命令禁用 CBDC，國會立法限制", "2025.07 美國簽署《GENIUS Act》納管穩定幣", "USDT＋USDC 吃下逾八成市佔，成為全球鏈上美元"]
            }},
        ],
    },
    {
        "id": "b44",
        "chapter": "ch7",
        "speaker": "dog",
        "emotion": "confident",
        "sfx": "impact",
        "tts": "這就是 2025 年 7 月轟動全球金融圈的美國《**GENIUS Act 天才法案**》！法案直接規定：合規的美元穩定幣發行商，必須用高品質流動資產——核心就是短天期的美國國庫券（T-Bills）——進行一比一足額儲備！各位，快把剛剛學到的《分層貨幣》金字塔拿出來套用一下，你會起雞皮疙瘩！",
        "display_sub": "2025 年 7 月美國正式簽署《GENIUS Act》：要求合規美元穩定幣須以美國短天期國庫券（T-Bills）1:1 足額儲備！",
        "shots": [
            {"type": "vtuber", "kicker": "2025.07 GENIUS Act 關鍵意義", "headline": "用《分層貨幣》框架套進《天才法案》，你會瞬間起雞皮疙瘩！"},
            {"type": "broll", "asset": "ticker_board", "headline": "全球穩定幣資金瘋狂湧入美國短天期國庫券，改寫債市結構", "accent": [16, 185, 129]},
        ],
    },
    {
        "id": "b45",
        "chapter": "ch7",
        "speaker": "cat",
        "emotion": "shocked_roast",
        "sfx": "impact",
        "tts": "看看真實數據有多誇張！根據 Tether 官方揭露的 2025 年財報，光是 Tether 一家公司持有的美國國債總曝險就衝破了 **1,410 億美元**的歷史新高，2025 年單年淨利更是突破 100 億美元！而舊金山聯準銀行在 2026 年的報告也指出，USDT 加上 USDC 佔據了超過八成的穩定幣市場，成了美國國債最兇猛的新興大買家之一！",
        "display_sub": "真實數據震撼：Tether 2025 年底美債曝險衝破 1,410 億美元、年賺逾百億，USDT＋USDC 成了美債最猛大買家！",
        "shots": [
            {"type": "html", "scene": "v9_kpi_slam", "params": {
                "tag": "2025–2026 VERIFIED DATA｜美債新巨鯨", "accent": "#10b981",
                "headline": "穩定幣成了「蓋在 Layer 1 美債上的超級 Layer 2 美元」",
                "kpi_top": "Tether（USDT）美債曝險紀錄", "kpi_value": "$141B+", "kpi_num": 141, "kpi_prefix": "$", "kpi_suffix": "B+",
                "kpi_sub": "2025 單年淨利突破 100 億美元，超額儲備 63 億美元",
                "kpi_note": "資料來源：Tether 2025 財報 & 舊金山聯準銀行 2026 報告",
                "points": [
                    {"label": "Layer 1 底層儲備", "val": "美國短天期國庫券（T-Bills）", "color": "#f59e0b"},
                    {"label": "Layer 2 鏈上載體", "val": "USDT / USDC 全球 24 小時秒轉", "color": "#10b981"},
                    {"label": "雙雄市佔率", "val": "USDT + USDC 合計超過 80%", "color": "#38bdf8"},
                ]
            }},
            {"type": "vtuber", "kicker": "最魔幻的分層合體", "headline": "大家以為幣圈會打倒美元，結果穩定幣幫美債找到了數億新買家！"},
        ],
    },
    {
        "id": "b46",
        "chapter": "ch7",
        "speaker": "dog",
        "emotion": "cheerful_laugh",
        "sfx": "whoosh",
        "tts": "哈哈哈，這簡直是現代金融史上最神展開的陽謀！按照《分層貨幣》的語言翻譯：以前只有大銀行跟各國央行能買第一層美國國債；現在透過 USDT 跟 USDC，一個住在阿根廷、土耳其或東南亞的普通人，只要用手機收穩定幣，背後其實就是在替美國財政部買單！穩定幣就是**「以美國國債當 Layer 1、跑在公鏈上的超級 Layer 2 數位美元」**！",
        "display_sub": "用分層思維秒懂真相：穩定幣就是「以美債為 Layer 1、跑在區塊鏈上的超級 Layer 2 美元」，把美債賣給全球散戶！",
        "shots": [
            {"type": "vtuber", "kicker": "看懂美國的陽謀", "headline": "新興市場散戶用手機收 USDT，背後全在幫美國買國債！"},
            {"type": "broll", "asset": "phone_trading_btc", "headline": "手機一鍵收發美元穩定幣，徹底繞過傳統跨國電匯高牆", "accent": [56, 189, 248]},
        ],
    },

    # ==================== CHAPTER 8: 書中預測 vs 2025-2026 真實世界（二）現貨 ETF & 閃電網路 ====================
    {
        "id": "b47",
        "chapter": "ch8",
        "speaker": "cat",
        "emotion": "excited",
        "sfx": "chime",
        "tts": "好，穩定幣這條支線已經夠震撼了，接下來進入第八章——**2025 到 2026 年真實世界對《分層貨幣》的第二個超級大衝擊：華爾街比特幣現貨 ETF，以及閃電網路的真實處境！**",
        "display_sub": "第八章繼續直球對決 2026 現實：華爾街比特幣現貨 ETF 橫空出世，以及閃電網路與穩定幣的支付實戰結果！",
        "shots": [
            {"type": "vtuber", "kicker": "第八章｜現貨 ETF × 閃電網路現實", "headline": "貝萊德 IBIT 囤了 77 萬顆比特幣！這在分層貨幣裡算第幾層？"},
            {"type": "broll", "asset": "c9_wallstreet_etf_tides_3d", "headline": "華爾街萬億級傳統資金，透過現貨 ETF 浪潮大舉湧入比特幣", "accent": [245, 158, 11]},
        ],
    },
    {
        "id": "b48",
        "chapter": "ch8",
        "speaker": "dog",
        "emotion": "serious_analysis",
        "sfx": "tick",
        "tts": "大家想想看，巴提亞 2021 年出版《分層貨幣》的時候，美國證管會 SEC 根本還沒批准任何一檔比特幣現貨 ETF！結果 2024 年一月過關後，短短兩年到了 2025 年底至 2026 年，光是全球資產管理巨頭貝萊德（BlackRock）旗下的 **IBIT** 這一檔現貨 ETF，就狂掃超過 **77 萬顆比特幣**，創下人類 ETF 史上最快吸金紀錄！",
        "display_sub": "2021 書出版時還沒有現貨 ETF；但到了 2025 年底至 2026 年，光是貝萊德 IBIT 一檔就持有約 77 萬顆比特幣！",
        "shots": [
            {"type": "broll", "asset": "nasdaq_marketsite", "headline": "BlackRock IBIT 在那斯達克掛牌，成為傳統機構配置比特幣的主通道", "accent": [56, 189, 248]},
            {"type": "html", "scene": "v9_kpi_slam", "params": {
                "tag": "2025–2026 REALITY｜WALL STREET LAYER 2", "accent": "#f59e0b",
                "headline": "貝萊德 IBIT：華爾街替比特幣蓋了一座「合規第二層電梯大樓」",
                "kpi_top": "BlackRock IBIT 持倉規模（2025 年底）", "kpi_value": "771K BTC", "kpi_num": 771, "kpi_suffix": "K BTC",
                "kpi_sub": "超過全球比特幣總量上限的 3.6%，全數由機構合規託管",
                "kpi_note": "用《分層貨幣》視角看：現貨 ETF 就是「比特幣的華爾街 Layer 2」",
                "points": [
                    {"label": "好處（便利）", "val": "退休基金與散戶用美股券商就能一鍵買進", "color": "#10b981"},
                    {"label": "代價（分層）", "val": "重新引入券商＋發行商＋託管商的對手風險", "color": "#f43f5e"},
                    {"label": "核心本質", "val": "你買到的是「比特幣債權憑證」，不是鏈上私鑰", "color": "#f59e0b"},
                ]
            }},
        ],
    },
    {
        "id": "b49",
        "chapter": "ch8",
        "speaker": "cat",
        "emotion": "shocked_roast",
        "sfx": "whoosh",
        "tts": "哈哈，比特汪你剛剛那個比喻我超愛！比特幣主鏈是一樓最堅固的鋼筋地基，而貝萊德的 IBIT 現貨 ETF，根本就是華爾街在上面加蓋的「豪華電梯大樓 Layer 2」！一般阿公阿嬤、退休基金經理人不想記 12 個助記詞、怕冷錢包弄丟，搭華爾街的電梯一鍵買股當然超爽！",
        "display_sub": "比特幣主鏈是一樓地基，IBIT 現貨 ETF 是華爾街加蓋的「豪華電梯大樓」——不用背助記詞，但你拿的是憑證不是地契！",
        "shots": [
            {"type": "vtuber", "kicker": "華爾街的電梯大樓", "headline": "買 IBIT 不用背助記詞很方便，但千萬別忘記它只是 Layer 2！"},
            {"type": "broll", "asset": "sec_headquarters", "headline": "合規監管帶來龐大流動性，同時也重新套上了傳統金融的審查框架", "accent": [168, 85, 247]},
        ],
    },
    {
        "id": "b50",
        "chapter": "ch8",
        "speaker": "dog",
        "emotion": "serious_analysis",
        "sfx": "tick",
        "tts": "沒錯！我們必須用《分層貨幣》的冷靜眼光提醒大家：買比特幣現貨 ETF 是好工具，但它**絕對不等於持有 Layer 1 比特幣**！因為你的幣鎖在 Coinbase 託管金庫裡，你在券商帳戶裡拿到的是一張「Layer 2 託管憑證」——如果哪天遇到極端金融管制、券商凍結帳戶，或是週末休市想 24 小時提領上鏈，ETF 是沒辦法像你手裡的冷錢包一樣說走就走的！",
        "display_sub": "冷靜提醒：買現貨 ETF 不等於持有 Layer 1！若遇極端管制、週末休市或託管風險，ETF 憑證無法像自託管私鑰般自由！",
        "shots": [
            {"type": "vtuber", "kicker": "ETF 的雙面刃", "headline": "週末不能轉帳、無法提幣上鏈——看清 ETF 與自託管的關鍵差異！"},
            {"type": "broll", "asset": "nyse_building", "headline": "傳統股市有開盤休市與監管邊界，而比特幣第一層全年無休", "accent": [245, 158, 11]},
        ],
    },
    {
        "id": "b51",
        "chapter": "ch8",
        "speaker": "cat",
        "emotion": "serious_warning",
        "sfx": "whoosh",
        "tts": "再來檢驗最後一個 2021 書中預測 vs. 2026 現實的大落差：**閃電網路（Lightning Network）真的變成全世界買咖啡的主力支付工具了嗎？**老實講——並沒有！至少到 2026 年的今天，現實世界給了我們一個超級真實的經濟學上課現場！",
        "display_sub": "最後一個現實檢驗：書中力推的「閃電網路」成為日常買咖啡主力了嗎？2026 年的真實答案很扎心！",
        "shots": [
            {"type": "vtuber", "kicker": "現實衝擊 #4｜閃電網路現況", "headline": "書裡最看好的閃電網路，為何在日常支付上輸給了穩定幣？"},
            {"type": "html", "scene": "v9_split_compare", "params": {
                "tag": "PAYMENT REALITY｜2021 vs. 2026", "accent": "#f59e0b",
                "headline": "第二回合對決：閃電網路 vs. 穩定幣，誰贏了日常支付？",
                "left_color": "#f59e0b", "left_icon": "⚡", "left_title": "閃電網路（書中預期主力）", "left_kpi": "退守利基場景",
                "left_items": ["比特幣價格波動大，報稅與定價麻煩", "「格雷欣法則」：大家只想囤 BTC，捨不得花", "主要用於交易所結算、特定微支付與打賞通道"],
                "right_color": "#10b981", "right_icon": "$", "right_title": "穩定幣（2026 真實贏家）", "right_kpi": "稱霸鏈上支付",
                "right_items": ["USDT / USDC 錨定美元，記帳與跨境結算零痛點", "在 Tron、Solana、Ethereum L2 上秒到且低費", "真實世界裡，人們選擇「囤比特幣、花穩定幣」"]
            }},
        ],
    },
    {
        "id": "b52",
        "chapter": "ch8",
        "speaker": "dog",
        "emotion": "cheerful_laugh",
        "sfx": "tick",
        "tts": "哈哈哈，這就是經濟學最經典的「格雷欣法則」——劣幣驅逐良幣！你心裡覺得比特幣長期會漲，當然只想把比特幣死死鎖在冷錢包裡當傳家寶，誰捨得拿比特幣去買排骨便當啊？萬一明年那顆便當漲成一台摩托車，你豈不是天天捶心肝！所以在 2026 年真實世界裡，市場自己分工出了最務實的組合：**「儲蓄保值用比特幣，日常支付與轉帳用美元穩定幣」**！",
        "display_sub": "格雷欣法則在 2026 完美應驗：大家都捨不得花會升值的比特幣，於是真實世界自然分工成「囤比特幣、花穩定幣」！",
        "shots": [
            {"type": "vtuber", "kicker": "市場自己走出答案", "headline": "沒人想當下一個一萬顆比特幣買披薩的苦主！於是「囤 BTC、花穩定幣」勝出！"},
            {"type": "broll", "asset": "bitcoin_atm", "headline": "實體與鏈上支付的演進，最終由人性與阻力最小的路徑決定", "accent": [56, 189, 248]},
        ],
    },
    {
        "id": "b53",
        "chapter": "ch8",
        "speaker": "cat",
        "emotion": "warm_cta",
        "sfx": "chime",
        "tts": "看到這裡真的要給《分層貨幣》一個大大的讚！雖然巴提亞在 2021 年沒有精準猜中「美國封殺 CBDC、反而用 GENIUS Act 讓穩定幣變成美債超級買家」以及「貝萊德 IBIT 吃下七十幾萬顆比特幣」，但最可怕的是——他發明的這套「貨幣分層金字塔框架」，放到 2026 年竟然能把這一切新現象解釋得天衣無縫！接下來，有請我們的老莫上場，幫大家把整本書濃縮成一套普通人能直接落地的財富風控座標！",
        "display_sub": "書中具體預測雖有落差，但「貨幣分層框架」在 2026 年依然精準無比！接下來交給老莫，帶你落地四層財富風控！",
        "shots": [
            {"type": "vtuber", "kicker": "框架歷久彌新", "headline": "具體預測會隨時代變化，但「分層框架」永遠不過時！有請老莫！"},
            {"type": "broll", "asset": "c9_zoom_lens_macro_desk_3d", "headline": "老莫深度剖析時間：如何把分層思維轉化成你的資產護城河？", "accent": [56, 189, 248]},
        ],
    },

    # ==================== CHAPTER 9: 老莫深度剖析 (CALM, SLOW, MEASURED!) ====================
    {
        "id": "b54",
        "chapter": "ch9",
        "speaker": "laomo",
        "emotion": "serious_analysis",
        "sfx": "chime",
        "tts": "大家好，我是老莫。剛剛以太喵和比特汪帶各位從 1252 年的佛羅倫斯金幣，一路走到了 2026 年的美債穩定幣與華爾街現貨 ETF。在這個段落，我想請大家把步調放慢，靜下心來思考一個最務實的問題：讀完這本《分層貨幣》，對我們每一個普通投資人的真實口袋，到底有什麼幫助？",
        "display_sub": "【老莫分析】讀完《分層貨幣》，對普通投資人的真實口袋到底有什麼幫助？請放慢步調，看懂這張風險座標。",
        "shots": [
            {"type": "laomo", "kicker": "老莫深度分析", "headline": "跳出書本歷史：分層思維如何真正保護你的血汗錢？"},
            {"type": "broll", "asset": "manhattan_aerial", "headline": "在龐雜的現代金融叢林裡，先搞清楚每一塊錢的託管層級", "accent": [56, 189, 248]},
        ],
    },
    {
        "id": "b55",
        "chapter": "ch9",
        "speaker": "laomo",
        "emotion": "serious_analysis",
        "sfx": "tick",
        "tts": "第一個核心啟發，是請你立刻替自己的總資產畫一張「風險分層體檢表」。很多人以為把錢分散放在三家銀行、兩家加密交易所，就叫做分散風險。但從《分層貨幣》的視角來看，銀行存款是第二層負債，中心化交易所餘額甚至是第三層欠條。當系統性危機來臨時，同一層的機構往往會同時面臨流動性枯竭。",
        "display_sub": "【老莫分析】把錢分散放三家銀行、兩家交易所，不叫真正的分散風險——因為它們全落在同一種「對手信用層」！",
        "shots": [
            {"type": "laomo", "kicker": "老莫風控體檢", "headline": "分散放三家交易所，不叫分散風險，只是同一層的重複曝險"},
            {"type": "html", "scene": "v9_ledger_breakdown", "params": {
                "tag": "LAOMO FRAMEWORK｜資產分層體檢", "accent": "#38bdf8",
                "headline": "老莫建議：普通投資人的「跨層級」資產配置思維",
                "center_val": "3 層", "center_label": "跨層級防火牆",
                "slices": [
                    {"label": "日常流動層（法幣/銀行存款）", "pct": 35, "color": "#38bdf8"},
                    {"label": "交易效率層（穩定幣/合規 ETF）", "pct": 35, "color": "#a855f7"},
                    {"label": "終極防禦層（自託管 Layer 1）", "pct": 30, "color": "#f59e0b"},
                ],
                "rows": [
                    {"label": "日常消費層（銀行/現金）", "value": "追求便利", "desc": "留足 6–12 個月生活預備金，享受法幣支付效率", "color": "#38bdf8"},
                    {"label": "交易與配置層（穩定幣/ETF）", "value": "追求流動性", "desc": "善用合規工具參與市場，但永遠記得有託管對手風險", "color": "#a855f7"},
                    {"label": "核心壓艙層（冷錢包 BTC）", "value": "零對手風險", "desc": "長期不動的核心部位，自己掌握私鑰才是真正第一層", "color": "#f59e0b"},
                ]
            }},
        ],
    },
    {
        "id": "b56",
        "chapter": "ch9",
        "speaker": "laomo",
        "emotion": "serious_analysis",
        "sfx": "whoosh",
        "tts": "第二點，我們來談談書裡最後一章——第十章《貨幣計價自由》。巴提亞並不是叫大家明天就把所有台幣或美元通通換光、變成極端的反法幣教徒。他真正想表達的是：當你理解了法幣底層建立在主權債務之上、長期必然緩慢稀釋購買力之後，你就應該在心中建立第二把尺。",
        "display_sub": "【老莫分析】第十章《貨幣計價自由》不是要你極端梭哈，而是提醒你在法幣之外，替自己的資產建立第二把衡量尺！",
        "shots": [
            {"type": "laomo", "kicker": "老莫解讀第十章", "headline": "《貨幣計價自由》不是極端梭哈，而是學會用兩把尺看世界"},
            {"type": "broll", "asset": "trading_screens_heatmap", "headline": "別只盯著法幣帳面漲跌，更要看你的資產長期跑不跑得贏貨幣稀釋", "accent": [56, 189, 248]},
        ],
    },
    {
        "id": "b57",
        "chapter": "ch9",
        "speaker": "laomo",
        "emotion": "serious_analysis",
        "sfx": "tick",
        "tts": "平常過日子、繳房租、領薪水，我們照樣享受法幣與穩定幣帶來的極致效率；但在規劃五年、十年以上的家庭核心儲蓄時，懂得配置一部分真正不受任何單一機構倒閉影響的第一層硬資產，並且學會妥善備份冷錢包助記詞。既享受第二層的速度，又握有第一層的底氣，這才是讀懂《分層貨幣》最高段的投資智慧。",
        "display_sub": "【老莫分析】日常享受第二層的速度，長期核心握有第一層的底氣——這才是讀懂《分層貨幣》最高段的投資智慧。",
        "shots": [
            {"type": "laomo", "kicker": "老莫總結金句", "headline": "日常享受第二層的速度，長線握緊第一層的底氣！"},
            {"type": "broll", "asset": "taipei_101_skyline", "headline": "放眼全球貨幣大潮，替自己的家庭築起跨週期的財富護城河", "accent": [245, 158, 11]},
        ],
    },

    # ==================== CHAPTER 10: 全書總結、三大實戰檢核清單 + SUBSCRIBE CTA #2 ====================
    {
        "id": "b58",
        "chapter": "ch10",
        "speaker": "cat",
        "emotion": "excited",
        "sfx": "chime",
        "tts": "聽完老莫這段沉穩又透徹的總結，真的覺得整個格局都打開了！在今天這集《好書深潛》尾聲，我跟比特汪也幫大家把這本三百頁的《分層貨幣》濃縮成「三條立刻能用的實戰檢核清單」，建議你直接截圖存下來！",
        "display_sub": "尾聲總整理！把《分層貨幣》濃縮成三條立刻能用的實戰檢核清單，快把這張卡片存進腦海裡！",
        "shots": [
            {"type": "vtuber", "kicker": "第十章｜三大實戰檢核清單", "headline": "三百頁神書濃縮成三條保命鐵律，立刻替你的資產健檢！"},
            {"type": "html", "scene": "v9_checklist_cards", "params": {
                "tag": "EP05 ACTION CHECKLIST｜實戰總結", "accent": "#10b981",
                "headline": "讀完《分層貨幣》立刻就能執行的三條財富護城河",
                "cards": [
                    {"num": "01", "title": "分清資產 vs. 負債", "desc": "銀行存款、交易所餘額都是對方欠你的債權，切勿把全部身家押在單一機構", "badge": "檢視對手風險", "color": "#f43f5e"},
                    {"num": "02", "title": "善用但不迷信 Layer 2", "desc": "穩定幣與現貨 ETF 是超好用的支付與合規通道，但永遠清楚背後的託管邊界", "badge": "效率與風控並重", "color": "#38bdf8"},
                    {"num": "03", "title": "核心部位握有 Layer 1", "desc": "長期囤放的比特幣核心部位，務必學會冷錢包自託管，真正拿回最終結算權", "badge": "掌握第一層底氣", "color": "#f59e0b"},
                ]
            }},
        ],
    },
    {
        "id": "b59",
        "chapter": "ch10",
        "speaker": "dog",
        "emotion": "confident",
        "sfx": "whoosh",
        "tts": "第一條，永遠問自己一句：「這筆錢是我的資產，還是別人的負債？」第二條，善用穩定幣跟現貨 ETF 帶來的效率，但心裡永遠記著它們是第二層便利工具；第三條，真正打算拿五年十年的核心比特幣，別偷懶全丟在交易所裡，花點時間學會冷錢包自託管，把第一層的鑰匙握在自己手裡！",
        "display_sub": "三條鐵律：①分清資產與負債 ②善用穩定幣與 ETF 但認清邊界 ③核心長線比特幣務必冷錢包自託管！",
        "shots": [
            {"type": "vtuber", "kicker": "比特汪叮嚀", "headline": "別再把全部長線籌碼丟在交易所！學會握緊第一層鑰匙！"},
            {"type": "broll", "asset": "server_room", "headline": "從八百年紙本帳本到全球分佈式節點，掌握金融底層邏輯的人永遠領先", "accent": [56, 189, 248]},
        ],
    },
    {
        "id": "b60",
        "chapter": "ch10",
        "speaker": "cat",
        "emotion": "warm_cta",
        "sfx": "chime",
        "tts": "好啦，以上就是今天《好書深潛》第五集《分層貨幣 Layered Money》的完整深度解析！也想在留言區問問大家：聽完今天這集，你現在的資產大部分是停在第一層、第二層還是第三層呢？如果喜歡我們這樣既講透原著精華、又幫你直球對決最新真實金融現況的深度說書，記得立刻按下訂閱、按讚並開啟小鈴鐺，才不會錯過接下來的《好書深潛》與《名人訪談》新系列！我們下集見，掰掰！",
        "display_sub": "你的資產目前停在第幾層？歡迎留言分享！喜歡這集深度說書，記得訂閱「幣圈報報」開啟小鈴鐺，我們下集見！",
        "shots": [
            {"type": "vtuber", "kicker": "感謝收看｜好書深潛 EP05", "headline": "歡迎留言分享你的資產層級！記得訂閱「幣圈報報」開啟小鈴鐺！"},
            {"type": "broll", "asset": "charging_bull", "headline": "幣圈報報｜以太喵 × 比特汪，陪你看懂每一層金融真相", "accent": [245, 158, 11]},
        ],
    },
]

# ==================== 9:16 COMPANION TRAFFIC SHORTS (~41-43s) ====================
SHORTS_BEATS = [
    {
        "id": "sh01",
        "speaker": "cat",
        "emotion": "shocked_roast",
        "sfx": "impact",
        "tts": "你以為銀行帳戶裡的存款，都是你口袋裡實打實的錢嗎？錯！",
        "display_sub": "你以為銀行存款都是你實打實的錢嗎？錯！",
        "visual": {"type": "vtuber", "top_tag": "好書深潛 EP05｜分層貨幣真相"},
    },
    {
        "id": "sh02",
        "speaker": "dog",
        "emotion": "confident",
        "sfx": "whoosh",
        "tts": "華爾街神書《分層貨幣》揭開真相：你網銀裡的數字，其實只是金融金字塔「第二層的欠條」！",
        "display_sub": "《分層貨幣》揭開真相：網銀裡的數字，只是金融金字塔「第二層的欠條」！",
        "visual": {
            "type": "html",
            "scene": "v9_shorts_card",
            "params": {
                "accent": "#f59e0b",
                "tag": "好書深潛 EP05｜LAYERED MONEY",
                "top_label": "你在網銀看到的存款本質",
                "kpi_value": "Layer 2",
                "headline": "銀行寫給你的「第二層欠條」",
                "sub": "1971 年黃金退場後，美國國債才是第一層地基",
                "bars": [
                    {"label": "Layer 1 底層硬資產（美債／黃金／BTC）", "display": "終極結算", "pct": 0.95, "color": "#f59e0b"},
                    {"label": "Layer 2 銀行存款與交易所餘額", "display": "機構負債", "pct": 0.68, "color": "#f43f5e"},
                ],
            },
        },
    },
    {
        "id": "sh03",
        "speaker": "cat",
        "emotion": "serious_warning",
        "sfx": "tick",
        "tts": "2026 年的今天，USDT 狂買逾 1,410 億美元美債，直接成了鏈上超級數位美元！",
        "display_sub": "2026 的今天：USDT 狂買逾 1,410 億美元美債，成了鏈上超級數位美元！",
        "visual": {
            "type": "html",
            "scene": "v9_shorts_card",
            "params": {
                "accent": "#10b981",
                "tag": "2026 真實金融現況｜美債新巨鯨",
                "top_label": "Tether（USDT）美債曝險紀錄",
                "kpi_value": "$141B+",
                "headline": "穩定幣成了美債超級大買家",
                "sub": "美國簽署《GENIUS Act》納管穩定幣，全面封殺官辦 CBDC",
                "bars": [
                    {"label": "USDT + USDC 穩定幣市佔率", "display": "超過 80%", "pct": 0.84, "color": "#10b981"},
                    {"label": "貝萊德 IBIT 現貨 ETF 持倉", "display": "771K BTC", "pct": 0.72, "color": "#38bdf8"},
                ],
            },
        },
    },
    {
        "id": "sh04",
        "speaker": "dog",
        "emotion": "shocked_drama",
        "sfx": "impact",
        "tts": "而貝萊德 IBIT 囤了逾 77 萬顆比特幣，把第一層重新包成了華爾街第二層憑證！",
        "display_sub": "貝萊德 IBIT 囤了逾 77 萬顆 BTC，把第一層包成華爾街第二層憑證！",
        "visual": {"type": "vtuber", "top_tag": "IBIT 是華爾街第二層！"},
    },
    {
        "id": "sh05",
        "speaker": "cat",
        "emotion": "warm_cta",
        "sfx": "chime",
        "tts": "你的錢到底落在哪一層？點擊下方關聯影片，三十分鐘完整拆解《分層貨幣》！",
        "display_sub": "你的錢落在哪一層？點下方關聯影片，30 分鐘完整拆解《分層貨幣》！",
        "visual": {
            "type": "html",
            "scene": "v9_shorts_card",
            "params": {
                "accent": "#f59e0b",
                "tag": "幣圈報報｜好書深潛 EP05",
                "top_label": "點擊下方關聯影片觀看完整版",
                "kpi_value": "30 MIN",
                "headline": "《分層貨幣》全書深度拆解",
                "sub": "1252 金幣 → 1971 美債 → 2026 穩定幣與現貨 ETF 真相",
                "bars": [
                    {"label": "全書 10 章＋老莫四層風控實戰", "display": "完整正片", "pct": 1.0, "color": "#f59e0b"},
                ],
            },
        },
    },
]
