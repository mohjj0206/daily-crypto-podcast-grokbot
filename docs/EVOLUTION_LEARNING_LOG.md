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
