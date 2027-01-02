# VTuber 語意綁定升級紀錄（2026-12-28）

適用範圍：幣圈報報所有系列，共用引擎 `video_engine_v2/`，分支 `feat/vtuber-30fps-engine-v2`。

## 背景

頻道主審看「防詐騙宣導」第一集時指出：VTuber 動畫自己輪播，完全不管台詞內容。重做版把每一句台詞鎖到一支經過畫面確認、符合說話者與情緒的動作，頻道主確認「這集可用」，並要求之後所有影片都用同樣方式處理。本文件記錄把這套做法移植回共用引擎的內容。

## 根本原因（已淘汰）

- `HOST_FOLLOW` 對照表 + `host_chain()`（防詐騙第一集初版 `qa_upgrade/host_fn.py`）：台詞比單支動作長（約 6 秒）時，會把「後續動作」串接上去，例如 `dog_warn -> dual_dog_warn -> dog_analyze`，甚至跨到雙人／單人與不同情緒。
- 共用引擎裡同類的做法：
  - `AnimationDirector` 的防重複冷卻、相鄰情緒備援池、單人／雙人構圖交替，排序時「不要重複」優先於內容關鍵字。
  - `select_mixed_30fps_clip` 會因為長度不夠而換掉指定動作，並避開上一支動作。
  - 各系列 builder 把一句長台詞切成多個子鏡頭，再用不同動作填滿：`max_studio = 4.45 / 4.25`、`n_sub = ceil(beat_dur / 4.0)`、`pool[idx % len(pool)]`、`v3_pool[vt_idx_cat % len(v3_pool)]`、`enforce_shot_safety()` 的 `alt_vtuber_clip()` 輪替、bitdog 把 shocked_drama 長句接上 `dog_solo_excited.mp4`、喵懂幣圈 Shorts 把長句切成 shock → serious。
  - 長度超過安全上限時改用 fallback（excited / confident），或凍結最後一格（`tpad=stop_mode=clone`）、直接報錯。
  - `speaker_vtuber`、`series_video_builder`、新手系列等以 `-stream_loop -1` 直接跳回開頭循環，接縫會跳格。

## 新規則

1. 一句台詞只綁定一支動作，且必須符合說話者與情緒。
2. 完全停用自動輪播、串接、round-robin。
3. 台詞比動作長（例如超過 6 秒）時，對同一支動作做無縫 ping-pong（正放 → 倒放，去掉轉折重複格）。
4. 只有腳本明確寫出帶時間碼的語氣轉換時，同一句內才可以換動作，格式為 `[(clip, seg_dur, ss), ...]`，例如防詐騙 `b02`：`[("dual_dog_warn", 9.60, 0.0), ("dual_dog_explain", None, 0.0)]`。
5. 不盲信檔名，選動作前先查下方已驗證清單。

## 程式變更

| 檔案 | 變更 |
|---|---|
| `video_engine_v2/vtuber_semantic_binding.py`（新增） | 共用模組：`render_single_bound_clip`、`render_bound_host_track`（支援明確語氣轉換清單）、`bound_playback_source`、`decode_bound_frames`、`pingpong_frame_indices`、`enforce_verified_clip`、`VERIFIED_CLIP_MANIFEST`；`HOST_FOLLOW = {}`、`AUTO_CLIP_ROTATION_ENABLED = False`。 |
| `video_engine_v2/vtuber_emotion_router.py` | 選擇動作只看情緒與肢體語言；拿掉長度過濾、避開重複、冷卻、相鄰情緒備援、構圖交替；指定動作一律優先；警告類動作移除 `dog_solo_warn.mp4`，改用 `dual_dog_talks_warn.mp4`。 |
| `video_engine_v2/speaker_vtuber.py` | `("dog", "solo", "warn")` 改指向 `dual_dog_talks_warn.mp4`；`-stream_loop` 改為同一支動作 ping-pong。 |
| `video_engine_v2/series_video_builder.py` | `decode_vtuber_frames` 改為同一支動作 ping-pong。 |
| `video_engine_v2/vtuber_clip_library.py` | 未修改：原本就是同一支動作的 boomerang，且依每個 beat 的內容選動作。 |
| `build_advanced_lesson01.py`、`build_book_psychology_of_money.py`、`build_book_layered_money_v2.py` | 不再把一句台詞切成多個攝影棚子鏡頭；取消 `safe_max` 截短與凍結；長句改為 ping-pong。 |
| `build_bitdog_ep06_mtgox_v9.py` | 移除 shocked_drama 接 `dog_solo_excited` 的拆句；移除超長報錯；Shorts 不再拆成兩段並中途換情緒；長句 ping-pong。 |
| `build_interview_ep03_saylor_v9.py`、`build_book_ep05_layered_money_v9.py` | `enforce_shot_safety` 不再把一句拆成替代動作（僅 interview）；Shorts 不再拆子鏡頭；移除 `% len(v3_pool)` 輪播與因長度改用 fallback；長句 ping-pong。老莫片段維持原邏輯（老莫已停產）。 |
| `build_xrp_deep_dive.py` | 移除 `pool[idx % len(pool)]` 輪播與 5.4 秒拆段；整句使用綁定動作並 ping-pong。 |
| `build_miaodong_v2.py` | 移除「零連續重複」的拆句換動作；Shorts 不再把長句切成 shock → serious；長句 ping-pong。 |
| `build_beginner_ep04`–`ep10_main.py` | 主持動作的 `-stream_loop` 跳接循環改為同一支動作 ping-pong。 |
| `tests/test_vtuber_emotion_router.py` | 原本要求輪播的測試改為要求同一句台詞維持同一支動作。 |

## 畫面稽核結果

以每秒抽格或 8 格接觸表逐支檢查。

### 檔名誤導

- `assets/vtuber_speaker_bound_clips/dog_solo_warn.mp4`：開頭偏中性，約 3 秒後比特汪**微笑並舉起爪子揮手**。**嚴肅警告不可使用**，改用 `dual_dog_talks_warn.mp4`。
- `assets/vtuber_speaker_bound_clips/dual_dog_talks_warn.mp4`：比特汪全程嚴肅、皺眉、沒有揮手，以太喵安靜聆聽。這才是真正的嚴肅警告動作。

### 2026-12-27 新增的 13 支動作

風格分兩類，同一個連續主持鏡頭內不要混用：
- **v3 單人橢圓框**（`v3_solo_oval`）：1280x720，單一主持人置中於金色橢圓框，背景是深藍布幕與暖色光點。
- **雙人攝影棚**（`duo_studio`）：1920x1080，以太喵在左、比特汪在右，坐在攝影棚桌前，與 `vtuber_v3_clips`、speaker-bound 雙人動作同一場景。

| 動作 | 風格 | 長度 | 畫面確認的情緒／嘴型 | 不適合 |
|---|---|---|---|---|
| `vtuber_v3/woof_v3_talk_serious_analysis.mp4` | v3 單人 | 11.33s | 比特汪全程嚴肅專注，說話，爪子靠近胸前 | 玩笑、嗨、開心 CTA |
| `vtuber_v3/woof_v3_talk_shocked_drama.mp4` | v3 單人 | 4.87s | 開頭微笑，約 1–2 秒張嘴驚訝並舉爪，約 3 秒後回到微笑（同一支內情緒有變化） | 嚴肅警告 |
| `vtuber_v3/woof_v3_talk_confident.mp4` | v3 單人 | 11.93s | 微笑、自信地說話並攤手，親切但不嚴肅 | 嚴肅警告 |
| `vtuber_v3/woof_v3_talk_cheerful_laugh.mp4` | v3 單人 | 11.93s | 開心笑、說話 | 嚴肅警告、危機 |
| `vtuber_v3/woof_v3_listen_nod.mp4` | v3 單人 | 11.10s | 嘴閉、淡淡微笑、輕點頭，是聆聽狀態 | 比特汪正在說話的台詞 |
| `vtuber_v3/meow_v3_talk_serious_warning.mp4` | v3 單人 | 5.97s | 以太喵全程皺眉、眼神嚴肅，說話 | 玩笑、開心 CTA |
| `vtuber_v3/meow_v3_talk_shocked_roast.mp4` | v3 單人 | 11.33s | 開頭懷疑，約 2–3.5 秒驚訝並指點，中段短暫笑，之後回到懷疑（同一支內情緒有變化） | 嚴肅警告 |
| `vtuber_v3/meow_v3_talk_excited.mp4` | v3 單人 | 5.70s | 微笑、興奮說話 | 嚴肅警告 |
| `vtuber_v3/meow_v3_talk_warm_cta.mp4` | v3 單人 | 10.43s | 溫暖微笑、平穩說話，約 7.5–8 秒舉爪揮手；適合訂閱 CTA 與結尾 | 嚴肅警告 |
| `vtuber_v3/meow_v3_listen_nod.mp4` | v3 單人 | 4.87s | 眼神放鬆、淺笑、嘴閉、輕點頭，是聆聽狀態 | 以太喵正在說話的台詞 |
| `evolution_c11/c11_duo_dog_serious_30fps.mp4` | 雙人攝影棚 | 7.97s | 比特汪嚴肅說話並比手勢，約 5.5 秒舉食指強調，以太喵安靜聆聽 | 以太喵說話的台詞、玩笑 |
| `evolution_c12/c12_duo_order_exchange_30fps.mp4` | 雙人攝影棚 | 4.93s | 對話交流：比特汪微笑說話，以太喵聆聽，約 3.5 秒以太喵轉為驚訝 | 嚴肅警告；目前 router 尚未引用，需逐句確認說話者後手動綁定 |
| `evolution_c12/c12_duo_joke_exchange_30fps.mp4` | 雙人攝影棚 | 5.83s | 兩人都微笑或大笑，玩笑鬥嘴 | 嚴肅警告、止血 SOP；目前 router 尚未引用 |

## 驗證

- 修改過的 Python 檔全部通過 `py_compile`，模組可正常 import。
- 實際渲染：14 秒嚴肅警告 → 全程維持 `dual_dog_talks_warn` 並 ping-pong；`dog_solo_warn` 綁定 9 秒時自動換成 `dual_dog_talks_warn` 並 ping-pong；`speaker_vtuber` 的 dog/solo/warn 12 秒輸出同樣維持嚴肅雙人警告。
- `tests/test_vtuber_emotion_router.py`：更新後的綁定測試通過。另外 2 個失敗、1 個錯誤在修改前的 origin 版本就已存在（warm_cta 分類、listener nod），與本次無關。

## 後續注意

- 雙主持畫面要逐一確認誰在說話、誰在聆聽：說話者嘴型要動，聆聽者保持平靜。
- 部分 builder 仍有 B-roll 或老莫的 `stream_loop`，不屬於主持動作輪播。

## vtuber_v4 新增動作（2027-01-03）

本批為攝影棚桌景（深色木桌、銀色麥克風、暖色檯燈），統一轉成 1920x1080、30fps、H.264，並拿掉生成音軌。每一支都抽了多個時間點的畫面逐格確認，不依檔名判斷。原始生成若開頭還在微笑，已裁掉，只登記情緒連續正確的區段。

既有的雙人玩笑／大笑（studio_banter_laugh.mp4、c12_duo_joke_exchange_30fps.mp4）已經夠用，本批沒有重做 banter。

| 檔案 | 長度 | 畫面確認 | 用途 | 不要用於 |
|---|---|---|---|---|
| vtuber_v4/dog_solo_stern_warning_30fps.mp4 | 3.53s | 比特汪單人皺眉、眼神嚴肅、雙手平放桌上，不笑、不揮手。原片約 2.4 秒前在微笑，已裁掉。 | 單人嚴肅警告、懷疑拆解 | 玩笑、揮手問候 |
| vtuber_v4/cat_solo_thinking_skeptical_30fps.mp4 | 5.33s | 以太喵皺眉托腮思考，後段雙手回到桌上、維持懷疑。約 4.0 秒短暫眨眼。開頭開心微笑已裁掉。 | 好書深潛、數據分析、懷疑 | 玩笑、開心 CTA |
| vtuber_v4/dog_solo_thinking_chinrest_30fps.mp4 | 1.77s | 比特汪托腮、望向一側、嘴大致閉著，思考中。只有 1.77 秒，延長時只對這支做 ping-pong。 | 思考、看資料 | 嚴肅警告、玩笑 |
| vtuber_v4/dog_solo_skeptical_analyzing_30fps.mp4 | 2.40s | 比特汪後半段懷疑、眼神收窄、雙手在桌上。不是托腮，也沒有揮手。 | 懷疑分析 | 玩笑、揮手 |
| vtuber_v4/duo_shocked_disbelief_30fps.mp4 | 3.53s | 兩人都睜大眼、張嘴驚訝；以太喵舉起爪子，像在說「等一下」。中段以太喵短暫閉嘴，但仍是擔心表情、爪子仍舉著。開頭微笑已裁掉。 | 冷開場、詐騙揭曉、崩盤反應 | 嚴肅警告、安撫、玩笑 |
| vtuber_v4/duo_calm_reassuring_30fps.mp4 | 5.60s | 兩人平穩、溫和淺笑、雙手在桌上，沒有大笑也沒有揮手。不是嚴肅警告臉。開頭閉眼已裁掉。 | 防詐騙：先不用慌張 | 嚴肅警告、玩笑 |
| vtuber_v4/cat_solo_calm_reassuring_30fps.mp4 | 5.70s | 以太喵單人溫和淺笑、雙手在桌上、輕聲說話。中段短暫閉眼是平靜眨眼，不是大笑，也沒有揮手。 | 防詐騙安撫 | 嚴肅警告、揮手 |
| vtuber_v4/duo_cat_talks_dog_quiet_listen_30fps.mp4 | 5.20s | 以太喵說話並比手勢；比特汪嘴閉、平靜淺笑、雙手在桌上。逐格比對沒有上下點頭，聆聽者幾乎不動。不可標成主動點頭聆聽。 | 雙人安靜聆聽（非點頭） | 主動點頭聆聽、嚴肅警告 |
| vtuber_v4/duo_dog_talks_cat_quiet_listen_30fps.mp4 | 3.50s | 比特汪說話；以太喵嘴閉、看向比特汪，神情專注略帶懷疑。沒有清楚點頭。約原片 4.0 秒後以太喵會開口，所以只保留到 3.7 秒。左緣露出的是她的尾巴。 | 雙人安靜聆聽（非點頭） | 主動點頭聆聽、嚴肅警告 |

### 未入庫

- 第一批雙人安撫、第一批以太喵單人安撫：出現閉眼笑、大笑、舉掌或指向上方，不符合「平穩安撫」，未登記。後來用情緒定格重做的兩支才入庫。
- 第一批兩支雙人聆聽：聆聽者沒有點頭；比特汪說話那支還出現大笑與舉爪。未登記。重做後的兩支只達到閉嘴安靜聆聽，已用誠實檔名入庫。
- 主動點頭聆聽（說話時另一位輕點頭）這次沒有做出來。比特汪單人安撫的定格已做好，但影片生成次數已達本輪上限，沒有生成影片。
- 雙人玩笑大笑沒有重做，因為既有素材已經足夠。

720p 重做片（安撫與安靜聆聽）以 lanczos 放大到 1920x1080，細節會比原生 1080p 來源軟一些。第一批入庫片段來源是 1920x1088，裁成 1920x1080。
