# Cycle 13 逐幕證據清單

檢查方式：FFmpeg 抽取最終影片每幕畫面並逐張檢視；未使用獨立 videoReview，也未完整聆聽全片。

| 幕 | 時間（秒） | 旁白 | 主播動作 | 實際素材與來源 | 結果 |
|---|---|---|---|---|---|
| s1 | 0.00–2.90 | 幣價跌了一半，再漲一半，就能回本嗎？ | 驚訝提問 | assets/evolution_c13/mixkit_47212_crypto_chart.webm — https://mixkit.co/free-stock-video/online-graphs-of-cryptocurrency-47212/ | 抽幀通過 |
| s2 | 2.90–7.03 | 假設一枚幣從一百元跌到五十元，跌幅是百分之五十。 | 平靜解釋 | assets/evolution_c13/mixkit_770_walking_down_stairs.webm — https://mixkit.co/free-stock-video/young-woman-walking-down-the-stairs-770/ | pass3：疊加資料移至左側，未遮住中央人物 |
| s3 | 7.03–9.40 | 那再漲百分之五十，不就回來了？ | 自信地猜錯 | assets/evolution_c13/mixkit_18297_searching_wallet.webm — https://mixkit.co/free-stock-video/man-searching-for-a-banknote-in-his-wallet-close-up-18297/ | 抽幀通過 |
| s4 | 9.40–13.13 | 五十元的一半只有二十五元，漲完才七十五元。 | 強調計算基準 | assets/evolution_c13/mixkit_18263_counting_coins.webm — https://mixkit.co/free-stock-video/hands-of-a-man-counting-coins-close-up-view-18263/ | 抽幀通過 |
| s5 | 13.13–16.33 | 要從五十元回到一百元，得漲百分之百。 | 揭示答案 | assets/evolution_c13/mixkit_43298_climbing_rock.webm — https://mixkit.co/free-stock-video/mountain-climber-climbing-a-huge-rock-43298/ | 抽幀通過 |
| s6 | 16.33–20.90 | 下山搭電梯，上山爬樓梯喔？ / 這座山還沒裝手扶梯。 | 比特汪打趣，以太喵冷面接梗 | assets/evolution_c13/mixkit_43148_couple_walking_forest.webm — https://mixkit.co/free-stock-video/couple-walking-in-the-forest-43148/ <br>assets/vtuber_speaker_bound_clips/dual_dog_talks_excited.mp4 <br>assets/vtuber_speaker_bound_clips/dual_cat_talks_roast.mp4 | pass3：原雙人動畫合成於登山實拍背景 |
| s7 | 20.90–24.60 | 要是一百元跌到二十元，跌幅就是百分之八十。 | 提出更大跌幅 | assets/evolution_c13/mixkit_45181_rollercoaster.webm — https://mixkit.co/free-stock-video/amusement-park-rollercoaster-ride-45181/ | pass3：−80% 字級 210 → 126 |
| s8 | 24.60–27.83 | 二十元要變回一百元，得漲百分之四百。 | 驚訝強調 | assets/evolution_c13/mixkit_50929_indoor_rock_climbing.webm — https://mixkit.co/free-stock-video/a-young-woman-rock-climbing-on-an-indoor-rock-wall-50929/ | pass3：更換為室內攀岩，主播未遮住攀岩者 |
| s9 | 27.83–32.07 | 所以買幣之前，先想清楚自己最多能承受多少損失。 | 認真提醒 | assets/evolution_c13/mixkit_23524_separating_money.webm — https://mixkit.co/free-stock-video/man-separating-money-for-different-budgets-23524/<br>assets/scene_library/videos/wall_street_nyse_street.mp4 — 既有素材庫：assets/scene_library/videos/wall_street_nyse_street.mp4 | 抽幀通過 |
| s10 | 32.07–34.23 | 原來跌得越深，回本的路越陡！ | 理解後總結 | assets/evolution_c13/hehuan_mountain_trail.jpg — https://commons.wikimedia.org/wiki/File:Hehuan_Mountain_Main_Peak_Trails-qwop11714-001.jpg | pass3：照片固定，僅數據與山徑標註動畫 |
| s11 | 34.23–37.93 | 想把幣圈的數學弄懂，歡迎訂閱幣圈報報。 | 親切邀請訂閱 | assets/evolution_c13/mixkit_16119_mountain_ridge.webm — https://mixkit.co/free-stock-video/climber-with-poles-hikes-on-mountain-ridge-16119/ | 抽幀通過 |

## 獨立審片與第三版修正（pass2 → pass3）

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

第三版技術驗證資料：`docs/evolution/CYCLE13_20261228_PASS3_QA.json`。
