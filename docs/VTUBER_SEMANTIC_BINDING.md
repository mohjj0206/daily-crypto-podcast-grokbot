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
