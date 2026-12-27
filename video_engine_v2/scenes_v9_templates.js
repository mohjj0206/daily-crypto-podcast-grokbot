
// ============================================================================
// 喵懂幣圈 EP05 Flagship Evolution v9 Scenes (Silky 30fps Continuous Motion)
// 1. v2_ep05_kpi_crash       : 88% Airdrop Crash KPI Slam + live waterfall candles
// 2. v2_ep05_sybil_stamp     : Real-time on-chain wallet scan + SYBIL stamp slam
// 3. v2_ep05_fanlu_flip      : 3D perspective split-flap flip (免費送錢 -> 反嚕)
// 4. v2_ep05_keyrock_zoomout : Cycle 9 Zoom-Out Reveal (12% green -> 62 airdrops 88% red)
// 5. v2_ep05_15day_cliff     : Continuous 30fps Day 1 -> Day 15 -> Day 90 cliff trajectory
// ============================================================================

function easeInOutQuart(x) {
  x = clamp(x, 0, 1);
  return x < 0.5 ? 8 * x * x * x * x : 1 - Math.pow(-2 * x + 2, 4) / 2;
}

function drawContinuousMotionBg(gt, accentHex, glowRgb) {
  drawCyberBg(gt, accentHex, 28, "rgba(6, 10, 22, 0.92)");
  // Subtle drifting radial spotlight for genuine continuous 30fps motion
  const sx = W * (0.5 + 0.14 * Math.sin(gt * 0.55));
  const sy = H * (0.45 + 0.10 * Math.cos(gt * 0.42));
  const rg = ctx.createRadialGradient(sx, sy, 40, sx, sy, 760);
  rg.addColorStop(0, "rgba(" + glowRgb + ", 0.16)");
  rg.addColorStop(0.55, "rgba(" + glowRgb + ", 0.05)");
  rg.addColorStop(1, "rgba(5, 8, 18, 0)");
  ctx.fillStyle = rg;
  ctx.fillRect(0, 0, W, H);
  drawParticles(gt, accentHex, 42);
}

// --- Scene 1: 88% Keyrock Crash KPI Slam + Live Animated Waterfall ---
function render_v2_ep05_kpi_crash(t, gt, params) {
  params = params || {};
  const D = Math.max(2.0, Number(params.shot_dur || 4.35));
  const p = clamp(t / D, 0, 1);
  drawContinuousMotionBg(gt, "#f43f5e", "244, 63, 94");
  drawCleanV7Header(
    params.headline || "Keyrock 實證：高達 88% 空投代幣開盤後跌破發行價",
    "#f43f5e",
    params.tag || "KEYROCK REPORT"
  );

  // Subtle camera drift
  ctx.save();
  const camZ = 1.0 + 0.025 * p;
  ctx.translate(W * 0.5, H * 0.52);
  ctx.scale(camZ, camZ);
  ctx.translate(-W * 0.5, -H * 0.52);

  // Left hero KPI card
  const lx = 92, ly = 195, lw = 760, lh = 640;
  const slam = easeOutBack(clamp(t / 0.55, 0, 1));
  ctx.save();
  ctx.translate(lx + lw * 0.5, ly + lh * 0.5);
  ctx.scale(0.86 + 0.14 * slam, 0.86 + 0.14 * slam);
  ctx.translate(-(lx + lw * 0.5), -(ly + lh * 0.5));

  ctx.beginPath();
  ctx.roundRect(lx, ly, lw, lh, 28);
  ctx.fillStyle = "rgba(15, 23, 42, 0.90)";
  ctx.fill();
  ctx.strokeStyle = "rgba(244, 63, 94, " + (0.45 + 0.25 * Math.sin(gt * 4.5)) + ")";
  ctx.lineWidth = 3;
  ctx.stroke();

  // Pulsing shockwave ring behind 88%
  const ringR = 120 + ((gt * 140) % 210);
  const ringA = Math.max(0, 0.35 * (1 - (ringR - 120) / 210));
  ctx.beginPath();
  ctx.arc(lx + lw * 0.5, ly + 290, ringR, 0, Math.PI * 2);
  ctx.strokeStyle = "rgba(244, 63, 94, " + ringA.toFixed(3) + ")";
  ctx.lineWidth = 4;
  ctx.stroke();

  // Animated KPI counter: rolls smoothly up to 88%
  const val = Math.round(88 * easeOutQuart(clamp(t / 0.95, 0, 1)));
  ctx.textAlign = "center";
  ctx.fillStyle = "#fda4af";
  ctx.font = "800 30px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText("62 個大型空投開盤後表現", lx + lw * 0.5, ly + 96);

  ctx.fillStyle = "#f43f5e";
  ctx.shadowColor = "rgba(244, 63, 94, 0.55)";
  ctx.shadowBlur = 32;
  ctx.font = "900 220px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText(val + "%", lx + lw * 0.5, ly + 355);
  ctx.shadowBlur = 0;

  ctx.fillStyle = "#f8fafc";
  ctx.font = "800 44px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText("幾個月內跌破發行價", lx + lw * 0.5, ly + 455);

  // Bottom stat pill
  ctx.beginPath();
  ctx.roundRect(lx + 70, ly + 510, lw - 140, 76, 16);
  ctx.fillStyle = "rgba(244, 63, 94, 0.16)";
  ctx.fill();
  ctx.strokeStyle = "rgba(244, 63, 94, 0.45)";
  ctx.lineWidth = 1.5;
  ctx.stroke();
  ctx.fillStyle = "#fecdd3";
  ctx.font = "700 28px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText("僅 12% 撐住發行價 ｜ 橫跨 6 條主流公鏈", lx + lw * 0.5, ly + 558);
  ctx.restore();

  // Right panel: continuous 30fps live waterfall candlestick crash
  const rx = 892, ry = 195, rw = 936, rh = 640;
  ctx.beginPath();
  ctx.roundRect(rx, ry, rw, rh, 28);
  ctx.fillStyle = "rgba(11, 18, 34, 0.90)";
  ctx.fill();
  ctx.strokeStyle = "rgba(148, 163, 184, 0.28)";
  ctx.lineWidth = 2;
  ctx.stroke();

  ctx.textAlign = "left";
  ctx.fillStyle = "#94a3b8";
  ctx.font = "700 26px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText("TGE 開盤後價格瀑布模擬（實證平均曲線）", rx + 42, ry + 56);

  // Grid lines
  const gx0 = rx + 48, gy0 = ry + 95, gw = rw - 96, gh = rh - 160;
  for (let i = 0; i <= 4; i++) {
    const yy = gy0 + (gh * i) / 4;
    ctx.strokeStyle = "rgba(148, 163, 184, 0.14)";
    ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(gx0, yy); ctx.lineTo(gx0 + gw, yy); ctx.stroke();
  }

  // 22 animated candlesticks dropping progressively over full shot duration
  const candles = [
    [0.92, 0.98], [0.98, 0.85], [0.85, 0.78], [0.78, 0.82], [0.82, 0.69],
    [0.69, 0.61], [0.61, 0.54], [0.54, 0.58], [0.58, 0.46], [0.46, 0.39],
    [0.39, 0.34], [0.34, 0.37], [0.37, 0.29], [0.29, 0.24], [0.24, 0.21],
    [0.21, 0.23], [0.23, 0.18], [0.18, 0.15], [0.15, 0.13], [0.13, 0.11],
    [0.11, 0.12], [0.12, 0.09]
  ];
  const visibleFloat = 2 + p * (candles.length - 1.5);
  const slot = gw / candles.length;
  for (let i = 0; i < candles.length; i++) {
    const prog = clamp(visibleFloat - i, 0, 1);
    if (prog <= 0) continue;
    const [op, cl] = candles[i];
    const curCl = op + (cl - op) * easeOutCubic(prog);
    const isDown = curCl < op;
    const col = isDown ? "#f43f5e" : "#10b981";
    const cx = gx0 + i * slot + slot * 0.5;
    const yOpen = gy0 + (1 - op) * gh;
    const yClose = gy0 + (1 - curCl) * gh;
    const topY = Math.min(yOpen, yClose);
    const bodyH = Math.max(6, Math.abs(yClose - yOpen));
    // Wick
    ctx.strokeStyle = col;
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(cx, topY - 14 * prog);
    ctx.lineTo(cx, topY + bodyH + 16 * prog);
    ctx.stroke();
    // Body
    ctx.fillStyle = col;
    ctx.beginPath();
    ctx.roundRect(cx - slot * 0.30, topY, slot * 0.60, bodyH, 4);
    ctx.fill();
  }

  // Moving glowing scanline cursor
  const scanX = gx0 + clamp((visibleFloat / candles.length), 0, 0.98) * gw;
  ctx.strokeStyle = "rgba(244, 63, 94, 0.65)";
  ctx.lineWidth = 2;
  ctx.setLineDash([8, 6]);
  ctx.beginPath(); ctx.moveTo(scanX, gy0); ctx.lineTo(scanX, gy0 + gh); ctx.stroke();
  ctx.setLineDash([]);

  ctx.restore();
  drawVignette();
  drawChapterRail(gt, params);
}

// --- Scene 2: Real-Time Sybil Address Matrix Scan + Crimson Stamp ---
function render_v2_ep05_sybil_stamp(t, gt, params) {
  params = params || {};
  const D = Math.max(2.0, Number(params.shot_dur || 3.4));
  const p = clamp(t / D, 0, 1);
  drawContinuousMotionBg(gt, "#f59e0b", "245, 158, 11");
  drawCleanV7Header(
    params.headline || "快照一開直接被貼上女巫標籤：刷了一整年一毛都領不到",
    "#f59e0b",
    params.tag || "SYBIL PURGE"
  );

  const bx = 110, by = 195, bw = 1700, bh = 640;
  ctx.beginPath();
  ctx.roundRect(bx, by, bw, bh, 26);
  ctx.fillStyle = "rgba(11, 18, 34, 0.92)";
  ctx.fill();
  ctx.strokeStyle = "rgba(245, 158, 11, 0.38)";
  ctx.lineWidth = 2;
  ctx.stroke();

  // Animated 6x4 grid of wallet address cards being scanned continuously
  const cols = 4, rows = 5;
  const cw = (bw - 120) / cols;
  const ch = (bh - 150) / rows;
  const scanRow = (t * 2.2) % (rows + 1);
  const stampT = clamp((t - 0.95) / 0.32, 0, 1);

  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const idx = r * cols + c;
      const x = bx + 60 + c * cw + 10;
      const y = by + 95 + r * ch + 8;
      const w = cw - 20;
      const h = ch - 16;
      const flagged = (idx % 3 !== 0) && (t > 0.35 + idx * 0.055);
      const scanning = Math.abs(r - scanRow) < 0.7;

      ctx.beginPath();
      ctx.roundRect(x, y, w, h, 12);
      ctx.fillStyle = flagged
        ? "rgba(244, 63, 94, 0.16)"
        : scanning
        ? "rgba(245, 158, 11, 0.18)"
        : "rgba(30, 41, 59, 0.75)";
      ctx.fill();
      ctx.strokeStyle = flagged
        ? "rgba(244, 63, 94, 0.65)"
        : scanning
        ? "rgba(245, 158, 11, 0.85)"
        : "rgba(100, 116, 139, 0.35)";
      ctx.lineWidth = flagged || scanning ? 2 : 1;
      ctx.stroke();

      const hex = "0x" + ((idx * 7919 + 4123) % 65535).toString(16).padStart(4, "0") + "..." + ((idx * 3571 + 911) % 65535).toString(16).padStart(4, "0");
      ctx.textAlign = "left";
      ctx.fillStyle = flagged ? "#fda4af" : "#cbd5e1";
      ctx.font = "700 22px monospace";
      ctx.fillText(hex, x + 18, y + h * 0.56);

      ctx.textAlign = "right";
      ctx.fillStyle = flagged ? "#f43f5e" : "#34d399";
      ctx.font = "800 22px 'Noto Sans CJK TC', sans-serif";
      ctx.fillText(flagged ? "SYBIL 歸零" : "待審核", x + w - 18, y + h * 0.56);
    }
  }

  // Sweeping laser scan bar
  const scanY = by + 95 + ((t * 240) % (bh - 140));
  const lg = ctx.createLinearGradient(bx, scanY - 24, bx, scanY + 24);
  lg.addColorStop(0, "rgba(245, 158, 11, 0)");
  lg.addColorStop(0.5, "rgba(245, 158, 11, 0.45)");
  lg.addColorStop(1, "rgba(245, 158, 11, 0)");
  ctx.fillStyle = lg;
  ctx.fillRect(bx + 20, scanY - 24, bw - 40, 48);

  // Top live counter bar
  const purged = Math.round(803093 * easeOutQuart(clamp(t / 1.5, 0, 1)));
  ctx.textAlign = "left";
  ctx.fillStyle = "#fde68a";
  ctx.font = "800 28px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText("ON-CHAIN SYBIL SCANNER ｜ 鏈上地址行為聚類審查中...", bx + 60, by + 58);
  ctx.textAlign = "right";
  ctx.fillStyle = "#f43f5e";
  ctx.font = "900 32px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText("標記女巫：" + purged.toLocaleString() + " 地址", bx + bw - 60, by + 58);

  // Dramatic SYBIL stamp slam at t=0.95s
  if (stampT > 0) {
    const sc = 1.9 - 0.9 * easeOutBack(stampT);
    ctx.save();
    ctx.translate(W * 0.5, H * 0.53);
    ctx.rotate(-0.11);
    ctx.scale(sc, sc);
    ctx.beginPath();
    ctx.roundRect(-360, -96, 720, 192, 22);
    ctx.fillStyle = "rgba(127, 29, 29, 0.92)";
    ctx.fill();
    ctx.strokeStyle = "#f43f5e";
    ctx.lineWidth = 8;
    ctx.stroke();
    ctx.textAlign = "center";
    ctx.fillStyle = "#ffffff";
    ctx.font = "900 76px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText("女巫審查：資格歸零", 0, 14);
    ctx.fillStyle = "#fecdd3";
    ctx.font = "700 28px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText("GAS FEE 燒光 × 獎勵 $0", 0, 66);
    ctx.restore();
  }

  drawVignette();
  drawChapterRail(gt, params);
}

// --- Scene 3: 3D Split-Flap Flip (免費送錢 -> 反嚕) ---
function render_v2_ep05_fanlu_flip(t, gt, params) {
  params = params || {};
  const D = Math.max(2.0, Number(params.shot_dur || 4.6));
  const flipStart = 1.35;
  const flipDur = 0.72;
  const flipRaw = clamp((t - flipStart) / flipDur, 0, 1);
  const flipP = easeInOutQuart(flipRaw);
  const isAfter = flipP >= 0.5;
  const scaleY = Math.max(0.04, Math.abs(Math.cos(flipP * Math.PI)));

  drawContinuousMotionBg(
    gt,
    isAfter ? "#f43f5e" : "#10b981",
    isAfter ? "244, 63, 94" : "16, 185, 129"
  );
  drawCleanV7Header(
    params.headline || "以前免費送錢的空投神話，為何現在十個有九個變「反嚕」？",
    isAfter ? "#f43f5e" : "#10b981",
    isAfter ? "REALITY CHECK" : "2020 GOLDEN ERA"
  );

  // Center 3D flipping hero card with subtle breathing float
  const floatY = Math.sin(gt * 2.6) * 8;
  const cx = W * 0.5, cy = H * 0.52 + floatY;
  const cw = 1320, ch = 500;

  ctx.save();
  ctx.translate(cx, cy);
  ctx.scale(1.0 + 0.02 * Math.sin(gt * 1.8), scaleY);

  ctx.beginPath();
  ctx.roundRect(-cw * 0.5, -ch * 0.5, cw, ch, 32);
  ctx.fillStyle = isAfter ? "rgba(35, 12, 24, 0.94)" : "rgba(10, 32, 28, 0.94)";
  ctx.fill();
  ctx.strokeStyle = isAfter ? "#f43f5e" : "#10b981";
  ctx.lineWidth = 4;
  ctx.stroke();

  // Animated top sheen sweep
  const sheenX = -cw * 0.5 + ((gt * 320) % (cw + 400)) - 200;
  const sg = ctx.createLinearGradient(sheenX, -ch * 0.5, sheenX + 180, ch * 0.5);
  sg.addColorStop(0, "rgba(255,255,255,0)");
  sg.addColorStop(0.5, "rgba(255,255,255,0.08)");
  sg.addColorStop(1, "rgba(255,255,255,0)");
  ctx.save();
  ctx.clip();
  ctx.fillStyle = sg;
  ctx.fillRect(-cw * 0.5, -ch * 0.5, cw, ch);
  ctx.restore();

  ctx.textAlign = "center";
  if (!isAfter) {
    ctx.fillStyle = "#6ee7b7";
    ctx.font = "800 34px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText("2020–2023 黃金年代想像", 0, -135);
    ctx.fillStyle = "#ffffff";
    ctx.font = "900 104px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText("隨手交互 ＝ 免費送錢", 0, 12);
    ctx.fillStyle = "#a7f3d0";
    ctx.font = "700 38px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText("Uniswap / Arbitrum 早期玩家輕鬆領數千美金", 0, 118);
  } else {
    ctx.fillStyle = "#fda4af";
    ctx.font = "800 34px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText("2024–2026 殘酷現實", 0, -135);
    ctx.fillStyle = "#f43f5e";
    ctx.font = "900 112px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText("十個九個變「反嚕」", 0, 16);
    ctx.fillStyle = "#fecdd3";
    ctx.font = "700 38px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText("女巫審查 × 積分通膨 × 高 FDV 開盤倒貨", 0, 122);
  }
  ctx.restore();

  drawVignette();
  drawChapterRail(gt, params);
}

// --- Scene 4: Cycle 9 Zoom-Out Reveal (12% Green Winners -> 62 Airdrops 88% Red Sea) ---
function render_v2_ep05_keyrock_zoomout(t, gt, params) {
  params = params || {};
  const D = Math.max(2.5, Number(params.shot_dur || 5.8));
  const zoomStart = 1.25;
  const zoomDur = 1.45;
  const zRaw = clamp((t - zoomStart) / zoomDur, 0, 1);
  const z = easeInOutQuart(zRaw);

  drawContinuousMotionBg(gt, z < 0.45 ? "#10b981" : "#f43f5e", z < 0.45 ? "16, 185, 129" : "244, 63, 94");
  drawCleanV7Header(
    params.headline || "Keyrock 深度報告：橫跨 6 條公鏈、62 個大型空投的殘酷真相",
    z < 0.45 ? "#34d399" : "#f43f5e",
    params.tag || "ZOOM-OUT REVEAL"
  );

  // Left chart viewport: 62 tiles (7 green winners = ~12%, 55 red losers = ~88%)
  const cx0 = 92, cy0 = 190, cw = 1230, ch = 645;
  ctx.save();
  ctx.beginPath();
  ctx.roundRect(cx0, cy0, cw, ch, 24);
  ctx.fillStyle = "rgba(11, 18, 34, 0.92)";
  ctx.fill();
  ctx.strokeStyle = z < 0.45 ? "rgba(52, 211, 153, 0.55)" : "rgba(244, 63, 94, 0.50)";
  ctx.lineWidth = 2.5;
  ctx.stroke();
  ctx.clip();

  // Camera starts zoomed 2.8x on top-left green cluster, then pulls out to 1.0x + gentle continuous drift
  const camScale = (2.85 + (1.0 - 2.85) * z) * (1.0 + 0.015 * Math.sin(gt * 0.9));
  const cols = 10, rows = 7;
  const padX = 44, padY = 48;
  const cellW = (cw - padX * 2) / cols;
  const cellH = (ch - padY * 2) / rows;
  const heroX = cx0 + padX + cellW * 2.2;
  const heroY = cy0 + padY + cellH * 0.8;
  const targetX = cx0 + cw * 0.5;
  const targetY = cy0 + ch * 0.5;
  const fx = heroX + (targetX - heroX) * z;
  const fy = heroY + (targetY - heroY) * z;

  ctx.save();
  ctx.translate(cx0 + cw * 0.5, cy0 + ch * 0.5);
  ctx.scale(camScale, camScale);
  ctx.translate(-fx, -fy);

  for (let i = 0; i < 62; i++) {
    const r = Math.floor(i / cols);
    const c = i % cols;
    const x = cx0 + padX + c * cellW + 7;
    const y = cy0 + padY + r * cellH + 7;
    const w = cellW - 14;
    const h = cellH - 14;
    const isWin = i < 7; // 7/62 = 11.3% (~12% green), 55/62 = 88.7% (~88% red)
    const pulse = 0.82 + 0.18 * Math.sin(gt * 3.5 + i * 0.45);
    const appear = isWin ? 1.0 : easeOutCubic(clamp((z - 0.05) * 1.45, 0, 1));
    ctx.globalAlpha = Math.max(0.08, appear);
    ctx.beginPath();
    ctx.roundRect(x, y, w, h, 10);
    ctx.fillStyle = isWin
      ? "rgba(16, 185, 129, " + (0.78 * pulse).toFixed(2) + ")"
      : "rgba(244, 63, 94, " + (0.72 * pulse).toFixed(2) + ")";
    ctx.fill();
    ctx.strokeStyle = isWin ? "#6ee7b7" : "#fda4af";
    ctx.lineWidth = 1.5 / camScale;
    ctx.stroke();

    ctx.textAlign = "center";
    ctx.fillStyle = "#ffffff";
    ctx.font = "800 18px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(isWin ? "存活" : "破發", x + w * 0.5, y + h * 0.58);
  }
  ctx.globalAlpha = 1.0;
  ctx.restore();
  ctx.restore();

  // Right KPI sidebar
  const sx = 1356, sy = 190, sw = 472, sh = 645;
  ctx.beginPath();
  ctx.roundRect(sx, sy, sw, sh, 24);
  ctx.fillStyle = "rgba(15, 23, 42, 0.92)";
  ctx.fill();
  ctx.strokeStyle = "rgba(148, 163, 184, 0.30)";
  ctx.lineWidth = 2;
  ctx.stroke();

  ctx.textAlign = "left";
  ctx.fillStyle = "#94a3b8";
  ctx.font = "700 24px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText("KEYROCK 2024 深度實證", sx + 34, sy + 58);

  const stats = [
    { label: "研究樣本規模", val: "62 個空投", col: "#38bdf8", sub: "橫跨 6 條主流公鏈" },
    { label: "幾個月內下跌", val: "88%", col: "#f43f5e", sub: "55 個代幣跌破發行價" },
    { label: "僅存抗跌項目", val: "12%", col: "#34d399", sub: "多數社區分配 > 10%" },
  ];
  for (let i = 0; i < stats.length; i++) {
    const st = stats[i];
    const yy = sy + 102 + i * 176;
    const rev = easeOutCubic(clamp((t - 0.35 - i * 0.45) / 0.55, 0, 1));
    ctx.save();
    ctx.globalAlpha = rev;
    ctx.beginPath();
    ctx.roundRect(sx + 28, yy, sw - 56, 152, 18);
    ctx.fillStyle = "rgba(30, 41, 59, 0.72)";
    ctx.fill();
    ctx.fillStyle = st.col;
    ctx.fillRect(sx + 28, yy + 22, 6, 108);
    ctx.fillStyle = "#cbd5e1";
    ctx.font = "700 24px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(st.label, sx + 54, yy + 44);
    ctx.fillStyle = st.col;
    ctx.font = "900 54px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(st.val, sx + 54, yy + 104);
    ctx.fillStyle = "#94a3b8";
    ctx.font = "600 21px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(st.sub, sx + 54, yy + 136);
    ctx.restore();
  }

  drawVignette();
  drawChapterRail(gt, params);
}

// --- Scene 5: Continuous 30fps 15-Day Cliff Trajectory Curve ---
function render_v2_ep05_15day_cliff(t, gt, params) {
  params = params || {};
  const D = Math.max(2.5, Number(params.shot_dur || 5.8));
  const p = clamp(t / (D * 0.88), 0, 1);

  drawContinuousMotionBg(gt, "#f43f5e", "244, 63, 94");
  drawCleanV7Header(
    params.headline || "殘酷黃金 15 天：大部分空投代幣開盤兩週內一路崩盤",
    "#f43f5e",
    params.tag || "15-DAY CLIFF"
  );

  const cx0 = 104, cy0 = 195, cw = 1712, ch = 640;
  ctx.beginPath();
  ctx.roundRect(cx0, cy0, cw, ch, 26);
  ctx.fillStyle = "rgba(11, 18, 34, 0.92)";
  ctx.fill();
  ctx.strokeStyle = "rgba(244, 63, 94, 0.42)";
  ctx.lineWidth = 2;
  ctx.stroke();

  const gx0 = cx0 + 110, gy0 = cy0 + 95, gw = cw - 170, gh = ch - 185;

  // Shaded Day 1 - Day 15 danger cliff zone
  const cliffX = gx0 + gw * 0.24;
  ctx.fillStyle = "rgba(244, 63, 94, " + (0.11 + 0.04 * Math.sin(gt * 4.0)) + ")";
  ctx.fillRect(gx0, gy0, cliffX - gx0, gh);
  ctx.strokeStyle = "rgba(244, 63, 94, 0.65)";
  ctx.lineWidth = 2;
  ctx.setLineDash([8, 6]);
  ctx.beginPath(); ctx.moveTo(cliffX, gy0); ctx.lineTo(cliffX, gy0 + gh); ctx.stroke();
  ctx.setLineDash([]);

  // Y-axis grid
  const yLabels = ["100% 開盤價", "75%", "50%", "25%", "0%"];
  for (let i = 0; i <= 4; i++) {
    const yy = gy0 + (gh * i) / 4;
    ctx.strokeStyle = "rgba(148, 163, 184, 0.16)";
    ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(gx0, yy); ctx.lineTo(gx0 + gw, yy); ctx.stroke();
    ctx.textAlign = "right";
    ctx.fillStyle = "#94a3b8";
    ctx.font = "700 22px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(yLabels[i], gx0 - 16, yy + 7);
  }

  // Curve function: sharp cliff within first 15 days (u=0..0.24), then slow bleed to Day 90
  function curveVal(u) {
    if (u < 0.06) return 1.0 + 0.08 * Math.sin((u / 0.06) * Math.PI);
    if (u < 0.24) {
      const k = (u - 0.06) / 0.18;
      return 1.0 - 0.56 * easeInOutQuart(k);
    }
    const k2 = (u - 0.24) / 0.76;
    return 0.44 - 0.28 * Math.pow(k2, 0.85) + 0.025 * Math.sin(u * 26);
  }

  // Draw progressive area fill & glowing stroke up to playhead p
  const steps = 120;
  const maxStep = Math.max(2, Math.floor(p * steps));
  ctx.beginPath();
  for (let i = 0; i <= maxStep; i++) {
    const u = i / steps;
    const x = gx0 + u * gw;
    const y = gy0 + (1 - clamp(curveVal(u), 0.05, 1.08)) * gh;
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  }
  ctx.strokeStyle = "#f43f5e";
  ctx.lineWidth = 6;
  ctx.shadowColor = "rgba(244, 63, 94, 0.65)";
  ctx.shadowBlur = 18;
  ctx.stroke();
  ctx.shadowBlur = 0;

  // Area under curve
  const endU = maxStep / steps;
  const endX = gx0 + endU * gw;
  const endY = gy0 + (1 - clamp(curveVal(endU), 0.05, 1.08)) * gh;
  ctx.lineTo(endX, gy0 + gh);
  ctx.lineTo(gx0, gy0 + gh);
  ctx.closePath();
  const ag = ctx.createLinearGradient(0, gy0, 0, gy0 + gh);
  ag.addColorStop(0, "rgba(244, 63, 94, 0.34)");
  ag.addColorStop(1, "rgba(244, 63, 94, 0.02)");
  ctx.fillStyle = ag;
  ctx.fill();

  // Glowing playhead dot + live Day readout
  const dayNum = Math.max(1, Math.round(1 + endU * 89));
  const pctDrop = Math.round((curveVal(endU) - 1.0) * 100);
  ctx.beginPath();
  ctx.arc(endX, endY, 12 + 3 * Math.sin(gt * 8), 0, Math.PI * 2);
  ctx.fillStyle = "#ffffff";
  ctx.fill();
  ctx.strokeStyle = "#f43f5e";
  ctx.lineWidth = 5;
  ctx.stroke();

  // Callout pill above cliff
  ctx.beginPath();
  ctx.roundRect(cliffX + 18, gy0 + 18, 430, 88, 16);
  ctx.fillStyle = "rgba(127, 29, 29, 0.88)";
  ctx.fill();
  ctx.strokeStyle = "#f43f5e";
  ctx.lineWidth = 2;
  ctx.stroke();
  ctx.textAlign = "left";
  ctx.fillStyle = "#fecdd3";
  ctx.font = "800 26px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText("⚠ 開盤後 15 天內集中砸盤", cliffX + 38, gy0 + 54);
  ctx.fillStyle = "#ffffff";
  ctx.font = "700 22px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText("目前進度：Day " + dayNum + " ｜ 相對開盤 " + (pctDrop >= 0 ? "+" : "") + pctDrop + "%", cliffX + 38, gy0 + 88);

  // X-axis labels
  const xMarks = [[0, "Day 1 (TGE)"], [0.24, "Day 15 崩跌點"], [0.55, "Day 45"], [1.0, "Day 90"]];
  for (const [u, lbl] of xMarks) {
    ctx.textAlign = "center";
    ctx.fillStyle = u === 0.24 ? "#fda4af" : "#94a3b8";
    ctx.font = (u === 0.24 ? "800 24px" : "700 22px") + " 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(lbl, gx0 + u * gw, gy0 + gh + 42);
  }

  drawVignette();
  drawChapterRail(gt, params);
}


// ============================================================================
// Generalized Flagship Evolution v9 HTML5 Canvas 30fps Templates
// Reusable across all 喵懂幣圈 & 幣圈報報 long-form (16:9) & Shorts (9:16)
// ============================================================================

function hexToRgbStr(hex) {
  const h = (hex || "#38bdf8").replace("#", "");
  if (h.length !== 6) return "56, 189, 248";
  const r = parseInt(h.slice(0, 2), 16) || 56;
  const g = parseInt(h.slice(2, 4), 16) || 189;
  const b = parseInt(h.slice(4, 6), 16) || 248;
  return r + ", " + g + ", " + b;
}

function drawWrappedText(text, x, y, maxW, lineH, maxLines) {
  const chars = Array.from(String(text || ""));
  const lines = [];
  let cur = "";
  for (const ch of chars) {
    if (ch === "\n") {
      lines.push(cur);
      cur = "";
      continue;
    }
    const test = cur + ch;
    if (ctx.measureText(test).width > maxW && cur.length > 0) {
      lines.push(cur);
      cur = ch;
    } else {
      cur = test;
    }
  }
  if (cur) lines.push(cur);
  const shown = lines.slice(0, maxLines || 4);
  for (let i = 0; i < shown.length; i++) {
    ctx.fillText(shown[i], x, y + i * lineH);
  }
  return shown.length;
}

// --- Template 1: v9_kpi_slam (Hero KPI Counter + Live Animated Bars + Badges) ---
function render_v9_kpi_slam(t, gt, params) {
  params = params || {};
  const D = Math.max(2.0, Number(params.shot_dur || 4.5));
  const p = clamp(t / D, 0, 1);
  const accent = params.accent || "#f43f5e";
  const rgb = hexToRgbStr(accent);
  drawContinuousMotionBg(gt, accent, rgb);
  drawCleanV7Header(params.headline || "關鍵鏈上實證數據", accent, params.tag || "ON-CHAIN DATA");

  ctx.save();
  const camZ = 1.0 + 0.025 * p;
  ctx.translate(W * 0.5, H * 0.52);
  ctx.scale(camZ, camZ);
  ctx.translate(-W * 0.5, -H * 0.52);

  // Left hero KPI card
  const lx = 88, ly = 190, lw = 820, lh = 640;
  const slam = easeOutBack(clamp(t / 0.52, 0, 1));
  ctx.save();
  ctx.translate(lx + lw * 0.5, ly + lh * 0.5);
  ctx.scale(0.88 + 0.12 * slam, 0.88 + 0.12 * slam);
  ctx.translate(-(lx + lw * 0.5), -(ly + lh * 0.5));

  ctx.beginPath();
  ctx.roundRect(lx, ly, lw, lh, 28);
  ctx.fillStyle = "rgba(15, 23, 42, 0.90)";
  ctx.fill();
  ctx.strokeStyle = "rgba(" + rgb + ", " + (0.45 + 0.25 * Math.sin(gt * 4.2)) + ")";
  ctx.lineWidth = 3;
  ctx.stroke();

  // Pulsing shockwave ring
  const ringR = 110 + ((gt * 135) % 210);
  const ringA = Math.max(0, 0.34 * (1 - (ringR - 110) / 210));
  ctx.beginPath();
  ctx.arc(lx + lw * 0.5, ly + 295, ringR, 0, Math.PI * 2);
  ctx.strokeStyle = "rgba(" + rgb + ", " + ringA.toFixed(3) + ")";
  ctx.lineWidth = 4;
  ctx.stroke();

  ctx.textAlign = "center";
  ctx.fillStyle = "#cbd5e1";
  ctx.font = "800 30px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText(params.kpi_top || "關鍵指標", lx + lw * 0.5, ly + 92);

  // Animated numeric interpolation or text slam
  let kpiDisplay = String(params.kpi_value || "88%");
  if (typeof params.kpi_num === "number") {
    const v = params.kpi_num * easeOutQuart(clamp(t / 0.95, 0, 1));
    const dec = Number(params.kpi_decimals || 0);
    const fmt = dec > 0 ? v.toFixed(dec) : Math.round(v).toLocaleString("en-US");
    kpiDisplay = (params.kpi_prefix || "") + fmt + (params.kpi_suffix || "");
  }
  const fontSize = kpiDisplay.length > 7 ? 118 : kpiDisplay.length > 5 ? 148 : 196;
  ctx.fillStyle = accent;
  ctx.shadowColor = "rgba(" + rgb + ", 0.55)";
  ctx.shadowBlur = 32;
  ctx.font = "900 " + fontSize + "px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText(kpiDisplay, lx + lw * 0.5, ly + 350);
  ctx.shadowBlur = 0;

  ctx.fillStyle = "#f8fafc";
  ctx.font = "800 40px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText(params.kpi_sub || "", lx + lw * 0.5, ly + 455);

  ctx.fillStyle = "#94a3b8";
  ctx.font = "600 26px 'Noto Sans CJK TC', sans-serif";
  drawWrappedText(params.kpi_note || "", lx + lw * 0.5, ly + 522, lw - 80, 38, 2);
  ctx.restore();

  // Right animated telemetry panel: 3 stacked live cards + animated bar pulse
  const rx = 955, ry = 190, rw = 875, rh = 640;
  ctx.beginPath();
  ctx.roundRect(rx, ry, rw, rh, 28);
  ctx.fillStyle = "rgba(15, 23, 42, 0.86)";
  ctx.fill();
  ctx.strokeStyle = "rgba(148, 163, 184, 0.25)";
  ctx.lineWidth = 2;
  ctx.stroke();

  const items = params.points || [
    { label: "核心影響", value: "高風險", desc: "數據實證一目了然" },
  ];
  items.slice(0, 3).forEach((it, idx) => {
    const prog = easeOutCubic(clamp((t - 0.18 - idx * 0.22) / 0.5, 0, 1));
    const cy = ry + 48 + idx * 185;
    ctx.save();
    ctx.globalAlpha = prog;
    ctx.translate((1 - prog) * 45, 0);
    ctx.beginPath();
    ctx.roundRect(rx + 36, cy, rw - 72, 152, 18);
    ctx.fillStyle = "rgba(30, 41, 59, 0.78)";
    ctx.fill();
    ctx.strokeStyle = idx === 0 ? "rgba(" + rgb + ", 0.65)" : "rgba(148, 163, 184, 0.22)";
    ctx.lineWidth = 2;
    ctx.stroke();

    // Accent pill bar on left
    ctx.fillStyle = it.color || accent;
    ctx.fillRect(rx + 36, cy + 20, 8, 112);

    ctx.textAlign = "left";
    ctx.fillStyle = "#94a3b8";
    ctx.font = "700 24px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(it.label || "", rx + 68, cy + 48);

    ctx.fillStyle = "#f8fafc";
    ctx.font = "800 36px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(it.value || "", rx + 68, cy + 98);

    ctx.fillStyle = "#cbd5e1";
    ctx.font = "600 23px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(it.desc || "", rx + 68, cy + 134);

    // Animated pulse bar at bottom right
    const bw = (rw - 160) * (0.25 + 0.65 * clamp(Number(it.bar || (0.85 - idx * 0.2)), 0.1, 1.0)) * prog;
    const pulse = 0.7 + 0.3 * Math.sin(gt * 3.5 + idx);
    ctx.fillStyle = "rgba(" + hexToRgbStr(it.color || accent) + ", " + (0.25 * pulse).toFixed(3) + ")";
    ctx.fillRect(rx + rw - 110, cy + 26, 48, 100);
    ctx.fillStyle = it.color || accent;
    const bh = 90 * clamp(Number(it.bar || (0.85 - idx * 0.2)), 0.15, 1.0) * prog;
    ctx.fillRect(rx + rw - 104, cy + 122 - bh, 36, bh);
    ctx.restore();
  });

  ctx.restore();
  ctx.textAlign = "left";
}

// --- Template 2: v9_versus_bars (Animated Horizontal Bar Race + Ratio Badge) ---
function render_v9_versus_bars(t, gt, params) {
  params = params || {};
  const D = Math.max(2.0, Number(params.shot_dur || 4.6));
  const p = clamp(t / D, 0, 1);
  const accent = params.accent || "#38bdf8";
  const rgb = hexToRgbStr(accent);
  drawContinuousMotionBg(gt, accent, rgb);
  drawCleanV7Header(params.headline || "數據比例對決", accent, params.tag || "DATA COMPARISON");

  const bars = params.bars || [
    { label: "項目 A", value: 70, display: "70%", color: "#10b981", note: "說明 A" },
    { label: "項目 B", value: 30, display: "30%", color: "#f43f5e", note: "說明 B" },
  ];
  const maxVal = Math.max(1, ...bars.map(b => Number(b.value || 1)));

  const bx = 110, by = 200, bw = 1700, bh = 620;
  ctx.beginPath();
  ctx.roundRect(bx, by, bw, bh, 28);
  ctx.fillStyle = "rgba(15, 23, 42, 0.88)";
  ctx.fill();
  ctx.strokeStyle = "rgba(" + rgb + ", 0.35)";
  ctx.lineWidth = 2.5;
  ctx.stroke();

  const rowH = Math.min(148, (bh - 110) / Math.max(1, bars.length));
  bars.forEach((b, idx) => {
    const prog = easeOutQuart(clamp((t - 0.15 - idx * 0.22) / 0.85, 0, 1));
    const y0 = by + 56 + idx * rowH;
    const col = b.color || accent;
    const crgb = hexToRgbStr(col);

    ctx.textAlign = "left";
    ctx.fillStyle = "#f8fafc";
    ctx.font = "800 32px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(b.label || "", bx + 48, y0 + 36);

    if (b.note) {
      ctx.fillStyle = "#94a3b8";
      ctx.font = "600 24px 'Noto Sans CJK TC', sans-serif";
      ctx.fillText(b.note, bx + 48, y0 + 70);
    }

    // Track
    const tx = bx + 460, tw = bw - 680, th = 54, ty = y0 + 18;
    ctx.beginPath();
    ctx.roundRect(tx, ty, tw, th, 14);
    ctx.fillStyle = "rgba(30, 41, 59, 0.9)";
    ctx.fill();

    // Animated fill + live shimmer
    const fw = Math.max(18, tw * (Number(b.value || 0) / maxVal) * prog);
    const grad = ctx.createLinearGradient(tx, ty, tx + fw, ty);
    grad.addColorStop(0, "rgba(" + crgb + ", 0.72)");
    grad.addColorStop(1, col);
    ctx.beginPath();
    ctx.roundRect(tx, ty, fw, th, 14);
    ctx.fillStyle = grad;
    ctx.fill();

    // Moving gleam along bar
    const gx = tx + ((gt * 280 + idx * 140) % Math.max(60, fw));
    ctx.fillStyle = "rgba(255,255,255,0.22)";
    ctx.fillRect(Math.min(tx + fw - 12, gx), ty + 4, 16, th - 8);

    // Value label
    ctx.textAlign = "left";
    ctx.fillStyle = col;
    ctx.font = "900 40px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(b.display || (b.value + "%"), tx + tw + 26, ty + 42);
  });

  // Bottom insight callout pill
  if (params.verdict) {
    const vp = easeOutCubic(clamp((t - 0.85) / 0.5, 0, 1));
    ctx.save();
    ctx.globalAlpha = vp;
    ctx.beginPath();
    ctx.roundRect(bx + 48, by + bh - 82, bw - 96, 56, 14);
    ctx.fillStyle = "rgba(" + rgb + ", 0.16)";
    ctx.fill();
    ctx.strokeStyle = "rgba(" + rgb + ", 0.55)";
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.textAlign = "center";
    ctx.fillStyle = "#f8fafc";
    ctx.font = "800 28px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(params.verdict, W * 0.5, by + bh - 44);
    ctx.restore();
  }
  ctx.textAlign = "left";
}

// --- Template 3: v9_funnel_cascade (Animated Narrowing Funnel + Particle Stream) ---
function render_v9_funnel_cascade(t, gt, params) {
  params = params || {};
  const accent = params.accent || "#f59e0b";
  const rgb = hexToRgbStr(accent);
  drawContinuousMotionBg(gt, accent, rgb);
  drawCleanV7Header(params.headline || "層層篩選與稀釋漏斗", accent, params.tag || "FUNNEL ANALYSIS");

  const stages = params.stages || [
    { title: "階段 1", value: "200 萬", sub: "初始規模", color: "#38bdf8", width_pct: 0.92 },
    { title: "階段 2", value: "80.3 萬", sub: "精篩鎖定", color: "#f59e0b", width_pct: 0.64 },
    { title: "階段 3", value: "0%", sub: "直接歸零", color: "#f43f5e", width_pct: 0.38 },
  ];

  // Flowing downward particles in center
  for (let i = 0; i < 28; i++) {
    const py = 200 + ((gt * 170 + i * 33) % 620);
    const spread = 240 * (1 - (py - 200) / 760);
    const px = W * 0.5 + Math.sin(i * 2.1 + gt * 2.4) * spread;
    ctx.beginPath();
    ctx.arc(px, py, 3.5, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(" + rgb + ", 0.45)";
    ctx.fill();
  }

  const maxW = 1480;
  const topY = 205;
  const stepH = Math.min(170, 580 / Math.max(1, stages.length));

  stages.forEach((st, idx) => {
    const prog = easeOutBack(clamp((t - idx * 0.35) / 0.55, 0, 1));
    const w = maxW * clamp(Number(st.width_pct || (0.9 - idx * 0.22)), 0.3, 0.95) * prog;
    const x = (W - w) * 0.5;
    const y = topY + idx * stepH;
    const h = stepH - 26;
    const col = st.color || accent;
    const crgb = hexToRgbStr(col);

    ctx.save();
    ctx.globalAlpha = clamp(prog, 0, 1);
    ctx.beginPath();
    ctx.roundRect(x, y, Math.max(60, w), h, 22);
    ctx.fillStyle = "rgba(15, 23, 42, 0.92)";
    ctx.fill();
    ctx.strokeStyle = "rgba(" + crgb + ", " + (0.65 + 0.25 * Math.sin(gt * 4 + idx)) + ")";
    ctx.lineWidth = 3;
    ctx.stroke();

    // Left badge
    ctx.fillStyle = col;
    ctx.fillRect(x + 24, y + 22, 10, h - 44);

    ctx.textAlign = "left";
    ctx.fillStyle = "#f8fafc";
    ctx.font = "800 34px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(st.title || "", x + 54, y + h * 0.45);
    ctx.fillStyle = "#94a3b8";
    ctx.font = "600 24px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(st.sub || "", x + 54, y + h * 0.78);

    ctx.textAlign = "right";
    ctx.fillStyle = col;
    ctx.font = "900 54px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(st.value || "", x + w - 40, y + h * 0.65);
    ctx.restore();
  });

  if (params.verdict) {
    ctx.textAlign = "center";
    ctx.fillStyle = "#fde68a";
    ctx.font = "800 30px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(params.verdict, W * 0.5, 845);
  }
  ctx.textAlign = "left";
}

// --- Template 4: v9_split_compare (Left vs Right Contrast Board + Laser Divider) ---
function render_v9_split_compare(t, gt, params) {
  params = params || {};
  const leftCol = params.left_color || "#f43f5e";
  const rightCol = params.right_color || "#10b981";
  drawContinuousMotionBg(gt, params.accent || "#38bdf8", hexToRgbStr(params.accent || "#38bdf8"));
  drawCleanV7Header(params.headline || "雙面殘酷對照", params.accent || "#38bdf8", params.tag || "CONTRAST");

  const panels = [
    { x: 90, col: leftCol, title: params.left_title || "左方", kpi: params.left_kpi || "", items: params.left_items || [], icon: params.left_icon || "✕" },
    { x: 1000, col: rightCol, title: params.right_title || "右方", kpi: params.right_kpi || "", items: params.right_items || [], icon: params.right_icon || "✓" },
  ];

  // Center pulsing VS laser
  const ly1 = 210, ly2 = 820;
  ctx.strokeStyle = "rgba(255,255,255," + (0.22 + 0.18 * Math.sin(gt * 5)) + ")";
  ctx.lineWidth = 3;
  ctx.beginPath(); ctx.moveTo(W * 0.5, ly1); ctx.lineTo(W * 0.5, ly2); ctx.stroke();

  ctx.beginPath();
  ctx.arc(W * 0.5, 515, 38 + 3 * Math.sin(gt * 6), 0, Math.PI * 2);
  ctx.fillStyle = "#0f172a";
  ctx.fill();
  ctx.strokeStyle = "#facc15";
  ctx.lineWidth = 3;
  ctx.stroke();
  ctx.textAlign = "center";
  ctx.fillStyle = "#facc15";
  ctx.font = "900 28px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText("VS", W * 0.5, 525);

  panels.forEach((pn, pi) => {
    const prog = easeOutCubic(clamp((t - pi * 0.25) / 0.55, 0, 1));
    const pw = 830, ph = 620, py = 200;
    const rgb = hexToRgbStr(pn.col);

    ctx.save();
    ctx.globalAlpha = prog;
    ctx.translate(pi === 0 ? -(1 - prog) * 50 : (1 - prog) * 50, 0);

    ctx.beginPath();
    ctx.roundRect(pn.x, py, pw, ph, 26);
    ctx.fillStyle = "rgba(15, 23, 42, 0.90)";
    ctx.fill();
    ctx.strokeStyle = "rgba(" + rgb + ", 0.55)";
    ctx.lineWidth = 3;
    ctx.stroke();

    // Top colored strip
    ctx.beginPath();
    ctx.roundRect(pn.x, py, pw, 92, [26, 26, 0, 0]);
    ctx.fillStyle = "rgba(" + rgb + ", 0.18)";
    ctx.fill();

    ctx.textAlign = "left";
    ctx.fillStyle = pn.col;
    ctx.font = "900 36px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(pn.title, pn.x + 38, py + 60);

    if (pn.kpi) {
      ctx.textAlign = "right";
      ctx.fillStyle = "#f8fafc";
      ctx.font = "900 44px 'Noto Sans CJK TC', sans-serif";
      ctx.fillText(pn.kpi, pn.x + pw - 38, py + 62);
    }

    ctx.textAlign = "left";
    pn.items.slice(0, 4).forEach((txt, idx) => {
      const ip = easeOutCubic(clamp((t - 0.35 - pi * 0.2 - idx * 0.18) / 0.45, 0, 1));
      const iy = py + 150 + idx * 110;
      ctx.save();
      ctx.globalAlpha = ip;
      ctx.beginPath();
      ctx.roundRect(pn.x + 34, iy, pw - 68, 86, 16);
      ctx.fillStyle = "rgba(30, 41, 59, 0.72)";
      ctx.fill();
      ctx.fillStyle = pn.col;
      ctx.font = "900 32px 'Noto Sans CJK TC', sans-serif";
      ctx.fillText(pn.icon, pn.x + 56, iy + 54);
      ctx.fillStyle = "#f1f5f9";
      ctx.font = "700 28px 'Noto Sans CJK TC', sans-serif";
      drawWrappedText(txt, pn.x + 106, iy + 53, pw - 160, 34, 2);
      ctx.restore();
    });

    ctx.restore();
  });
  ctx.textAlign = "left";
}

// --- Template 5: v9_curve_trajectory (30fps Animated Curve + Glowing Playhead) ---
function render_v9_curve_trajectory(t, gt, params) {
  params = params || {};
  const D = Math.max(2.0, Number(params.shot_dur || 4.8));
  const p = clamp(t / (D * 0.82), 0, 1);
  const accent = params.accent || "#f43f5e";
  const rgb = hexToRgbStr(accent);
  drawContinuousMotionBg(gt, accent, rgb);
  drawCleanV7Header(params.headline || "價格與籌碼走勢軌跡", accent, params.tag || "TRAJECTORY");

  const gx = 140, gy = 215, gw = 1640, gh = 560;
  ctx.beginPath();
  ctx.roundRect(gx - 30, gy - 25, gw + 60, gh + 85, 26);
  ctx.fillStyle = "rgba(15, 23, 42, 0.88)";
  ctx.fill();
  ctx.strokeStyle = "rgba(148, 163, 184, 0.24)";
  ctx.lineWidth = 2;
  ctx.stroke();

  // Horizontal grid lines
  for (let i = 0; i <= 4; i++) {
    const yy = gy + (gh * i) / 4;
    ctx.strokeStyle = "rgba(148, 163, 184, 0.14)";
    ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(gx, yy); ctx.lineTo(gx + gw, yy); ctx.stroke();
  }

  const pts = params.points || [
    { x: 0.0, y: 0.85, label: "開盤 TGE" },
    { x: 0.25, y: 0.62, label: "第 7 天" },
    { x: 0.55, y: 0.34, label: "第 30 天" },
    { x: 1.0, y: 0.14, label: "第 90 天" },
  ];

  // Sample dense interpolated points up to current progress p
  const steps = 120;
  const maxStep = Math.max(2, Math.floor(steps * easeOutCubic(p)));
  function sampleY(u) {
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i], b = pts[i + 1];
      if (u >= a.x && u <= b.x) {
        const local = (u - a.x) / Math.max(0.0001, b.x - a.x);
        const s = local * local * (3 - 2 * local);
        const jitter = Math.sin(u * 38 + gt * 1.6) * 0.012;
        return clamp(a.y + (b.y - a.y) * s + jitter, 0.04, 0.96);
      }
    }
    return pts[pts.length - 1].y;
  }

  // Area fill
  ctx.beginPath();
  for (let i = 0; i <= maxStep; i++) {
    const u = i / steps;
    const px = gx + u * gw;
    const py = gy + (1 - sampleY(u)) * gh;
    if (i === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px, py);
  }
  const headU = maxStep / steps;
  const headX = gx + headU * gw;
  const headY = gy + (1 - sampleY(headU)) * gh;
  ctx.lineTo(headX, gy + gh);
  ctx.lineTo(gx, gy + gh);
  ctx.closePath();
  const ag = ctx.createLinearGradient(0, gy, 0, gy + gh);
  ag.addColorStop(0, "rgba(" + rgb + ", 0.38)");
  ag.addColorStop(1, "rgba(" + rgb + ", 0.02)");
  ctx.fillStyle = ag;
  ctx.fill();

  // Curve stroke
  ctx.beginPath();
  for (let i = 0; i <= maxStep; i++) {
    const u = i / steps;
    const px = gx + u * gw;
    const py = gy + (1 - sampleY(u)) * gh;
    if (i === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px, py);
  }
  ctx.strokeStyle = accent;
  ctx.lineWidth = 6;
  ctx.shadowColor = "rgba(" + rgb + ", 0.6)";
  ctx.shadowBlur = 18;
  ctx.stroke();
  ctx.shadowBlur = 0;

  // Glowing playhead dot
  ctx.beginPath();
  ctx.arc(headX, headY, 12 + 4 * Math.sin(gt * 8), 0, Math.PI * 2);
  ctx.fillStyle = "rgba(" + rgb + ", 0.32)";
  ctx.fill();
  ctx.beginPath();
  ctx.arc(headX, headY, 7, 0, Math.PI * 2);
  ctx.fillStyle = "#ffffff";
  ctx.fill();

  // Milestone callout pins
  pts.forEach((pt, idx) => {
    const px = gx + pt.x * gw;
    const py = gy + (1 - pt.y) * gh;
    ctx.textAlign = idx === 0 ? "left" : idx === pts.length - 1 ? "right" : "center";
    ctx.fillStyle = "#94a3b8";
    ctx.font = "700 24px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(pt.label || "", px, gy + gh + 40);

    if (headU >= pt.x - 0.02 && pt.callout) {
      ctx.beginPath();
      ctx.arc(px, py, 9, 0, Math.PI * 2);
      ctx.fillStyle = accent;
      ctx.fill();
      ctx.fillStyle = "#f8fafc";
      ctx.font = "800 26px 'Noto Sans CJK TC', sans-serif";
      ctx.fillText(pt.callout, px, Math.max(gy + 34, py - 24));
    }
  });
  ctx.textAlign = "left";
}

// --- Template 6: v9_checklist_cards (3 or 4 Numbered Animated Rule Cards) ---
function render_v9_checklist_cards(t, gt, params) {
  params = params || {};
  const accent = params.accent || "#10b981";
  const rgb = hexToRgbStr(accent);
  drawContinuousMotionBg(gt, accent, rgb);
  drawCleanV7Header(params.headline || "實戰自保檢核清單", accent, params.tag || "CHECKLIST");

  const cards = params.cards || [];
  const n = Math.max(1, Math.min(4, cards.length));
  const cols = n <= 3 ? n : 2;
  const rows = Math.ceil(n / cols);
  const gap = 36;
  const totalW = 1720, totalH = 630;
  const cardW = (totalW - gap * (cols - 1)) / cols;
  const cardH = (totalH - gap * (rows - 1)) / rows;
  const sx = 100, sy = 195;

  cards.slice(0, 4).forEach((c, idx) => {
    const col = idx % cols;
    const row = Math.floor(idx / cols);
    const x = sx + col * (cardW + gap);
    const y = sy + row * (cardH + gap);
    const prog = easeOutBack(clamp((t - idx * 0.28) / 0.52, 0, 1));
    const cCol = c.color || accent;
    const crgb = hexToRgbStr(cCol);
    const active = (Math.floor(gt * 0.9) % n) === idx;

    ctx.save();
    ctx.globalAlpha = clamp(prog, 0, 1);
    ctx.translate(0, (1 - prog) * 42);

    ctx.beginPath();
    ctx.roundRect(x, y, cardW, cardH, 24);
    ctx.fillStyle = "rgba(15, 23, 42, 0.90)";
    ctx.fill();
    ctx.strokeStyle = active ? cCol : "rgba(" + crgb + ", 0.35)";
    ctx.lineWidth = active ? 3.5 : 2;
    ctx.stroke();

    // Number badge
    ctx.beginPath();
    ctx.roundRect(x + 30, y + 28, 72, 72, 18);
    ctx.fillStyle = "rgba(" + crgb + ", 0.22)";
    ctx.fill();
    ctx.textAlign = "center";
    ctx.fillStyle = cCol;
    ctx.font = "900 38px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(c.num || ("0" + (idx + 1)), x + 66, y + 78);

    ctx.textAlign = "left";
    ctx.fillStyle = "#f8fafc";
    ctx.font = "900 34px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(c.title || "", x + 122, y + 76);

    ctx.fillStyle = "#cbd5e1";
    ctx.font = "600 26px 'Noto Sans CJK TC', sans-serif";
    drawWrappedText(c.desc || "", x + 34, y + 144, cardW - 68, 40, 4);

    if (c.badge) {
      ctx.fillStyle = cCol;
      ctx.font = "800 24px 'Noto Sans CJK TC', sans-serif";
      ctx.fillText("▸ " + c.badge, x + 34, y + cardH - 32);
    }
    ctx.restore();
  });
  ctx.textAlign = "left";
}

// --- Template 7: v9_ledger_breakdown (Animated Donut Chart + Live Ledger Rows) ---
function render_v9_ledger_breakdown(t, gt, params) {
  params = params || {};
  const accent = params.accent || "#a855f7";
  const rgb = hexToRgbStr(accent);
  drawContinuousMotionBg(gt, accent, rgb);
  drawCleanV7Header(params.headline || "代幣籌碼與成本拆解", accent, params.tag || "TOKENOMICS");

  const slices = params.slices || [
    { label: "團隊/創投鎖倉", pct: 85, color: "#f43f5e" },
    { label: "初期流通盤", pct: 15, color: "#10b981" },
  ];

  // Left animated donut
  const cx = 480, cy = 510, r = 215;
  ctx.beginPath();
  ctx.roundRect(90, 195, 780, 630, 28);
  ctx.fillStyle = "rgba(15, 23, 42, 0.88)";
  ctx.fill();
  ctx.strokeStyle = "rgba(" + rgb + ", 0.35)";
  ctx.lineWidth = 2.5;
  ctx.stroke();

  const sweep = easeOutQuart(clamp(t / 1.05, 0, 1));
  let startA = -Math.PI * 0.5 + Math.sin(gt * 0.5) * 0.06;
  slices.forEach(sl => {
    const ang = (Math.PI * 2 * (Number(sl.pct || 0) / 100)) * sweep;
    ctx.beginPath();
    ctx.arc(cx, cy, r, startA, startA + ang);
    ctx.strokeStyle = sl.color || accent;
    ctx.lineWidth = 64;
    ctx.stroke();
    startA += ang;
  });

  // Center readout
  ctx.textAlign = "center";
  ctx.fillStyle = "#f8fafc";
  ctx.font = "900 54px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText(params.center_val || "100%", cx, cy + 8);
  ctx.fillStyle = "#94a3b8";
  ctx.font = "700 24px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText(params.center_label || "總供給結構", cx, cy + 48);

  // Right live ledger rows
  const rx = 915, ry = 195, rw = 915, rh = 630;
  ctx.beginPath();
  ctx.roundRect(rx, ry, rw, rh, 28);
  ctx.fillStyle = "rgba(15, 23, 42, 0.88)";
  ctx.fill();
  ctx.strokeStyle = "rgba(148, 163, 184, 0.25)";
  ctx.lineWidth = 2;
  ctx.stroke();

  const rows = params.rows || slices.map(s => ({ label: s.label, value: s.pct + "%", desc: "", color: s.color }));
  const rowStep = Math.min(136, (rh - 60) / Math.max(1, rows.length));
  rows.slice(0, 4).forEach((rwItem, idx) => {
    const rp = easeOutCubic(clamp((t - 0.2 - idx * 0.2) / 0.45, 0, 1));
    const y0 = ry + 36 + idx * rowStep;
    const col = rwItem.color || accent;
    ctx.save();
    ctx.globalAlpha = rp;
    ctx.translate((1 - rp) * 35, 0);
    ctx.beginPath();
    ctx.roundRect(rx + 34, y0, rw - 68, rowStep - 18, 16);
    ctx.fillStyle = "rgba(30, 41, 59, 0.78)";
    ctx.fill();
    ctx.fillStyle = col;
    ctx.beginPath();
    ctx.arc(rx + 68, y0 + (rowStep - 18) * 0.5, 11, 0, Math.PI * 2);
    ctx.fill();

    ctx.textAlign = "left";
    ctx.fillStyle = "#f8fafc";
    ctx.font = "800 30px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(rwItem.label || "", rx + 98, y0 + 44);
    ctx.fillStyle = "#94a3b8";
    ctx.font = "600 22px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(rwItem.desc || "", rx + 98, y0 + 82);

    ctx.textAlign = "right";
    ctx.fillStyle = col;
    ctx.font = "900 38px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(rwItem.value || "", rx + rw - 60, y0 + 62);
    ctx.restore();
  });
  ctx.textAlign = "left";
}

// --- Template 8: v9_editorial_quote (Kinetic Hero Quote + Orbital Ring) ---
function render_v9_editorial_quote(t, gt, params) {
  params = params || {};
  const accent = params.accent || "#facc15";
  const rgb = hexToRgbStr(accent);
  drawContinuousMotionBg(gt, accent, rgb);
  drawCleanV7Header(params.headline || "核心洞察", accent, params.tag || "KEY INSIGHT");

  // Animated concentric orbital rings
  ctx.save();
  ctx.translate(W * 0.5, H * 0.53);
  for (let i = 0; i < 3; i++) {
    ctx.save();
    ctx.rotate(gt * (0.18 + i * 0.08) * (i % 2 === 0 ? 1 : -1));
    ctx.beginPath();
    ctx.setLineDash([40 + i * 20, 28 + i * 14]);
    ctx.arc(0, 0, 230 + i * 95, 0, Math.PI * 2);
    ctx.strokeStyle = "rgba(" + rgb + ", " + (0.24 - i * 0.06) + ")";
    ctx.lineWidth = 2.5;
    ctx.stroke();
    ctx.restore();
  }
  ctx.restore();
  ctx.setLineDash([]);

  // Center quote card
  const cw = 1520, ch = 500, cx = (W - cw) * 0.5, cy = 245;
  const sp = easeOutBack(clamp(t / 0.55, 0, 1));
  ctx.save();
  ctx.translate(W * 0.5, cy + ch * 0.5);
  ctx.scale(0.92 + 0.08 * sp, 0.92 + 0.08 * sp);
  ctx.translate(-W * 0.5, -(cy + ch * 0.5));

  ctx.beginPath();
  ctx.roundRect(cx, cy, cw, ch, 32);
  ctx.fillStyle = "rgba(15, 23, 42, 0.88)";
  ctx.fill();
  ctx.strokeStyle = "rgba(" + rgb + ", " + (0.5 + 0.25 * Math.sin(gt * 3.8)) + ")";
  ctx.lineWidth = 3;
  ctx.stroke();

  ctx.textAlign = "center";
  if (params.kicker) {
    ctx.fillStyle = accent;
    ctx.font = "800 30px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(params.kicker, W * 0.5, cy + 88);
  }
  ctx.fillStyle = "#f8fafc";
  ctx.font = "900 58px 'Noto Sans CJK TC', sans-serif";
  drawWrappedText(params.quote || "", W * 0.5, cy + 205, cw - 140, 82, 3);

  if (params.sub) {
    ctx.fillStyle = "#cbd5e1";
    ctx.font = "700 30px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(params.sub, W * 0.5, cy + ch - 52);
  }
  ctx.restore();
  ctx.textAlign = "left";
}

// --- Template 9: v9_native_16x9_outro (Native 1920x1080 Animated Brand Outro) ---
let _outroAvatarImg = null;
let _outroAvatarLoading = false;
function render_v9_native_16x9_outro(t, gt, params) {
  params = params || {};
  if (!_outroAvatarImg && !_outroAvatarLoading) {
    _outroAvatarLoading = true;
    const im = new Image();
    im.onload = () => { _outroAvatarImg = im; };
    im.src = params.avatar_url || "file:///workspace/daily-crypto-podcast-grokbot/assets/channel_character_assets/avatar.png";
  }
  drawContinuousMotionBg(gt, "#facc15", "250, 204, 21");

  // Gold editorial frame (strict 16:9)
  ctx.strokeStyle = "rgba(250, 204, 21, " + (0.65 + 0.2 * Math.sin(gt * 3)) + ")";
  ctx.lineWidth = 5;
  ctx.strokeRect(36, 36, W - 72, H - 72);

  // Subtle End-Screen placeholder frames on bottom left & right (non-intrusive)
  ctx.strokeStyle = "rgba(148, 163, 184, 0.22)";
  ctx.lineWidth = 2;
  ctx.beginPath(); ctx.roundRect(96, 680, 480, 270, 18); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(W - 576, 680, 480, 270, 18); ctx.stroke();
  ctx.textAlign = "center";
  // Brighter, larger recommendation labels so they read crisply on the dark grid
  ctx.strokeStyle = "rgba(250, 204, 21, 0.55)";
  ctx.lineWidth = 2.5;
  ctx.beginPath(); ctx.roundRect(96, 680, 480, 270, 18); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(W - 576, 680, 480, 270, 18); ctx.stroke();
  ctx.fillStyle = "rgba(254, 243, 199, 0.96)";
  ctx.font = "800 28px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText(params.left_label || "推薦觀看｜下一集精彩內容", 96 + 240, 825);
  ctx.fillText("推薦清單｜幣圈報報精選", W - 576 + 240, 825);

  // Circular Avatar Emblem (STRICT 1:1 circle, zero aspect distortion!)
  const cx = W * 0.5, cy = 275, r = 162;
  // Rotating golden glow ring
  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate(gt * 0.65);
  ctx.beginPath();
  ctx.setLineDash([48, 22]);
  ctx.arc(0, 0, r + 18, 0, Math.PI * 2);
  ctx.strokeStyle = "rgba(250, 204, 21, 0.85)";
  ctx.lineWidth = 4;
  ctx.stroke();
  ctx.restore();
  ctx.setLineDash([]);

  if (_outroAvatarImg) {
    ctx.save();
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.closePath();
    ctx.clip();
    ctx.drawImage(_outroAvatarImg, cx - r, cy - r, r * 2, r * 2);
    ctx.restore();
  }
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, Math.PI * 2);
  ctx.strokeStyle = "#facc15";
  ctx.lineWidth = 5;
  ctx.stroke();

  // Headline & Subtitle
  const p = easeOutCubic(clamp(t / 0.8, 0, 1));
  ctx.save();
  ctx.globalAlpha = p;
  ctx.textAlign = "center";
  ctx.fillStyle = "#ffffff";
  ctx.font = "900 54px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText(params.headline || "喜歡這集喵懂幣圈嗎？記得訂閱「幣圈報報」並開啟小鈴鐺！", W * 0.5, 535);

  ctx.fillStyle = "#facc15";
  ctx.font = "800 34px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText(params.sub || "以太喵 × 比特汪｜每天帶你看懂加密市場背後的真實邏輯", W * 0.5, 608);
  ctx.restore();
  ctx.textAlign = "left";
}

// --- Vertical 9:16 Shorts Dynamic Scene (1080x1920) ---
function render_v9_shorts_card(t, gt, params) {
  params = params || {};
  const accent = params.accent || "#f43f5e";
  const rgb = hexToRgbStr(accent);
  const sw = canvas.width, sh = canvas.height;

  // Deep animated cyber background
  const g = ctx.createRadialGradient(sw * (0.5 + 0.18 * Math.sin(gt * 1.5)), sh * (0.38 + 0.14 * Math.cos(gt * 1.2)), 60, sw * 0.5, sh * 0.5, sh * 0.74);
  g.addColorStop(0, "rgba(" + rgb + ", 0.22)");
  g.addColorStop(0.55, "#0b1328");
  g.addColorStop(1, "#040710");
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, sw, sh);

  // Moving grid
  ctx.strokeStyle = "rgba(" + rgb + ", 0.28)";
  ctx.lineWidth = 1.5;
  const off = (gt * 96) % 84;
  for (let x = -84; x < sw + 84; x += 84) {
    ctx.beginPath(); ctx.moveTo(x + off * 0.4, 0); ctx.lineTo(x + off * 0.4, sh); ctx.stroke();
  }
  for (let y = -84; y < sh + 84; y += 84) {
    ctx.beginPath(); ctx.moveTo(0, y + off); ctx.lineTo(sw, y + off); ctx.stroke();
  }
  // Ambient particles
  for (let i = 0; i < 36; i++) {
    const px = ((i * 197 + gt * 26) % sw);
    const py = ((i * 313 + gt * (38 + (i % 5) * 9)) % sh);
    ctx.beginPath();
    ctx.arc(px, py, 2.5 + (i % 3), 0, Math.PI * 2);
    ctx.fillStyle = "rgba(" + rgb + ", 0.45)";
    ctx.fill();
  }

  // Top brand pill
  ctx.beginPath();
  ctx.roundRect(70, 96, sw - 140, 78, 22);
  ctx.fillStyle = "rgba(15, 23, 42, 0.88)";
  ctx.fill();
  ctx.strokeStyle = accent;
  ctx.lineWidth = 3;
  ctx.stroke();
  ctx.textAlign = "center";
  ctx.fillStyle = accent;
  ctx.font = "900 34px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText(params.tag || "喵懂幣圈 EP05｜空投反嚕真相", sw * 0.5, 148);

  // Main hero KPI card (kept strictly in upper-mid zone so bars sit far above bottom subtitles)
  const slam = easeOutBack(clamp(t / 0.5, 0, 1));
  ctx.save();
  ctx.translate(sw * 0.5, 555);
  ctx.scale(0.88 + 0.12 * slam, 0.88 + 0.12 * slam);
  ctx.translate(-sw * 0.5, -555);

  ctx.beginPath();
  ctx.roundRect(70, 210, sw - 140, 680, 34);
  ctx.fillStyle = "rgba(15, 23, 42, 0.92)";
  ctx.fill();
  ctx.strokeStyle = "rgba(" + rgb + ", " + (0.55 + 0.25 * Math.sin(gt * 4.5)) + ")";
  ctx.lineWidth = 4;
  ctx.stroke();

  // Pulsing ring
  const rr = 100 + ((gt * 140) % 210);
  ctx.beginPath();
  ctx.arc(sw * 0.5, 490, rr, 0, Math.PI * 2);
  ctx.strokeStyle = "rgba(" + rgb + ", " + Math.max(0, 0.35 * (1 - (rr - 100) / 210)).toFixed(3) + ")";
  ctx.lineWidth = 4;
  ctx.stroke();

  ctx.fillStyle = "#cbd5e1";
  ctx.font = "800 36px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText(params.top_label || "", sw * 0.5, 295);

  const kpiStr = String(params.kpi_value || "88%");
  const fsz = kpiStr.length > 6 ? 124 : 200;
  ctx.fillStyle = accent;
  ctx.shadowColor = "rgba(" + rgb + ", 0.6)";
  ctx.shadowBlur = 32;
  ctx.font = "900 " + fsz + "px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText(kpiStr, sw * 0.5, 525);
  ctx.shadowBlur = 0;

  ctx.fillStyle = "#ffffff";
  ctx.font = "900 48px 'Noto Sans CJK TC', sans-serif";
  drawWrappedText(params.headline || "", sw * 0.5, 645, sw - 220, 64, 2);

  ctx.fillStyle = "#94a3b8";
  ctx.font = "700 32px 'Noto Sans CJK TC', sans-serif";
  drawWrappedText(params.sub || "", sw * 0.5, 790, sw - 220, 44, 2);
  ctx.restore();

  // Animated comparison bars below card (y <= 1160, leaving >340px clear gap above subtitle band!)
  const bars = params.bars || [];
  bars.slice(0, 2).forEach((b, idx) => {
    const bp = easeOutQuart(clamp((t - 0.35 - idx * 0.2) / 0.7, 0, 1));
    const by = 960 + idx * 130;
    ctx.textAlign = "left";
    ctx.fillStyle = "#f8fafc";
    ctx.font = "800 34px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(b.label || "", 90, by);
    ctx.textAlign = "right";
    ctx.fillStyle = b.color || accent;
    ctx.font = "900 38px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(b.display || "", sw - 90, by);

    ctx.beginPath();
    ctx.roundRect(90, by + 22, sw - 180, 44, 14);
    ctx.fillStyle = "rgba(30, 41, 59, 0.9)";
    ctx.fill();
    ctx.beginPath();
    ctx.roundRect(90, by + 22, Math.max(24, (sw - 180) * clamp(Number(b.pct || 0.5), 0.08, 1.0) * bp), 44, 14);
    ctx.fillStyle = b.color || accent;
    ctx.fill();
  });

  ctx.textAlign = "left";
}


// ============================================================================
// 《好書深潛：分層貨幣 Layered Money》 Bespoke 30fps HTML5 Canvas Motion Graphics
// 1. v9_layered_pyramid    : Animated 3D-feel Layered Money Pyramid (L1-L4 + finality beam)
// 2. v9_balance_sheet_flow : Animated Balance Sheet T-Account & Cross-Layer IOU Particle Flow
// 3. v9_monetary_timeline  : Animated 1252->2026 Monetary History Timeline with Travelling Pulse
// ============================================================================

function render_v9_layered_pyramid(t, gt, params) {
  params = params || {};
  const D = Math.max(2.5, Number(params.shot_dur || 5.5));
  const p = clamp(t / D, 0, 1);
  const accent = params.accent || "#f59e0b";
  const rgb = hexToRgbStr(accent);

  // Editorial Book Deep Dive navy-gold backdrop with subtle animated grid
  ctx.fillStyle = "#07111c";
  ctx.fillRect(0, 0, W, H);
  ctx.strokeStyle = "rgba(56, 189, 248, 0.065)";
  ctx.lineWidth = 1;
  const gxOff = (gt * 14) % 96;
  for (let x = -96 + gxOff; x < W + 96; x += 96) {
    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
  }
  for (let y = 0; y < H; y += 96) {
    ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
  }
  const rad = ctx.createRadialGradient(W * 0.42, H * 0.56, 40, W * 0.42, H * 0.56, 760);
  rad.addColorStop(0, "rgba(" + rgb + ", 0.16)");
  rad.addColorStop(1, "rgba(7, 17, 28, 0)");
  ctx.fillStyle = rad;
  ctx.fillRect(0, 0, W, H);

  drawCleanV7Header(params.headline || "《分層貨幣》現代金融金字塔", accent, params.tag || "BOOK DEEP DIVE｜LAYERED MONEY");

  const layers = params.layers || [
    { tier: "LAYER 1", title: "第一層：最終結算資產", desc: "黃金／美國國債／比特幣（零對手風險）", color: "#f59e0b" },
    { tier: "LAYER 2", title: "第二層：央行與商銀負債", desc: "銀行準備金／商業銀行存款／合規穩定幣", color: "#38bdf8" },
    { tier: "LAYER 3", title: "第三層：衍生流通通道", desc: "交易所餘額／支付 App／現貨 ETF 憑證", color: "#f43f5e" },
  ];
  const n = Math.min(4, Math.max(2, layers.length));

  // Center pyramid geometry (bottom = Layer 1 base, top = Layer N apex)
  const cx = 680;
  const baseY = 825;
  const totalH = 580;
  const layerH = totalH / n;
  const maxW = 1040;
  const minW = 340;

  // Vertical settlement-finality energy beam rising from Layer 1
  const beamH = totalH * easeOutQuart(clamp(t / 1.4, 0, 1));
  const beamGrad = ctx.createLinearGradient(cx, baseY, cx, baseY - beamH);
  beamGrad.addColorStop(0, "rgba(245, 158, 11, 0.35)");
  beamGrad.addColorStop(0.5, "rgba(56, 189, 248, 0.20)");
  beamGrad.addColorStop(1, "rgba(244, 63, 94, 0.0)");
  ctx.fillStyle = beamGrad;
  ctx.fillRect(cx - 8, baseY - beamH, 16, beamH);

  for (let i = 0; i < n; i++) {
    const item = layers[i];
    const col = item.color || accent;
    const cRgb = hexToRgbStr(col);
    const appear = easeOutBack(clamp((t - i * 0.38) / 0.55, 0, 1));
    const yBot = baseY - i * layerH - 8;
    const yTop = baseY - (i + 1) * layerH + 10;
    const wBot = maxW - (maxW - minW) * (i / n);
    const wTop = maxW - (maxW - minW) * ((i + 0.85) / n);
    const liftY = (1 - appear) * 45;

    ctx.save();
    ctx.globalAlpha = clamp(appear, 0, 1);
    ctx.translate(0, liftY);

    // 3D trapezoid tier
    ctx.beginPath();
    ctx.moveTo(cx - wBot * 0.5, yBot);
    ctx.lineTo(cx + wBot * 0.5, yBot);
    ctx.lineTo(cx + wTop * 0.5, yTop);
    ctx.lineTo(cx - wTop * 0.5, yTop);
    ctx.closePath();
    const fillG = ctx.createLinearGradient(cx - wBot * 0.5, yTop, cx + wBot * 0.5, yBot);
    fillG.addColorStop(0, "rgba(15, 29, 48, 0.94)");
    fillG.addColorStop(1, "rgba(" + cRgb + ", 0.26)");
    ctx.fillStyle = fillG;
    ctx.fill();

    const pulse = 0.65 + 0.35 * Math.sin(gt * 3.8 - i * 1.1);
    ctx.strokeStyle = "rgba(" + cRgb + ", " + pulse.toFixed(3) + ")";
    ctx.lineWidth = 3.5;
    ctx.stroke();

    // Tier badge & text inside trapezoid
    const midY = (yBot + yTop) * 0.5;
    ctx.textAlign = "center";
    ctx.fillStyle = col;
    ctx.font = "900 24px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(item.tier || ("LAYER " + (i + 1)), cx, midY - 26);

    ctx.fillStyle = "#f8fafc";
    ctx.font = "900 34px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(item.title || "", cx, midY + 14);

    ctx.fillStyle = "#cbd5e1";
    ctx.font = "700 22px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(item.desc || "", cx, midY + 48);
    ctx.restore();
  }

  // Right-side Trust vs Speed Meter Card
  const rx = 1280, ry = 230, rw = 556, rh = 595;
  const rAppear = easeOutQuart(clamp((t - 0.35) / 0.65, 0, 1));
  ctx.save();
  ctx.globalAlpha = rAppear;
  ctx.beginPath();
  ctx.roundRect(rx, ry, rw, rh, 26);
  ctx.fillStyle = "rgba(11, 22, 38, 0.92)";
  ctx.fill();
  ctx.strokeStyle = "rgba(231, 182, 90, 0.45)";
  ctx.lineWidth = 2.5;
  ctx.stroke();

  ctx.textAlign = "left";
  ctx.fillStyle = "#e7b65a";
  ctx.font = "900 26px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText("層級運作法則", rx + 34, ry + 56);

  // Upward arrow: Speed & Counterparty Risk
  ctx.fillStyle = "#f43f5e";
  ctx.font = "800 28px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText("▲ 越往上層：流通越快，欠條風險越高", rx + 34, ry + 124);

  ctx.fillStyle = "#f59e0b";
  ctx.font = "800 28px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText("▼ 越往下層：結算越終極，信任依賴越低", rx + 34, ry + 178);

  // Animated risk gradient bar
  const barX = rx + 34, barY = ry + 225, barW = rw - 68, barH = 26;
  const bgG = ctx.createLinearGradient(barX, barY, barX + barW, barY);
  bgG.addColorStop(0, "#f59e0b");
  bgG.addColorStop(0.5, "#38bdf8");
  bgG.addColorStop(1, "#f43f5e");
  ctx.beginPath();
  ctx.roundRect(barX, barY, barW, barH, 13);
  ctx.fillStyle = bgG;
  ctx.fill();

  const knobX = barX + barW * (0.15 + 0.72 * (0.5 + 0.5 * Math.sin(gt * 1.4)));
  ctx.beginPath();
  ctx.arc(knobX, barY + barH * 0.5, 16, 0, Math.PI * 2);
  ctx.fillStyle = "#ffffff";
  ctx.fill();
  ctx.strokeStyle = "#07111c";
  ctx.lineWidth = 4;
  ctx.stroke();

  // Verdict callout inside right card
  ctx.fillStyle = "#e2e8f0";
  ctx.font = "800 30px 'Noto Sans CJK TC', sans-serif";
  drawWrappedText(params.verdict || "搞懂你的錢落在哪一層，才不會在擠兌時變韭菜！", rx + 34, ry + 325, rw - 68, 46, 5);
  ctx.restore();
  ctx.textAlign = "left";
}

function render_v9_balance_sheet_flow(t, gt, params) {
  params = params || {};
  const accent = params.accent || "#38bdf8";
  const rgb = hexToRgbStr(accent);

  ctx.fillStyle = "#07111c";
  ctx.fillRect(0, 0, W, H);
  drawContinuousMotionBg(gt, accent, rgb);
  drawCleanV7Header(params.headline || "資產負債表：誰的資產，就是誰的欠條", accent, params.tag || "BALANCE SHEET｜T-ACCOUNT FLOW");

  const leftTitle = params.left_title || "資產端 ASSETS（底層儲備）";
  const rightTitle = params.right_title || "負債端 LIABILITIES（發出的欠條）";
  const leftItems = params.left_items || [
    { label: "美國短天期國債 (T-Bills)", value: "1,410 億美元", color: "#f59e0b" },
    { label: "實體黃金／比特幣冷儲備", value: "Layer 1 硬資產", color: "#10b981" },
  ];
  const rightItems = params.right_items || [
    { label: "流通穩定幣 / 銀行存款", value: "Layer 2 欠條", color: "#38bdf8" },
    { label: "交易所帳面餘額 / ETF", value: "Layer 3 衍生憑證", color: "#f43f5e" },
  ];

  // Left T-Account Panel (Assets)
  const lx = 86, ly = 210, pw = 760, ph = 580;
  const rx = 1074;
  const panelIn = easeOutQuart(clamp(t / 0.55, 0, 1));

  function drawColumn(x, title, items, borderCol, delay) {
    const a = easeOutQuart(clamp((t - delay) / 0.55, 0, 1));
    ctx.save();
    ctx.globalAlpha = a;
    ctx.translate(0, (1 - a) * 28);
    ctx.beginPath();
    ctx.roundRect(x, ly, pw, ph, 26);
    ctx.fillStyle = "rgba(11, 22, 38, 0.92)";
    ctx.fill();
    ctx.strokeStyle = borderCol;
    ctx.lineWidth = 3;
    ctx.stroke();

    ctx.fillStyle = borderCol;
    ctx.font = "900 30px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(title, x + 36, ly + 62);
    ctx.beginPath();
    ctx.moveTo(x + 30, ly + 86);
    ctx.lineTo(x + pw - 30, ly + 86);
    ctx.strokeStyle = "rgba(148, 163, 184, 0.25)";
    ctx.lineWidth = 2;
    ctx.stroke();

    items.slice(0, 3).forEach((it, idx) => {
      const ip = easeOutBack(clamp((t - delay - 0.25 - idx * 0.22) / 0.45, 0, 1));
      const iy = ly + 124 + idx * 142;
      ctx.save();
      ctx.globalAlpha = clamp(ip, 0, 1);
      ctx.beginPath();
      ctx.roundRect(x + 32, iy, pw - 64, 118, 18);
      ctx.fillStyle = "rgba(15, 23, 42, 0.95)";
      ctx.fill();
      ctx.strokeStyle = it.color || borderCol;
      ctx.lineWidth = 2.5;
      ctx.stroke();

      ctx.fillStyle = "#f8fafc";
      ctx.font = "800 30px 'Noto Sans CJK TC', sans-serif";
      ctx.fillText(it.label || "", x + 56, iy + 48);

      ctx.fillStyle = it.color || borderCol;
      ctx.font = "900 34px 'Noto Sans CJK TC', sans-serif";
      ctx.fillText(it.value || "", x + 56, iy + 96);
      ctx.restore();
    });
    ctx.restore();
  }

  drawColumn(lx, leftTitle, leftItems, "#f59e0b", 0.05);
  drawColumn(rx, rightTitle, rightItems, "#38bdf8", 0.25);

  // Center Animated Flow Bridge (Assets -> Liabilities)
  const bridgeX1 = lx + pw + 16;
  const bridgeX2 = rx - 16;
  const midY = ly + ph * 0.5;
  ctx.save();
  ctx.globalAlpha = panelIn;
  ctx.strokeStyle = "rgba(245, 158, 11, 0.45)";
  ctx.lineWidth = 6;
  ctx.beginPath();
  ctx.moveTo(bridgeX1, midY);
  ctx.lineTo(bridgeX2, midY);
  ctx.stroke();

  // Flowing glowing particles across the bridge
  for (let i = 0; i < 6; i++) {
    const prog = ((gt * 0.65 + i / 6) % 1);
    const px = bridgeX1 + (bridgeX2 - bridgeX1) * prog;
    ctx.beginPath();
    ctx.arc(px, midY, 8 + 3 * Math.sin(gt * 6 + i), 0, Math.PI * 2);
    ctx.fillStyle = prog < 0.5 ? "#f59e0b" : "#38bdf8";
    ctx.fill();
  }

  // Center pill label
  ctx.beginPath();
  ctx.roundRect(W * 0.5 - 92, midY - 68, 184, 50, 14);
  ctx.fillStyle = "rgba(15, 23, 42, 0.96)";
  ctx.fill();
  ctx.strokeStyle = "#e7b65a";
  ctx.lineWidth = 2.5;
  ctx.stroke();
  ctx.textAlign = "center";
  ctx.fillStyle = "#fde047";
  ctx.font = "900 24px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText(params.bridge_label || "包裝發行 ➔", W * 0.5, midY - 35);

  // Bottom verdict strip (above subtitle band y<=865)
  ctx.beginPath();
  ctx.roundRect(86, 810, W - 172, 62, 16);
  ctx.fillStyle = "rgba(15, 23, 42, 0.90)";
  ctx.fill();
  ctx.strokeStyle = "rgba(" + rgb + ", 0.45)";
  ctx.lineWidth = 2;
  ctx.stroke();
  ctx.fillStyle = "#f8fafc";
  ctx.font = "800 28px 'Noto Sans CJK TC', sans-serif";
  ctx.fillText(params.verdict || "一張資產負債表，決定你的錢是硬資產還是別人的負債！", W * 0.5, 851);
  ctx.restore();
  ctx.textAlign = "left";
}

function render_v9_monetary_timeline(t, gt, params) {
  params = params || {};
  const D = Math.max(2.5, Number(params.shot_dur || 5.5));
  const p = clamp(t / D, 0, 1);
  const accent = params.accent || "#e7b65a";
  const rgb = hexToRgbStr(accent);

  ctx.fillStyle = "#07111c";
  ctx.fillRect(0, 0, W, H);
  drawContinuousMotionBg(gt, accent, rgb);
  drawCleanV7Header(params.headline || "八百年貨幣分層演進史", accent, params.tag || "MONETARY TIMELINE｜1252 — 2026");

  const events = params.events || [
    { year: "1252", title: "佛羅倫斯金幣", sub: "歐洲第一代 Layer 1", color: "#f59e0b" },
    { year: "1609", title: "阿姆斯特丹銀行", sub: "100%儲備到挪用破產", color: "#38bdf8" },
    { year: "1913", title: "聯準會成立", sub: "四層現代金融金字塔", color: "#a78bfa" },
    { year: "1971", title: "尼克森衝擊", sub: "黃金退場・美債篡位", color: "#f43f5e" },
    { year: "2026", title: "美債穩定幣 & ETF", sub: "比特幣雙金字塔時代", color: "#10b981" },
  ];

  const trackY = 470;
  const xStart = 160;
  const xEnd = W - 160;
  const span = xEnd - xStart;
  const reveal = easeOutQuart(clamp(t / (D * 0.65), 0, 1));

  // Base line
  ctx.beginPath();
  ctx.moveTo(xStart, trackY);
  ctx.lineTo(xEnd, trackY);
  ctx.strokeStyle = "rgba(148, 163, 184, 0.25)";
  ctx.lineWidth = 8;
  ctx.stroke();

  // Animated progress line
  ctx.beginPath();
  ctx.moveTo(xStart, trackY);
  ctx.lineTo(xStart + span * reveal, trackY);
  const lg = ctx.createLinearGradient(xStart, trackY, xEnd, trackY);
  lg.addColorStop(0, "#f59e0b");
  lg.addColorStop(0.5, "#38bdf8");
  lg.addColorStop(1, "#10b981");
  ctx.strokeStyle = lg;
  ctx.lineWidth = 8;
  ctx.stroke();

  const n = events.length;
  events.forEach((ev, idx) => {
    const frac = n > 1 ? idx / (n - 1) : 0.5;
    const nx = xStart + span * frac;
    const ep = easeOutBack(clamp((reveal - frac * 0.78) / 0.25, 0, 1));
    const col = ev.color || accent;
    const isTop = (idx % 2 === 0);

    ctx.save();
    ctx.globalAlpha = clamp(ep, 0, 1);

    // Glowing node
    const pulseR = 20 + 4 * Math.sin(gt * 4.5 - idx);
    ctx.beginPath();
    ctx.arc(nx, trackY, pulseR, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(" + hexToRgbStr(col) + ", 0.28)";
    ctx.fill();
    ctx.beginPath();
    ctx.arc(nx, trackY, 13, 0, Math.PI * 2);
    ctx.fillStyle = col;
    ctx.fill();

    // Connector stem
    const cardW = 310, cardH = 165;
    const cardX = clamp(nx - cardW * 0.5, 68, W - 68 - cardW);
    const cardY = isTop ? (trackY - 215) : (trackY + 50);
    ctx.beginPath();
    ctx.moveTo(nx, isTop ? trackY - 14 : trackY + 14);
    ctx.lineTo(nx, isTop ? cardY + cardH : cardY);
    ctx.strokeStyle = col;
    ctx.lineWidth = 3;
    ctx.stroke();

    // Milestone card
    ctx.beginPath();
    ctx.roundRect(cardX, cardY, cardW, cardH, 20);
    ctx.fillStyle = "rgba(11, 22, 38, 0.94)";
    ctx.fill();
    ctx.strokeStyle = col;
    ctx.lineWidth = 2.5;
    ctx.stroke();

    ctx.textAlign = "center";
    ctx.fillStyle = col;
    ctx.font = "900 38px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(ev.year || "", cardX + cardW * 0.5, cardY + 50);

    ctx.fillStyle = "#ffffff";
    ctx.font = "900 28px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(ev.title || "", cardX + cardW * 0.5, cardY + 98);

    ctx.fillStyle = "#cbd5e1";
    ctx.font = "700 22px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(ev.sub || "", cardX + cardW * 0.5, cardY + 138);
    ctx.restore();
  });

  // Bottom summary bar
  if (params.verdict) {
    ctx.textAlign = "center";
    ctx.fillStyle = "#fde047";
    ctx.font = "800 28px 'Noto Sans CJK TC', sans-serif";
    ctx.fillText(params.verdict, W * 0.5, 845);
  }
  ctx.textAlign = "left";
}
