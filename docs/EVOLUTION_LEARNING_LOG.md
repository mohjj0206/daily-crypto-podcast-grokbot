# 幣圈報報｜影片製片自我學習與進化紀錄

> 每輪記錄研究來源、採用技法、淘汰做法、小樣評分與下一輪修正點。

## 先前基準

- Cycle 12（2026-12-27 晚間場）：v2.12 已收編，自評 7.4 / 10。題材為市價單、滑價與限價單。
- 更早的紀錄見 `docs/YOUTUBE_CRAFT_PLAYBOOK.md` 與 `docs/evolution/`。

## Cycle 13 — 2026-12-28 早場（20261228_08，Asia/Taipei）

- **基準**：v2.12，自評 7.4 / 10。
- **研究限制**：TubeAlfred 額度不足（402），YouTube 改查公開資料；部分影片未取得完整逐字稿。

### YouTube（10 支，5 英＋5 中）
- [How Much It Costs To Mine For Cryptocurrency](https://www.youtube.com/watch?v=rnMPy4LTsxA) — CNBC
- [The Broken Economics of the Oceans](https://www.youtube.com/watch?v=73ygHs4Kwcs) — Wendover Productions
- [Apple's Money Problem (& Why It Won't Buy Netflix)](https://www.youtube.com/watch?v=yloJi635Ya8) — PolyMatter
- [Waiting to Invest is Costing You... A Lot](https://www.youtube.com/watch?v=4gn4F1VmTvM) — The Plain Bagel
- [How Bitcoin Mining Can Hit Climate Goals Using Stranded Energy](https://www.youtube.com/watch?v=FHHlfX-APxk) — Bloomberg Originals
- [投資ETF必須知道的十大缺點 掉了趕快撿回來啊～ | 夯翻鼠FQ&A29 股票](https://www.youtube.com/watch?v=o-0HkEYKzUQ) — 柴鼠兄弟 ZRBros
- [三大法人不是三個人啦XD～吻仔魚跟著鯨魚怎麼賺錢？ | 夯翻鼠FQ22 股票投資](https://www.youtube.com/watch?v=2XOI0ipIML8) — 柴鼠兄弟 ZRBros
- [19分鐘看完美元歷史！戰爭、黃金、石油、比特幣、穩定幣！下一步是...？【邦妮區塊鏈】](https://www.youtube.com/watch?v=0n6gREnvixo) — 邦妮區塊鏈 Bonnie Blockchain
- [下跌時最強！比特幣定期定額全網最完整攻略｜獲利細節、風險控制、配置比例、出場機制](https://www.youtube.com/watch?v=rinJ2Sb9OdA) — 腦哥 Chill塊鏈
- [量子電腦對比特幣的真正威脅](https://www.youtube.com/watch?v=uaOeOw0ZnKw) — 腦哥 Chill塊鏈

### GitHub
- [Breakthrough/PySceneDetect](https://github.com/Breakthrough/PySceneDetect)：以 HSV 色彩差異偵測鏡頭切換，並設定最短鏡頭長度。移植為 FFmpeg + NumPy 分析，排除 B-roll 內部跳切。
- [WyattBlue/auto-editor](https://github.com/WyattBlue/auto-editor)：依音量或動作標記保留與剪除區段，前後可設定不同保留邊界。移植為只修剪語音外側靜音，前留 0.08 秒、後留 0.20 秒，笑點停頓另外保留。
- [RayVentura/ShortGPT](https://github.com/RayVentura/ShortGPT)：依關鍵字搜尋素材，篩選方向與解析度，並排除已用影片。移植為本機語意標籤配對、長度檢查與雜湊去重；未採用其配音設定。

### X 與網頁社群
- [X：@gambrill](https://x.com/gambrill/status/2135714874877493310) 與 [Grok Bot 影片剪輯指南](https://grok.com/guides/bot/grok-bot-for-video-editing)：先從既有成片整理風格，渲染前寫好剪輯計畫；自動檢查標出的問題要用實際畫面與音訊確認。
- [X：@RichSilver](https://x.com/RichSilver/status/2130012483314499600)：以 FFmpeg 完成剪輯與調色，再用 Whisper 對齊字幕。本輪 Azure 配音即用本機 Whisper 取得字詞時間，字幕文字仍使用原稿。
- [X：@wosiinmo](https://x.com/wosiinmo/status/2132332252021579961)：剪輯前先規劃前 3 秒、分鏡順序與白話字幕。
- [Reddit：Descript 社群](https://www.reddit.com/r/Descript/comments/1pmh827/anyone_using_descript_for_aigenerated_videos/)：自動配圖容易只照字面理解，使用者最後仍手動挑素材；配對時要寫清楚需要與排除的內容。

### 技法與素材應用心得
- 開場直接用加密貨幣走勢畫面，搭配比特汪的疑問；下跌用下樓梯與雲霄飛車，回升用攀岩，風險提醒用分配現金的畫面。
- 跌幅與回本所需漲幅直接疊在實拍上，使用相同刻度的長條；所有數值標為教學假設。
- 雙人笑點保留完整雙人鏡頭，笑點前降低背景音樂；結尾以山徑實景搭配以太喵邀請訂閱。
- 真實照片只用於總結，固定呈現，不使用假慢推。
- 新增素材收錄於 `assets/evolution_c13/`：9 支 WebM 實拍與 1 張照片，均記錄來源與授權。為遵守不提交 MP4 的規定，影片素材轉存 WebM。

### 淘汰舊法
- 新小樣強制每鏡 4–6 秒、總是從素材開頭截取、固定位置疊字、以純色圖解為主要畫面，以及替主播配音加人為音調。

### 小樣評分與審片建議
- **小樣**：幣價下跌後需要多少漲幅才能回本｜`/workspace/daily_evolution/20261228_08/evolution_cycle13_sample_pass2.mp4`
- **規格**：37.93 秒、11 鏡、1920×1080、30fps、-14.26 LUFS、true peak -4.23 dBTP、黑幀 0；12 段字幕與原稿完全一致。
- **畫面比例**：實拍影片 31.20 秒（82.2%）、真實照片 2.17 秒（5.7%）、雙人主持 4.57 秒（12.0%）。
- **配音**：Azure AI Speech；比特汪 zh-TW-YunJheNeural +20%，以太喵 zh-TW-HsiaoChenNeural +22%，皆不改變音調。免費 Edge TTS 的比特汪聲音當時無法合成，因此改用既有 Azure 批次流程，共 214 字。
- **評分**：自評 **8.8 / 10**（88/100）；前一輪 v2.12 自評 7.4 / 10。本輪沒有 videoReview 工具，採 FFmpeg 抽幀逐幕檢視與技術量測，未完整聆聽全片。
- **修正**：預覽時修正主播裁切、文字遮住攀岩者、雙人鏡頭文字壓到耳朵，以及偏暗或模糊的素材。第一版完整渲染自評 8.5 / 10；發現第 5、8 鏡來源文字與主播名牌重疊，第 3 鏡比特汪耳朵被裁到，修正後重新渲染並複檢。
- **剩餘缺點**：第 2 鏡的長條圖仍部分蓋住下樓梯的人；第 5、8 鏡構圖相近；真實照片只有 1 張；主播動畫未逐音節對嘴；轉場全部為直接切換。
- **審片建議**：保留實景疊字方向；下一輪加入主體位置偵測，讓文字與長條避開移動中的人物，並增加不同版型。

- 逐幕證據：`docs/evolution/CYCLE13_20261228_EVIDENCE.md`。
- 引擎狀態：v2.13 為實驗版；v2.12 保持預設基準。

### 獨立審片與第三版修正（pass2 → pass3）

- **獨立 videoReview**：`evolution_cycle13_sample_pass2.mp4` 評為 **65/100**，未達 90 分；先前自評 88/100 偏高。
- **修正版**：`/workspace/daily_evolution/20261228_08/evolution_cycle13_sample_pass3.mp4`。第三版尚未經新的獨立 videoReview，不預填分數。

| 問題 | 第三版修正 |
|---|---|
| 0:32–0:34 合歡山靜態照片被指出使用假慢推，違反 CHANNEL_SOUL_RULES_HUB | 合歡山照片固定呈現，只讓長條數據與指向山徑的「合歡山主峰山徑」標註動畫出現。檢查修正前的 v13 程式，照片讀取本來就是固定畫面，未找到 zoompan／Ken Burns 實作；pass2 該段山景抽幀差異也接近編碼誤差。本次在 v13 加入明確攔截，拒絕照片的 zoom、zoompan、Ken Burns、pan 等設定。 |
| 0:25–0:27 與 0:13 攀岩畫面重複感 | pass2 兩鏡是不同檔案（Mixkit 43298、43300），但同為相似的戶外岩壁與攀岩者。s8 改為視覺明顯不同的室內彩色岩壁攀岩 Mixkit 50929。v13 除檔案雜湊外，另以來源網址與 Mixkit 編號攔截同一來源的不同編碼版本。 |
| 0:04–0:06 長條圖遮住中央人物 | s2 改用同一支下樓梯素材較前面的片段，人物較小且位於中央；文字與長條圖移到左側，以太喵移到右側。v13 新增 `subject_boxes`，依整鏡主體範圍自動偏移疊加區塊與來源標註。 |
| 0:21–0:24「−80%」字太大 | s7 字級由 210 縮為 126（原大小的 60%），保留紅色與出現時間。 |
| 0:16–0:20 雙人串場過於靜態 | s6 保留原本符合語氣的雙人主持動畫，去背後合成到兩人森林山徑行走實拍 Mixkit 43148；背景連續播放，不使用裝飾粒子或光環。 |

- **第三版規格**：37.93 秒、1920×1080、30/1 fps、1138 幀、-14.26 LUFS、true peak -4.23 dBTP、黑幀 0；12 段字幕與原稿逐字一致，起始時間誤差 0.0 秒。音訊與 pass2 解碼結果相同，沿用原本台灣中文配音。
- **素材檢查**：全片 12 個主要畫面素材（含雙人背景與分割畫面），檔案與來源均無重複。
- **淘汰與心得**：不再使用外觀過於相似的連續同類素材；主播小視窗也要避開實拍人物。自評須逐項檢查主體遮擋、字級與素材差異，並以獨立審片結果校正。

### 下一輪修正點
1. 偵測畫面中人物與主體的位置，讓長條圖和文字避開移動主體。
2. 連續說明同類數字時更換版型，並增加有授權的真實照片。
3. 改善主播嘴型與語音的對應，加入少量不造成黑幀的轉場。
4. 爭取獨立 videoReview，確認是否能將 v2.13 升為正式基準。

### 第三版獨立複檢結果（pass3）

- **獨立複檢**：`evolution_cycle13_sample_pass3.mp4` 評為 **78/100**，未達 90 分。前一版指出的五項問題均已確認解決。
- **剩餘問題**：
  1. 0:09–0:12 長條圖停在 50 元，沒有跟著旁白更新到 75 元。
  2. 0:13–0:15 數字壓在攀岩者身上。
  3. 底部「教學假設」小字離主字幕太近，畫面顯得擁擠。
- **素材補記**：本輪最終收錄 11 支 Mixkit 實拍、1 張 Wikimedia Commons 合歡山照片，以及 2 個雙人主持去背素材。
- **引擎狀態**：v2.13 維持實驗版，v2.12 仍為預設基準。

## VTuber 語意綁定升級 — 2026-12-28（Asia/Taipei）

- **來源**：「防詐騙宣導」第一集重做版（頻道主確認可用）。頻道主要求其他影片也用同樣方式修正 VTuber 動畫自己輪播的問題。
- **淘汰做法**：`HOST_FOLLOW` / `host_chain` 盲目串接；AnimationDirector 的防重複冷卻、相鄰情緒備援、構圖交替；因長度換動作或改用 fallback；把一句長台詞拆成多個輪播子鏡頭（`% len(pool)`）；主持動作 `-stream_loop` 跳接循環。
- **新做法**：一句台詞綁定一支符合說話者與情緒的動作；長句對同一支動作無縫 ping-pong；只有腳本明確寫出帶時間碼的語氣轉換時才換動作。共用模組為 `video_engine_v2/vtuber_semantic_binding.py`。
- **畫面稽核**：`dog_solo_warn.mp4` 約 3 秒後微笑揮手，嚴肅警告改用 `dual_dog_talks_warn.mp4`。2026-12-27 新增的 13 支動作（v3 單人 10 支、c11 1 支、c12 2 支）已逐支看過並登記風格與情緒，詳見 `docs/VTUBER_SEMANTIC_BINDING.md`。

## Cycle 14 — 2026-12-28 午場（20261228_13，Asia/Taipei）

- **評分**：獨立 videoReview v1 **65/100**、v2 **60/100**；第二版自評約 **88/100**。未達獨立審片 90/100 門檻，v14 維持實驗版，v2.12 基準不變。詳見下方「Cycle 14 評分紀錄」。
- **基準**：v2.12 維持預設基準；本輪 v2.14 為實驗版。建置起點為 `055909d`，包含 VTuber 語意綁定升級。
- **去重**：先核對 `docs/YOUTUBE_CRAFT_PLAYBOOK.md`、本紀錄與頻道核心規則中的既有 YouTube、GitHub 與社群來源，以下皆為本輪新來源。
- **研究限制**：YouTube 使用公開中繼資料、分鏡縮圖與可取得的逐字稿；9 支中有 6 支取得逐字稿。分鏡縮圖只能判斷大致構圖與剪接，未逐秒觀看或聆聽原片，因此不據此推定原片的具體音效。

### YouTube（9 支，6 英＋3 中）
- [Why are weddings so damn expensive?](https://www.youtube.com/watch?v=YxEa_SpL_Fs) — Vox：開場以兩通內容相近的詢價電話交替剪接，約 16–23 秒揭曉兩種報價，再直接說出差額；比較型開場先給兩個可對照的數字，再命名概念。
- [Is Gold A Good Investment?](https://www.youtube.com/watch?v=eody-H_X44A) — CNBC：前 15 秒連續使用金條、金飾生產、金箔甜點與金礦等不同黃金實拍；中段把新聞標題與單一關鍵數字疊在實景上。
- [The US' Terrible Mistake of Selling $1 Coins for $1](https://www.youtube.com/watch?v=gonVHW_X79U) — Half as Interesting：開頭是贊助廣告，本頻道不採用；正題以國會、紙鈔、海灘等實景交替，並把算式直接疊在海灘影像上，幽默來自旁白與畫面的反差。
- [The Economics of Bitcoin](https://www.youtube.com/watch?v=KEgOmklwjfQ) — Economics Explained：在交易螢幕、比特幣、人物與街景之間切換，實拍上只放少量主題文字；開場的頻道標誌與免責聲明不應放在本頻道第一句之前。
- [Crypto: will the bitcoin dream succeed?](https://www.youtube.com/watch?v=5tt7y0gesyo) — The Economist：開場依序出現年份、比特幣價格與整體市值，數字隨旁白逐步增加；圖形段之後切回人群實拍。
- [What Is IMPERMANENT LOSS? DEFI Explained - Uniswap, Curve, Balancer, Bancor](https://www.youtube.com/watch?v=8XJ1MSTEuU0) — Finematics：未取得逐字稿，依簡介與分鏡圖研究。從使用者發現幣變少的疑問出發，白板圖依解說逐步增加元素；本頻道改用實拍承載同樣的逐步揭露。
- [認識股票籌碼 先來說一個飄飄漁村的故事～ | 柴鼠兄弟FQ48 投資理財](https://www.youtube.com/watch?v=Bsucy-s-kB8) — 柴鼠兄弟 ZRBros：未取得逐字稿，依簡介與分鏡圖研究。雙主持固定左右位置，以手勢區分說話者，並用漁村故事解釋股票籌碼。
- [韓國房價狂漲20年，為何突然暴跌？台灣會是下一個嗎？｜志祺七七](https://www.youtube.com/watch?v=y0wPgKCQ_Fw) — 志祺七七：前 15 秒從熟悉的韓國影視居住情境切入房價，再以房價突然下跌形成轉折；中段使用訪談實景與簡短強調字。
- [怎麼投資加密貨幣？全網最完整の新手教戰守則！【邦妮區塊鏈】](https://www.youtube.com/watch?v=jYsGdbA4RHA) — 邦妮區塊鏈 Bonnie Blockchain：未取得逐字稿，依簡介與分鏡圖研究。開場在主持人、受訪者、加密貨幣行情看板與新聞畫面之間切換，長解說時保留主持人小畫面。

### GitHub
- [GL Transitions](https://github.com/gl-transitions/gl-transitions)：以 0 到 1 的進度混合前後兩個畫面；參考其 DirectionalWipe 與 Fade，以 NumPy/Pillow 實作 6 幀（0.2 秒）柔邊擦除與交叉溶解。未引入 GLSL 執行環境。
- [m-bain/whisperX](https://github.com/m-bain/whisperX)：先取得文字，再對齊語音時間，並區分說話者。本輪沿用其先對齊、後顯示的思路：字幕保留原稿，時間取自 TTS 字詞邊界；缺少字詞邊界的兩句比特汪台詞以本機 faster-whisper 對齊。未安裝或執行 WhisperX。
- [spotify/pedalboard](https://github.com/spotify/pedalboard)：以可串接的效果處理音訊，將壓縮、增益與限制器分開。本輪把人聲、背景音樂與音效分軌處理，最後統一響度；混音仍使用 NumPy 與 FFmpeg，未引入 Pedalboard（GPLv3）。

### X 與網頁社群
- [X：@lopez_gillopez](https://x.com/lopez_gillopez/status/2133962168303251844)：先分析人聲、呼吸與停頓，再安排角色表情與動作；以固定角色參考維持一致性。
- [X：@meAsifAi](https://x.com/meAsifAi/status/2136340338075640265)：指出 AI 角色常見問題是聲音機械、對話角色錯置與嘴型不自然，建議先完成音訊再製作畫面。
- [X：@RaspalThakur](https://x.com/RaspalThakur/status/2136612777259049155)：Grok Bot 使用者分享以 Grok Bot 製作圖片、影片與剪輯，並盡量完成對嘴；顯示嘴型仍需逐段人工檢查。
- [Reddit：r/aitubers 剪輯流程](https://www.reddit.com/r/aitubers/comments/1xzlt29/how_i_edit_youtube_shorts_with_ai_my_complete/)：字幕與標題保留為獨立可編輯圖層；靜音檢查手機尺寸畫面；強調音效放在結果出現時或之後，避免提前洩漏。
- [Reddit：r/generativeAI B-roll 討論](https://www.reddit.com/r/generativeAI/comments/1u9lr8v/best_workflow_for_adding_premium_ai_broll_and/)：自動配圖容易產生無關素材、假介面與方框式疊加；重要文字應在合成階段另外加入。
- [Reddit：r/aivideo 長片製作心得](https://www.reddit.com/r/aivideo/comments/1lt0idn/i_spent_160_creating_this_6minute_tv_episode_with/)：生成式影片跨鏡頭難以維持角色與對話連續性；固定角色設定，並逐鏡檢查。
- [ChatCut：How to Edit Video with Grok Bot](https://chatcut.io/blog/how-to-edit-video-with-grok-bot)：先鎖定語音時間，再做逐字字幕；字幕放在下方安全區，避開人物臉部，之後才加 B-roll、圖形與自動壓低的音樂。
- [The Grok Bot Guide：先確認剪輯計畫](https://thegrokbotguide.com/tips/train-editing-style-approve-plan-batch-edit/)：先用一支影片確認剪輯計畫與成片，再批次處理其他影片。

### 學到的技法
- 開場用觀眾熟悉的損失疑問，15 秒內給出兩個對照價格，再命名「買賣價差」。
- 同類比較使用左右分割實拍；其餘鏡頭交替全螢幕實拍、固定照片與雙人對話。
- 數字、來源與檢查項目綁定到口播關鍵字；來源標註放在數字附近，與底部字幕分開。
- 先鎖定配音，再讓字幕、主持動作與音效依同一時間軸排列。雙人對話中，提問、打趣與嚴肅提醒各自使用對應表情。
- 轉場只混合前後兩個可見畫面；大多數鏡頭仍直接切換。

### 素材應用
- 主題：買賣價差（常青內容）。所有價格皆為教學假設，畫面標示「教學假設（同一枚幣）｜同一時間買賣｜單位：元／枚」。
- 新增 12 項素材至 `assets/evolution_c14/`：10 支 WebM 實拍與 2 張真實照片；已以檔案雜湊、來源與縮圖比對去重，並更新 `assets/ASSET_CATALOG.json` 與 `assets/ASSET_CATALOG.md`。另沿用既有手機交易實拍 1 支。
- `assets/evolution_c14/mixkit_45708_investor_checking_stock_prices_on_a_tablet_screen.webm` — 投資人用平板查看價格走勢的實拍；僅作交易情境（[來源](https://mixkit.co/free-stock-video/investor-checking-stock-prices-on-a-tablet-screen-45708/)，Mixkit Stock Video Free License）
- `assets/evolution_c14/mixkit_33476_woman_buying_tomatoes_in_the_market.webm` — 女子在市場挑選番茄的實拍；適用於購買、挑選商品（[來源](https://mixkit.co/free-stock-video/woman-buying-tomatoes-in-the-market-33476/)，Mixkit Stock Video Free License）
- `assets/evolution_c14/mixkit_4452_tokyos_busy_outdoor_market.webm` — 東京戶外市集人群流動的實拍；適用於市場交易與買賣情境（[來源](https://mixkit.co/free-stock-video/tokyos-busy-outdoor-market-4452/)，Mixkit Stock Video Free License）
- `assets/evolution_c14/mixkit_47014_falling_coins_over_a_calculator.webm` — 硬幣落在計算機上的實拍；適用於計算差額（[來源](https://mixkit.co/free-stock-video/falling-coins-over-a-calculator-47014/)，Mixkit Stock Video Free License）
- `assets/evolution_c14/mixkit_24354_woman_counting_dollars.webm` — 雙手數鈔票的實拍；適用於收款、賣出與現金（[來源](https://mixkit.co/free-stock-video/woman-counting-dollars-24354/)，Mixkit Stock Video Free License）
- `assets/evolution_c14/mixkit_31969_fruits_with_price_tags_in_the_supermarket_trays.webm` — 超市內附有價格標籤的水果實拍；適用於比較價格（[來源](https://mixkit.co/free-stock-video/fruits-with-price-tags-in-the-supermarket-trays-31969/)，Mixkit Stock Video Free License）
- `assets/evolution_c14/mixkit_30954_the_inside_of_a_tokyo_shopping_center_time_lapse.webm` — 購物中心內部人群流動的實拍；適用於日常消費與市場（[來源](https://mixkit.co/free-stock-video/the-inside-of-a-tokyo-shopping-center-time-lapse-30954/)，Mixkit Stock Video Free License）
- `assets/evolution_c14/mixkit_18264_man_transaction_card.webm` — 手持信用卡與手機付款的實拍；適用於付款與手續費（[來源](https://assets.mixkit.co/videos/18264/18264-720.mp4)，Mixkit Stock Video Free License）
- `assets/evolution_c14/commons_beach_drone.webm` — 陽光下的海灘與海浪實拍；適用於曬太陽、悠閒情境（[來源](https://commons.wikimedia.org/wiki/File:Beach_filmed_with_a_drone.webm)，CC BY 2.0）
- `assets/evolution_c14/commons_aerial_sea_waves.webm` — 空拍海浪沖上沙灘的實拍；適用於海邊情境（[來源](https://commons.wikimedia.org/wiki/File:Aerial_view_of_sand_beach._Top_view_sea_waves._Drone_footage.webm)，CC BY 3.0）
- `assets/evolution_c14/commons_twse_investors.jpg` — 2016 年臺灣證券交易所投資人參考室照片；固定呈現（[來源](https://commons.wikimedia.org/wiki/File:Taiwan_Stock_Exchange_Investors_Reference_Room_in_3rd_Floor,_Taipei_101_20160422.jpg)，CC0）
- `assets/evolution_c14/commons_twse_market_data.jpg` — 2021 年臺灣證券交易所行情看板照片；歷史畫面，不代表本片數據（[來源](https://commons.wikimedia.org/wiki/File:Market_data_on_display_at_Taiwan_Stock_Exchange_20210208.jpg)，CC BY 2.0）

### 淘汰舊法
- 淘汰主持動作自動輪播、`HOST_FOLLOW`／`host_chain` 串接、依檔名判斷情緒，以及長句因換背景而重啟主持動作。
- 淘汰全片只能直接切換的做法；改為直接切換為主，少量使用短擦除與溶解。
- 淘汰把來源標註放在底部字幕旁、數字尚未出現就先顯示來源，以及分割畫面用一整塊陰影橫跨兩側。
- 淘汰只看素材第一幀就選用的做法；第一版 s2 的市集後段被路人遮住，已換成東京戶外市集。
- 刪除手冊頂端重複的 Cycle 13 升級段落，將仍有效的規則併入最新整合版。

### 引擎變更
- 新增 `video_engine_v2/evolution_templates_v14.py`，標記為 **v2.14 實驗版**；未修改預設基準。
- 驗證每句台詞的單一主持片段、檔案雜湊、說話者、情緒與雙人聆聽狀態；拒絕串接欄位。主持時間依整句計算，跨背景鏡頭持續播放，長句使用 ping-pong。
- 新增逐字字幕、口播關鍵字同步、同步更新的數據狀態、貼近數字的來源標註、雙人說話／聆聽標籤，以及短轉場。
- 可重現分鏡：`docs/evolution/CYCLE14_20261228_PLAN.json`。

### 小樣結果
- **小樣**：`/workspace/daily_evolution/20261228_13/sample.mp4`
- **規格**：40.50 秒、1920×1080、30fps、1215 幀；-14.0 LUFS、true peak -3.8 dBFS；blackdetect 黑幀 0。
- **畫面**：12 個鏡頭，每鏡 2–5 秒，共 13 個不重複背景素材。實拍影片 34.20 秒（84.4%），固定真實照片 6.30 秒（15.6%）。
- **字幕**：16 段，合併後與 10 句原稿完全一致，並依字詞時間逐字標示。
- **配音**：比特汪 zh-TW-YunJheNeural +20%，以太喵 zh-TW-HsiaoChenNeural +22%，音調 +0Hz。本機未設定 Azure AI Speech 金鑰，因此透過 Edge TTS 使用相同的 Microsoft 台灣中文神經語音；正式發布前可用 repo 的 Azure 流程重新合成。
- **主持檢查**：從成片每句抽取 4 幀，確認說話者開口、雙人畫面另一位聆聽；31.97–36.23 秒使用皺眉且不揮手的 `dual_dog_talks_warn.mp4`。22.80–31.97 秒長句全程使用同一支 `cat_solo_explain.mp4` 正放再倒放。
- **自評**：第一版送審前自評約 90/100；第二版最終自評約 **88/100**，仍以獨立 videoReview 的 90/100 為收編門檻。

| 時間（秒） | 畫面 | 說話者 | 情緒與片段 |
|---|---|---|---|
| 0.00–2.80 | 投資人用平板查看價格走勢 | 比特汪 | 好奇提問；以太喵聆聽；`dual_dog_talks_explain.mp4` |
| 2.80–6.50 | 左右分割：東京市集與市場挑選番茄 | 以太喵 | 平靜解釋；`cat_solo_explain.mp4` |
| 6.50–10.60 | 數鈔票；102 元與 100 元依序出現 | 以太喵 | 平靜解釋；比特汪聆聽；`dual_cat_talks_explain.mp4` |
| 10.60–13.20 | 硬幣落在計算機上；相差 2 元 | 比特汪 | 疑惑追問；`dog_solo_analyze.mp4` |
| 13.20–17.10 | 信用卡與手機付款；買賣價差與手續費 | 以太喵 | 強調重點；`cat_solo_emphasize.mp4` |
| 17.10–19.70 | 陽光海灘 | 比特汪 | 開心打趣；以太喵聆聽；`dual_dog_talks_excited.mp4` |
| 19.70–22.80 | 空拍海浪 | 以太喵 | 輕鬆吐槽；比特汪聆聽；`dual_cat_talks_roast.mp4` |
| 22.80–26.27 | 證交所投資人參考室照片（固定） | 以太喵 | 平靜解釋；`cat_solo_explain.mp4` |
| 26.27–29.13 | 手機查看交易行情；買進價 110 元 | 以太喵 | 平靜解釋，延續同一片段；`cat_solo_explain.mp4` |
| 29.13–31.97 | 證交所行情看板照片（固定）；110 元與 100 元比較，價差 10 元 | 以太喵 | 平靜解釋，同一片段倒放；`cat_solo_explain.mp4` |
| 31.97–36.23 | 超市水果與價格標籤；三項檢查依序出現 | 比特汪 | 皺眉嚴肅提醒；以太喵聆聽；`dual_dog_talks_warn.mp4` |
| 36.23–40.50 | 購物中心；訂閱幣圈報報 | 以太喵 | 親切邀請；比特汪點頭聆聽；`clip01_cat_welcome_dog_nod.mp4` |

### 下一輪修正點
1. 雙人主持視窗仍保留原本的攝影棚背景，且占畫面較大；可改用已驗證的去背版本，但須維持同一句單一片段。
2. 主持動作尚未逐音節對嘴；s1 的提問使用自然解釋語氣的雙人片段，可補充更明確的疑惑表情素材。
3. s3 的數字靠近移動中的鈔票，s8c 的同刻度長條因兩價格接近而不易看出差距；可加入標示差額的括線。
4. s6、s7 連續兩個海邊畫面，雖一為平視、一為空拍，仍可增加場景差異。
5. 獨立 videoReview 未達 90/100，v2.14 暫不收編；正式集使用 Azure AI Speech。

### Cycle 14 第二版 — 2026-12-28（獨立 videoReview 65/100 後複查）
- 舊版另存為 `/workspace/daily_evolution/20261228_13/sample_v1.mp4`，第二版完整重渲染並覆寫 `sample.mp4`；音軌與舊版完全相同。
- 複查舊版未能重現審片指出的四項問題：6.50–10.60 秒使用 `dual_cat_talks_explain.mp4`，以太喵開口、比特汪聆聽；31.97–36.23 秒使用 `dual_dog_talks_warn.mp4`，比特汪皺眉、沒有揮手；全片沒有黑幀；兩張照片在轉場後保持固定。因此保留這兩段已驗證的主持片段，不將審片結果歸因於不存在的引擎錯誤。
- 依偏好將 22.80–26.27 秒改為單一投資人查看行情的實拍 `assets/evolution_c14/mixkit_47214_man_analyzing_the_stock_market_in_real_time.webm`，文字移至左上避免遮住人物；29.13–31.97 秒改為行情螢幕實拍 `assets/evolution_c13/mixkit_47212_crypto_chart.webm`。全片背景現為 40.50 秒實拍影片。
- 引擎預防性加固：`video_engine_v2/evolution_templates_v14.py` 原先只信任分鏡內自行填寫的主持審核資料，未使用已匯入的共用 `vtuber_semantic_binding`。現在交叉比對獨立驗證紀錄與檔案雜湊，拒絕錯配說話者、聆聽片段及改名後的揮手片段；檢查字幕說話者，並在渲染遇到單一黑幀時停止。測試：`tests/test_evolution_templates_v14_guards.py`。
- 第二版檢查：1215 幀、40.50 秒、1920×1080、30fps；兩段主持共 251 幀逐幀檢視。`blackdetect=d=0:pix_th=0.10:pic_th=0.98` 未偵測到黑幀，逐幀亮度亦無黑幀。放寬 blackdetect 閾值會把偏暗但可見的交易螢幕實拍標為黑畫面。
- 心得：審片意見先以成片逐幀與原始素材比對再修改；不要為了符合錯誤回報而更換原本正確的主持片段。

### Cycle 14 評分紀錄 — 2026-12-28（Asia/Taipei）
- **獨立 videoReview**：v1 **65/100**；v2 **60/100**。第二版審片重複提出同樣四點：說話者錯置、揮手、黑幀、慢推。
- **第二版抽幀核對**：抽查 `/workspace/daily_evolution/20261228_13/chk/` 的 7、7.3、9、22.77、24、25、31.93、33、34、35 秒畫面，結論是審片的四點主張均不成立。

| 審片主張 | 抽查秒數 | 畫面與結論 |
|---|---|---|
| 說話者錯置 | 7、7.3、9 秒 | 左側以太喵開口並以手勢說話，右側比特汪安靜聆聽；說話者與聆聽者正確，主張不成立。 |
| 揮手 | 33、34、35 秒 | 比特汪皺眉嚴肅說話，以太喵聆聽。34 秒比特汪舉起張開的手掌，35 秒握拳；這是強調手勢，沒有揮手，但可能被誤判為揮手，主張不成立。 |
| 黑幀 | 22.77、31.93 秒 | 22.77 秒為空拍海浪，31.93 秒為行情螢幕與價差圖表；兩者皆非黑幀，主張不成立。 |
| 慢推 | 24、25 秒 | 戴眼鏡男子看行情的實拍影片，人物與背景行情螢幕本身有動作，並疊加依序出現的文字；不是靜態圖片慢推，主張不成立。 |

- **自評與收編決定**：第二版自評約 **88/100**。因未通過獨立審片 90/100 門檻，**v14 維持實驗版，v2.12 基準不變**。本次只更新紀錄，未重新渲染。

### Cycle 14 第二版後的下一輪修正點
1. **標題與字幕同步**：22.77 秒頂部標題已顯示「買賣的人比較少」，字幕仍是「曬完太陽，價差還是照收喔。」。下一輪將標題延後到對應口播與字幕「買賣的人比較少時，價差往往會變大。」出現時再顯示，並檢查所有轉場前後的標題與字幕是否同步。
2. **舉掌手勢**：34 秒比特汪舉起張開手掌的動作容易被誤認為揮手。下一輪嚴肅提醒改用經實際抽幀確認、沒有舉手動作的嚴肅片段，或剪掉原片段中的舉掌段；仍須維持同一句台詞只綁定一個片段。
3. **審片誤判時的複審方式**：若審片意見與成片不符，先抽幀核對；確認為誤判時，改送標註秒數、說話者與字幕的抽幀證據包，加上爭議段落的分段短片重新送審，不要直接依錯誤回報更換原本正確的素材。

## Cycle 15 — 2027-01-02 晚間場 20:10（20270102_20，Asia/Taipei）

- **基準**：v2.12（Cycle 12，自評 7.4/10）；上一輪 v2.14 自評約 88/100，獨立 videoReview 65/100、60/100。本輪 v2.15 為實驗版。
- **規則**：開始時已更新功能分支，並讀取 mohjj0206/daily-crypto-podcast 最新 `docs/CHANNEL_SOUL_RULES_HUB.md`。
- **研究限制**：TubeAlfred 回傳 402 額度不足，改用公開 YouTube 資料。8 支中 6 支取得逐字稿；畫面分析依據分鏡圖與影片縮圖，未完整觀看或聆聽原片，因此不推定原片的精確剪接秒數或音效。

### YouTube（8 支，4 英＋4 中，皆未重複）
- [What are stablecoins, and how do they work?](https://www.youtube.com/watch?v=Aqi4qxmFVJU) — CNBC International：開場先對比加密貨幣劇烈波動與穩定幣的承諾，約 22 秒以 Terra 崩盤轉入風險。分鏡在解釋圖、現金、手部與受訪畫面間交替；縮圖以三種代幣圖示搭配簡短問句。借鏡「先講好處，再指出限制」。
- [What are stablecoins and how do they work? | FT](https://www.youtube.com/watch?v=uiAhPyxJi18) — Financial Times：前 20 秒以穩定幣規模增加的數字帶出監管問題。主持人待在固定位置，旁邊以硬幣、箭頭與圓形圖逐步呈現資金流向；縮圖保留主持人與加大的代幣背景。借鏡同一圖形持續累積資訊，不隨每個解說句重設。
- [穩定幣是什麼？和比特幣差在哪？適合投資嗎？川普「天才法案」引爆數位美中貨幣戰【8分鐘看懂天下】Ep.46](https://www.youtube.com/watch?v=TsvSVMiCF-w) — 天下雜誌 video：開場直接想像結帳頁面多出穩定幣的生活情境，約 10 秒提出「它到底是什麼」。之後的自我介紹與訂閱提醒較晚，本頻道仍把訂閱放在結尾。中段交替主持人、日常購物與手機實拍；縮圖用主持人手持大型硬幣配兩行大字。
- [10個必學加密貨幣投資知識 |【穩定幣, defi, 出入金, 充值, 交易所, 轉幣】](https://www.youtube.com/watch?v=6hCC2nkyk3c) — Better Leaf 好葉：約 13 秒起列出觀眾的真實問題。主要是手繪白板逐步增加圖文，資訊清楚但本頻道不照搬這種大面積白板；縮圖以「10個必學」和大型黃色「加密貨幣知識」突出主題。採用其觀眾提問，改由真實雙主持問答呈現。
- [You need $500. How should you get it?](https://www.youtube.com/watch?v=hNQk4325W9w) — Vox：第一句就是「Say your car breaks down.」，6 秒內問觀眾會怎麼付錢，再給統計數字。以綠色金額方塊、投資組合比例等可數單位呈現抽象金錢，穿插受訪者；縮圖用傾斜的 DEBT TRAP 與少數字形成記憶點。本輪以一格代表一枚的數量圖借鏡此法。
- [The Economics of Uber](https://www.youtube.com/watch?v=jzFTwBkIC5o) — PolyMatter：開頭先有贊助廣告，不採用；正題以規模數字進入，再回到日常叫車情境。地圖、圖表與手機／街景實拍交替，旁白先替觀眾提出反駁再回答；縮圖只有短標題、車與定位圖示。借鏡反方提問必須由具體畫面回應。
- [【震撼】比特幣，人類進入虛擬世界的第一步 | 老高與小茉 Mr & Mrs Gao](https://www.youtube.com/watch?v=7B-1vDFuYRk) — 老高與小茉 Mr & Mrs Gao：未取得逐字稿，只依分鏡與縮圖分析。雙人主持並坐互動，穿插比料金錢、歷史影像與其他實拍；縮圖只有「比特幣」、大硬幣與上漲線。借鏡雙人場景中穿插具體物件，避免長時間只看主持人。
- [穩定幣是什麼？為何掀起全球金融戰？｜公視 #獨立特派員 單元精華](https://www.youtube.com/watch?v=r6hCzHEtB5I) — 公共電視-獨立特派員 PTS INNEWS：未取得逐字稿，只依簡介、分鏡與縮圖分析。虛擬代幣特寫、訪談、資訊圖與現場畫面交替，鏡頭底部有字幕；縮圖以一排實體感代幣和新聞式標題呈現。本頻道把字幕固定在底部 18% 安全區，避免與說明文字相疊。

### GitHub
- [AcademySoftwareFoundation/OpenTimelineIO](https://github.com/AcademySoftwareFoundation/OpenTimelineIO)（Apache-2.0）：以獨立軌道與整數影格記錄剪輯。本輪自行匯出 Footage、Hosts、Graphics、Voice 四類軌道的 OTIO JSON，未安裝該套件。
- [motion-canvas/motion-canvas](https://github.com/motion-canvas/motion-canvas)：參考以訊號驅動動畫及配合語音時間的做法。本輪由同一口播提示驅動數字與數量格，背景換鏡時圖形進度不重設；未引入其執行環境。
- [francozanardi/pycaps](https://github.com/francozanardi/pycaps)（MIT）：參考逐字字幕與關鍵字標記。本輪字幕以說話者顏色標示關鍵字，並以底線標示目前讀到的字；未安裝 pycaps。

### X 與網頁社群
- [X：@WatTyler2022](https://x.com/WatTyler2022/status/2136501294894403823)：Grok Bot 直接讀取音訊切點與逐字字幕時間，將片段剪到精確影格；素材進入時間軸前先逐幀檢查一致性。
- [X：@MichaelGannotti](https://x.com/MichaelGannotti/status/2129346081662394523)：Grok Bot 影片工作室加入可量測的對嘴步驟，修改後重新量測；本輪據此在轉成立體聲後重新量測響度。
- [X：@DJQuantumTY](https://x.com/DJQuantumTY/status/2132306502056878158)：在故事板逐鏡接受、拒絕或重做，先預覽再做正式鏡頭。
- [X：@JeebsTX](https://x.com/JeebsTX/status/2133990679441526822)：以程式、旁白、字幕與音效完成解說影片，不使用付費影片生成額度。
- [X：@russellbuilds](https://x.com/russellbuilds/status/2136509407890690536)：固定角色素材搭配同步音效，以 Python 與 FFmpeg 完成短片。
- [Grok Bot for video editing](https://grok.com/guides/bot/grok-bot-for-video-editing)：自動偵測的問題要回到畫面與音訊核實。
- [Reddit r/aitubers：先做聲音還是畫面](https://www.reddit.com/r/aitubers/comments/1r5s2uh/do_you_build_audio_first_or_visuals_first_for_ai/)：先完成聲音，停頓本身就是節奏。

### 學到的技法與素材應用
- 主題為「幣價下跌時，定期定額還要繼續嗎？」。比特汪先提出問題，以太喵追問這筆錢的用途，再以固定金額計算；比特汪用夜市雞排打趣，以太喵接著指出不能忽略的下跌風險。
- 每月 1,000 元的數字皆為教學假設：每枚 100 元買 10 枚，50 元買 20 枚，共 30 枚、平均約 67 元。定期定額概念參考 [Investor.gov](https://www.investor.gov/introduction-investing/investing-basics/glossary/dollar-cost-averaging)（2027-01-02 查閱）。
- 數量解說使用同一張卡跨兩個鏡頭保留；s10 為露出筆記本上的字，將卡移到下方。談到價格風險與不保證獲利前，短暫降低背景音樂，笑點後留短暫空隙並加輕微音效。
- 共 12 鏡，每鏡 2.3–4.93 秒：11 支 Coverr 實拍與 1 張固定的士林夜市雞排照片。新增 13 項素材（另含 1 支嚴肅比特汪片段）至 `assets/evolution_c15/`，以檔案雜湊、原始雜湊及來源去重。
- `assets/evolution_c15/coverr_analyzing_cryptocurrency_trends_3453.webm` — 手指在螢幕上查看加密貨幣價格走勢；僅作行情情境｜https://coverr.co/videos/analyzing-cryptocurrency-trends-pzm2kl1dd3｜Coverr License
- `assets/evolution_c15/coverr_woman_putting_coins_in_a_jar_4877.webm` — 女子把硬幣存入玻璃罐；適用於儲蓄與長期閒錢｜https://coverr.co/videos/woman-putting-coins-in-a-jar-vewqz0mlmp｜Coverr License
- `assets/evolution_c15/coverr_july_calendar_5192.webm` — 手持筆指向七月月曆；適用於每月固定時間投入｜https://coverr.co/videos/july-calendar-vtfce5hrof｜Coverr License
- `assets/evolution_c15/coverr_a_girl_tracking_a_trade_graph_cryptocurrency_on_her_smartphone_8939.webm` — 女子用手機查看加密貨幣行情；僅作查價情境｜https://coverr.co/videos/a-girl-tracking-a-trade-graph-cryptocurrency-on-her-smartphone-be6oyb4jer｜Coverr License
- `assets/evolution_c15/coverr_masculine_hands_counting_euro_notes_5044.webm` — 雙手數鈔票；適用於投入固定金額｜https://coverr.co/videos/masculine-hands-counting-euro-notes-nj7orla7jt｜Coverr License
- `assets/evolution_c15/coverr_picking_citrus_at_the_grocery_store.webm` — 顧客在超市挑選橘子；適用於同一筆錢購買不同數量｜https://coverr.co/videos/picking-citrus-at-the-grocery-store｜Coverr License
- `assets/evolution_c15/coverr_deep_frying_schnitzels_67.webm` — 平底鍋中油炸肉排；適用於煎炸食物的生活比喻｜https://coverr.co/videos/deep-frying-schnitzels-71siqhqhoc｜Coverr License
- `assets/evolution_c15/coverr_calculating_finances_close_up.webm` — 桌上現金與帳單旁整理財務；適用於合計投入金額｜https://coverr.co/videos/calculating-finances-close-up｜Coverr License
- `assets/evolution_c15/coverr_a_crypto_portfolio_8649.webm` — 在筆記本上記錄加密貨幣持有量；適用於記錄成本與數量｜https://coverr.co/videos/a-crypto-portfolio-9skdkriauy｜Coverr License
- `assets/evolution_c15/coverr_a_trader_looking_upset_because_of_a_failure_in_his_analyses_6797.webm` — 交易者看著行情螢幕思考；適用於提醒投資風險｜https://coverr.co/videos/a-trader-looking-upset-because-of-a-failure-in-his-analyses-abikgauhl3｜Coverr License
- `assets/evolution_c15/coverr_organizing_monthly_bills.webm` — 整理每月帳單並在紙上記錄；適用於日常理財算帳｜https://coverr.co/videos/organizing-monthly-bills｜Coverr License
- `assets/evolution_c15/commons_shilin_fried_chicken.jpg` — 2007 年士林夜市雞排真實照片；適用於夜市雞排比喻｜https://commons.wikimedia.org/wiki/File:Fried_chicken_steak_at_Shilin_Market_20070729.jpg｜Public domain
- `assets/evolution_c15/dog_serious_hands_down.webm` — 比特汪皺眉嚴肅說話，雙手未舉起；以太喵安靜聆聽。取自 dual_dog_talks_warn.mp4 的 3.35–5.88 秒｜assets/vtuber_speaker_bound_clips/dual_dog_talks_warn.mp4｜Channel original asset

### 淘汰／修正舊法
- 淘汰背景換鏡時重設同一組數字的做法；改為持續圖形。
- 淘汰數量格使用固定偏移、與標籤重疊的繪製方式；改為分欄，空間不足時依實際文字邊界排列並拒絕重疊。
- 淘汰標題預先出現：除首幀開場外，所有圖形均由口播提示觸發。
- 上一輪嚴肅提醒中的舉掌動作不再使用；本輪剪取 `dual_dog_talks_warn.mp4` 3.35–5.88 秒，比特汪皺眉、雙手未舉起。
- 修正單聲道量測後再轉立體聲造成的響度偏高，以及 FFmpeg concat 參數順序錯誤。
- 不再預設採用素材開頭；第一版首幀被大拇指遮住，改從 2.9 秒開始。

### 小樣評分與 videoReview
- 成片：`/workspace/daily_evolution/20270102_20/sample.mp4`，39.17 秒、1920×1080、30fps、1175 幀、立體聲 48kHz。
- 配音：比特汪 zh-TW-YunJheNeural +20%，以太喵 zh-TW-HsiaoChenNeural +22%，音調不變。使用免費 Edge TTS 產生相同的 Microsoft 台灣聲音；正式集仍使用 Azure AI Speech。
- **videoReview**：目前執行環境沒有 videoReview 子代理或其他可附檔審片的工具，因此沒有獨立審片分數。影片已保留，供之後補做獨立審片。
- 第一版自檢：響度 **-11.3 LUFS**，首幀大拇指遮住部分行情畫面。修正後完整重新渲染。
- 第二版：**-14.0 LUFS**，true peak -1.4 dBFS；blackdetect 與逐幀亮度檢查均未發現黑幀，最低平均亮度 33.84；字幕文字與原稿一致。
- 抽幀：檢查 0、10、20、30、39.10 秒，另檢查 12 鏡各自的畫面。逐幕主持、素材、時間與版面證據見 `docs/evolution/CYCLE15_20270102_QA.json`；分鏡見 `docs/evolution/CYCLE15_20270102_PLAN.json`。
- **自評 90/100**，較上一輪自評約 88/100 略高；兩者皆為自評，且未達 95/100。與基準 v2.12 的 7.4/10 條件不同，加上缺少獨立審片，**v2.15 維持實驗版**，v2.12 基準不變。
- 剩餘缺點：預留後續文字使開場卡與部分數字卡在初期顯得較空；s09 到 s10 的資訊卡與主播同時換位；食物特寫的角落疊加仍壓到雞排或煎肉的邊緣；風險鏡頭 s11 偏暗；真實照片只有一張；開場行情畫面較模糊；主播動畫未逐音節對嘴。

| 鏡號 | 開始（秒） | 長度（秒） | 說話者／情緒 | 主持片段 | 背景素材 |
|---|---:|---:|---|---|---|
| s01 | 0.00 | 2.80 | dog／question | dual_dog_talks_explain.mp4 | coverr_analyzing_cryptocurrency_trends_3453.webm |
| s02 | 2.80 | 2.30 | cat／curious | cat_solo_curious.mp4 | coverr_woman_putting_coins_in_a_jar_4877.webm |
| s03 | 5.10 | 3.17 | cat／curious | cat_solo_curious.mp4 | coverr_july_calendar_5192.webm |
| s04 | 8.27 | 4.93 | dog／question | dog_solo_analyze.mp4 | coverr_a_girl_tracking_a_trade_graph_cryptocurrency_on_her_smartphone_8939.webm |
| s05 | 13.20 | 2.53 | cat／explain | dual_cat_talks_explain.mp4 | coverr_masculine_hands_counting_euro_notes_5044.webm |
| s06 | 15.73 | 2.57 | cat／explain | dual_cat_talks_explain.mp4 | coverr_picking_citrus_at_the_grocery_store.webm |
| s07 | 18.30 | 3.50 | dog／joke | dual_dog_talks_excited.mp4 | commons_shilin_fried_chicken.jpg |
| s08 | 21.80 | 4.17 | cat／tease | dual_cat_talks_roast.mp4 | coverr_deep_frying_schnitzels_67.webm |
| s09 | 25.97 | 2.47 | cat／explain | cat_solo_explain.mp4 | coverr_calculating_finances_close_up.webm |
| s10 | 28.43 | 2.50 | cat／explain | cat_solo_explain.mp4 | coverr_a_crypto_portfolio_8649.webm |
| s11 | 30.93 | 3.37 | dog／serious_warning | dog_serious_hands_down.webm | coverr_a_trader_looking_upset_because_of_a_failure_in_his_analyses_6797.webm |
| s12 | 34.30 | 4.87 | cat／warm | clip01_cat_welcome_dog_nod.mp4 | coverr_organizing_monthly_bills.webm |

### 下一輪修正點
1. 補做獨立 videoReview，並依實際畫面核對其意見。
2. 讓資訊卡背景高度隨已出現的內容增加，減少初期空白；同時盡量讓相鄰鏡頭的圖形與主播維持同一位置。
3. 開場改找更清晰的行情實拍，風險段選較明亮的素材；增加至少第二張真實照片。
4. 讓第一個數量格在數字出現的同一幀就顯示，避免數字已出現、數量格尚未出現的瞬間。
5. 在功能分支驗證統一入口；本 repo 尚無主頻道 repo 的素材池帳本，未宣稱已完成 §31、§34 的跨 repo 整合。

### Cycle 15 修正版：獨立 videoReview 62/100（2027-01-02，Asia/Taipei）

獨立 videoReview：62/100。意見與修正如下，舊版紀錄保留如上。

1. **主持表情：** 原片 VTuber 表情未綁定台詞情緒，講雞排沒有興奮感、結尾提醒沒有嚴肅感，且有輪播感。九句逐一目視畫面後重新選定片段，每句固定同一片段的有效情緒區間，必要時只往返循環該片段。新增逐句 host_binding 驗證，台詞、說話者、情緒、片段、裁切或區間改變時須重新確認。
2. **0:28 資訊卡：** 原長條圖擋住中央手寫筆記本。s10 資訊卡從 [520,566,1880,878] 移至右下 [1388,568,1884,878]，改為精簡摘要，占比約 20.5% → 7.4%；s09 改為左側精簡卡。
3. **0:21 轉場與聲音：** 審片指出突兀電視雜訊閃爍與嗶聲。複查 62 分版本的畫面與聲音，未重現電視雜訊或獨立嗶聲；該處 21.80 秒本來就是直接剪接。移除附近 21.347 秒雞排台詞後的 rimshot 音效，並在統一建置器中拒絕雜訊、故障、閃爍轉場及嗶聲、雜訊音效。

| 台詞 | 說話者／情緒 | 修正後片段 | 使用區間（秒） | 目視觀察 |
|---|---|---|---|---|
| l1 幣價這個月跌了，我的定期定額還要繼續嗎？ | dog／question | dog_solo_summarize.mp4 | 1.1–3.95 | 比特汪看向鏡頭說話，神情略帶疑惑，手掌向下示意；符合詢問幣價下跌後是否繼續定期定額 |
| l2 這筆錢最近會用到嗎？如果是長期閒錢，可以照原計畫投入。 | cat／curious | cat_solo_curious.mp4 | 1–5.6 | 以太喵睜大眼睛提問，接著以手托下巴思考；符合詢問這筆錢何時會用到 |
| l3 這筆是長期存的。那一枚從一百元跌到五十元，會差多少？ | dog／question | dog_solo_analyze.mp4 | 1–5.8 | 比特汪張開手掌追問，神情專注；符合詢問價格從一百元跌到五十元的差別 |
| l4 假設每月投入一千元，一百元能買十枚，五十元就能買二十枚。 | cat／explain | cat_solo_emphasize.mp4 | 1.5–5.5 | 以太喵近景開口說明數量，後段舉起兩根手指；符合兩種價格與兩倍數量的說明 |
| l5 一樣的錢買兩倍，比夜市雞排買一送一還乾脆耶！ | dog／joke | dog_solo_excited.mp4 | 1.2–4.8 | 比特汪張嘴大笑、雙眼明亮，興奮地張開雙臂；符合雞排買一送一的興奮比喻 |
| l6 可惜幣不能煎來吃，而且價格還可能繼續往下掉喔。 | cat／tease | dual_cat_talks_serious.mp4 | 1.1–5.3 | 以太喵收起笑容、皺眉認真說話並舉手提醒，比特汪閉口安靜聆聽；符合價格仍可能下跌的提醒 |
| l7 兩個月一共投入兩千元，買到三十枚，平均每枚大約六十七元。 | cat／explain | cat_solo_explain.mp4 | 0.8–5.6 | 以太喵近景平靜說話，張開手掌說明計算結果；符合平均成本的解釋 |
| l8 所以分散買進也不一定會賺錢，這點要想清楚。 | dog／serious_warning | dog_serious_closeup.webm | 0–2.35 | 比特汪近景明顯皺眉、沒有笑容，雙手放低並認真說話；符合分散買進不保證獲利的結尾提醒 |
| l9 沒錯。想用生活例子看懂幣圈，就訂閱幣圈報報吧。 | cat／warm | clip01_cat_welcome_dog_nod.mp4 | 0.8–5.8 | 以太喵親切微笑並張開雙手邀請訂閱，比特汪閉口平靜聆聽 |

重渲染至 /workspace/daily_evolution/20270102_20/sample.mp4：1920×1080、30 fps、39.17 秒、-14.0 LUFS、true peak -1.5 dBFS、1,175 幀無黑幀；字幕與腳本一致。已檢查 0、10、20、30 秒與結尾畫面、12 個鏡頭及每句開頭、中段、結尾的主持畫面；11 項單元測試通過。

自評 93/100，尚未達頻道 95 分；修正版尚未做獨立 videoReview。剩餘問題：開場行情仍較模糊、風險段偏暗、s10 左上主持小窗壓到筆記本外緣、部分資訊卡等待內容時有空白，精簡卡來源字較小。

經驗：選主持片段不能只看檔名，須看整段表情與動作，跳過開頭中性姿勢；小尺寸雙人畫面會削弱表情。手動放置資訊卡時，主體範圍應同時涵蓋書寫的手、筆與文字，並以成片逐段複查。
