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
