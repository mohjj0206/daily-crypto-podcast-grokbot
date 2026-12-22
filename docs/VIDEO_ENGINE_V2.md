# Video Engine v2 — 30fps VTuber & Borderless Motion Graphics Engine

Formalized, GitHub-Actions-ready 30fps video production engine for **幣圈報報｜以太喵 × 比特汪**.

## Key Upgrades over Legacy Slideshow Pipeline
1. **Natural, Slower Smoothed VTuber Lip-Sync (`video_engine_v2/lipsync.py`)**:
   - 5-frame (~167ms) Hanning-smoothed RMS envelope + hysteresis thresholds + **minimum 4–5 frame (~133–167ms) mouth-state hold** across 4 aligned mouth states (`m0..m3`) and natural staggered eye blinks (`open/blink`).
2. **Expressive Speaking Body Language & Active Two-Host Interaction (`video_engine_v2/scenes_v2.html`)**:
   - 6 speaking poses (`neutral`, `point_explain`, `excited_pump`, `shocked_lean`, `thinking_chin`, `smirk_roast`) with Live2D-style torso pivot sway, tilt, and pose-specific kinetic FX.
   - Active listener reactions: while one host talks, the other visibly leans in, nods to the speaker's energy, and pops comic badges (`💦`, `?`, `!`, `😏`, `🔥`, `❄️`).
3. **相聲雙人搭檔（逗哏 × 捧哏）Humor & Cold-Joke Engine (`video_engine_v2/crosstalk_jokes.py`)**:
   - Wired directly into `HOST_PERSONA_BIBLE.md`, `knowledge_base/host_catchphrases.json`, and `knowledge_base/crosstalk_jokes.json`.
   - Enforces topical relevance (`適時加入`) and anti-repeat tracking across regimes (`extreme_fear`, `short_squeeze`, `etf_divergence`, `regulation_bullish`, `rally`).
4. **Reusable Asset Library & Dual Mode (`assets/asset_manifest.json`)**:
   - **Zero-API Library Mode (default)**: Uses the 16 committed VTuber sprites (`assets/vtuber_v2/`) and 6 compact 1080p30 3D cinematic B-roll clips (`assets/broll_3d/`) at zero extra API cost.
   - **Optional Video-Gen API Hook**: Set `VIDEO_GEN_API_URL` and `VIDEO_GEN_API_KEY` in GitHub Secrets to generate custom B-roll on demand with automatic fallback to the reusable library.

## CLI Usage
```bash
python3 -m video_engine_v2.cli \
  --episode path/to/episode.json \
  --out output/episode_final.mp4 \
  --contact-sheet output/contact_sheet.jpg
```

## GitHub Actions Automation
Trigger **Daily Crypto Report v2 (30fps VTuber Engine)** (`.github/workflows/daily_report_v2.yml`) via `workflow_dispatch`:
- `privacy_status`: defaults to `unlisted` (`unlisted | private | public`).
- `upload_to_youtube`: set `true` to hand the rendered MP4 + thumbnail directly to the repo's existing YouTube OAuth uploader (`YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`).

## Scriptwriting & Storytelling Standard

- **Scriptwriting & Human-Resonant Storytelling Rules**: See [`docs/STORYTELLING_RESONANCE_RULES.md`](./STORYTELLING_RESONANCE_RULES.md) (10-rule Brain Bro–inspired multi-perspective storytelling standard & 6-point pre-script QA checklist).

## Self-Learning Craft Playbook & Evolution Archive

- **YouTube Craft Playbook (Cycles 1–6)**: See [`docs/YOUTUBE_CRAFT_PLAYBOOK.md`](./YOUTUBE_CRAFT_PLAYBOOK.md) — integrated 7 golden production rules, retired anti-patterns, per-cycle study notes (10 new videos per cycle), and the Brain Bro human-resonant storytelling rules.
- **Cycle 5 Learning Report (2026-12-21 noon)**: See [`docs/evolution/CYCLE5_20261221_REPORT.md`](./evolution/CYCLE5_20261221_REPORT.md) — studied videos, candidate `v2.5` upgrades, QA results (4.5/10, below the 7.0/10 baseline, so not merged into production) and defects carried to Cycle 6.
- **Studied-Video Dedup Ledger**: See [`docs/evolution/studied_videos_registry.json`](./evolution/studied_videos_registry.json) — 70 unique studied video IDs (Baseline Rounds 1–10 + Cycles 1–6) used to keep each cycle's research non-overlapping.
- **Cycle 5 Opt-in Visual Templates (`video_engine_v2/evolution_templates_v5.py`)**: `v2_psychology_gauge` and `v2_evidence_board` (HTML scenes in [`video_engine_v2/scenes_evolution_v5.html`](../video_engine_v2/scenes_evolution_v5.html), rendered by [`video_engine_v2/render_evolution_v5.mjs`](../video_engine_v2/render_evolution_v5.mjs) via `render_html_templates()`), plus `render_laomo_desk_v2()` (Laomo TV card inset ~4% inside the bezel, LIVE tag inside the TV header, native 30fps). Archived as a reusable library only; no production builder imports it, and the sparse `v2_dual_contradiction` split-screen variant is intentionally excluded. Smoke render: `python3 -m video_engine_v2.evolution_templates_v5 --out-dir /tmp/evo_v5_smoke`.
- **Cycle 6 Learning Report (2026-12-21 evening)**: See [`docs/evolution/CYCLE6_20261221_REPORT.md`](./evolution/CYCLE6_20261221_REPORT.md) — 10 studied videos, v2.6 upgrades (static-anchor VTuber stabilization, `v2_hidden_mechanism`, `v2_timeline_domino`, physical-bezel Laomo desk), 2 retired rules (`v2_dual_contradiction`, unstabilized raw VTuber clips), hardware QA and Pass 2 `videoReview` **7.0 / 10** (met the >= 7.0/10 merge bar).
- **Cycle 6 v2.6 Engine Modules (opt-in)**: [`video_engine_v2/vtuber_stabilizer.py`](../video_engine_v2/vtuber_stabilizer.py) locks static studio/mic/desk props to the temporal median while keeping moving faces and hands crisp (`python3 -m video_engine_v2.vtuber_stabilizer SRC DST`); [`video_engine_v2/evolution_templates_v6.py`](../video_engine_v2/evolution_templates_v6.py) exports `v2_hidden_mechanism`, `v2_timeline_domino`, `v2_psychology_gauge`, `v2_evidence_board` (HTML scenes in [`video_engine_v2/scenes_evolution_v6.html`](../video_engine_v2/scenes_evolution_v6.html), rendered by [`video_engine_v2/render_evolution_v6.mjs`](../video_engine_v2/render_evolution_v6.mjs) via `render_html_templates()`) and the physical-bezel + foreground hand-mask `render_laomo_desk_v2()`. No production builder imports these modules. Smoke render: `python3 -m video_engine_v2.evolution_templates_v6 --out-dir /tmp/evo_v6_smoke`.
- **Cycle 6 Archived Assets**: `assets/evolution_c6/` (2 new 3D visuals) and `assets/vtuber_speaker_bound_clips/stabilized/` (4 static-anchor stabilized 30fps VTuber clips), registered in `assets/ASSET_CATALOG.json` (480 files).
- **Cycle 7 Learning Report (2026-12-22 morning)**: See [`docs/evolution/CYCLE7_20261222_REPORT.md`](./evolution/CYCLE7_20261222_REPORT.md) — 10 studied videos, v2.7 upgrades (`v2_macro_contagion`, `v2_leverage_decay`, `v2_orderflow_ledger`, `drawCleanV7Header` single left-aligned headline + 6px chapter rail), 2 retired rules (`v2_flow_chain`, dual-kicker clutter), hardware QA and `videoReview` Pass 1 **6.8 / 10** -> Pass 2 **7.5 / 10** (above the Cycle 6 7.0/10 baseline).
- **Cycle 7 v2.7 Engine Modules (opt-in)**: [`video_engine_v2/evolution_templates_v7.py`](../video_engine_v2/evolution_templates_v7.py) exports `v2_macro_contagion`, `v2_leverage_decay`, `v2_orderflow_ledger` plus the carried v2.6 scenes (`v2_hidden_mechanism`, `v2_timeline_domino`, `v2_psychology_gauge`, `v2_evidence_board` with the Pass 2 KPI lock, `v2_kpi_slam`) and re-exports the physical-bezel `render_laomo_desk_v2()`. HTML scenes live in [`video_engine_v2/scenes_evolution_v7.html`](../video_engine_v2/scenes_evolution_v7.html) and are rendered by [`video_engine_v2/render_evolution_v7.mjs`](../video_engine_v2/render_evolution_v7.mjs) via `render_html_templates()`. No production builder imports these modules. Smoke render: `python3 -m video_engine_v2.evolution_templates_v7 --out-dir /tmp/evo_v7_smoke`.
- **Cycle 7 Archived Assets**: none new — all 9 external media assets were reused from the existing library and are already registered in `assets/ASSET_CATALOG.json` (493 files).
- **Cycle 8 Learning Report (2026-12-22 noon)**: See [`docs/evolution/CYCLE8_20261222_REPORT.md`](./evolution/CYCLE8_20261222_REPORT.md) — 10 studied videos, v2.8 upgrades (`v2_expectation_flip` 0.32s split-flap expectation flip, `v2_stablecoin_ebb_tide` continuous 30fps sub-segment dual-lane chart with final-value KPI fade-in, Laomo calm slow speech `rate -8%` + 0.18s sentence-final pause, Laomo TV KPI final-value lock), 2 retired rules (Laomo `rate +18%`, Laomo TV KPI roll-up from 0), hardware QA and `videoReview` Pass 1 **6.5 / 10** -> Pass 2 **7.6 / 10** (above the Cycle 7 7.5/10 baseline).
- **Cycle 8 v2.8 Engine Modules (opt-in)**: [`video_engine_v2/evolution_templates_v8.py`](../video_engine_v2/evolution_templates_v8.py) exports `v2_expectation_flip`, `v2_stablecoin_ebb_tide`, `LAOMO_VOICE_V8`, `render_laomo_desk_v8()` plus the carried v2.7/v2.6 scenes. HTML scenes live in [`video_engine_v2/scenes_evolution_v8.html`](../video_engine_v2/scenes_evolution_v8.html) and are rendered by [`video_engine_v2/render_evolution_v8.mjs`](../video_engine_v2/render_evolution_v8.mjs) via `render_html_templates()`. No production builder imports these modules. Smoke render: `python3 -m video_engine_v2.evolution_templates_v8 --out-dir /tmp/evo_v8_smoke`.
- **Cycle 8 Archived Assets**: none new — all 9 external media assets were reused from the existing library and are already registered in `assets/ASSET_CATALOG.json` (502 files).
