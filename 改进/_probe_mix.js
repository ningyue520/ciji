/* 把「采样 + 撞击」这一段离线渲染一遍，看真实混音的峰值/包络会不会削顶。
   ⚠ 这里的时间点是照着 TL 抄的，只用于测量；改 TL 要同步改这里（改动很小）。 */
(async () => {
  const ERR = [];
  window.addEventListener('error', e => ERR.push(e.message));
  loadSamples();
  for (let i = 0; i < 60 && Object.keys(SAMP).length < 3; i++) await new Promise(x => setTimeout(x, 100));

  async function render(kind) {
    const SR = 48000, LEN = 4.0;
    const OAC = new OfflineAudioContext(1, Math.round(SR * LEN), SR);
    AC = OAC;                                   /* 所有音效函数都走 ac()，直接换掉 */
    /* ac() 里会 resume()，离线上下文在 startRendering 之前是 suspended，
       直接调会抛 InvalidStateError。测量期间把 ac 换成一个只返回 AC 的壳。 */
    ac = function(){ return AC; };
    MASTER = OAC.createGain(); MASTER.gain.value = 0.9; MASTER.connect(OAC.destination);
    SAMP_BUS = null;
    if (kind === 'ink') {
      samp('1163', 0.84, { off: 0.45, dur: 1.38, fadeIn: 0.05, fadeOut: 0.18 });
      thud(0.36, 150, 0.34, 0.26); chime(0.38, 0.085);
      thud(0.60, 138, 0.22, 0.22);
      thud(2.18, 92, 0.30, 0.5); chime(2.18, 0.05);
      tone(2.28, { type: 'sine', f0: 392, f1: 588, dur: 0.8, vol: 0.028 });
      air(0.00, 2.2, 0.03);
    } else {
      hum(0.00, 3.3, 0.045);
      for (let i = 0; i < 4; i++) ratchet(0.38 + i * 0.235, 0.9 - i * 0.07);
      latch(1.06, 0.7); boltSlide(1.08);
      hiss(1.20, 0.9, 0.10);
      samp('200', 1.24, { off: 0, dur: 1.42, fadeIn: 0.05, fadeOut: 0.10 });
      slam(2.66);
      samp('2709', 2.72, { off: 0.02, dur: 0.66, fadeIn: 0.02, fadeOut: 0.15 });
      chime(3.02, 0.05);
    }
    const buf = await OAC.startRendering();
    const d = buf.getChannelData(0), sr = buf.sampleRate, win = Math.round(sr * 0.1), rows = [];
    let pk = 0, over = 0;
    for (let i = 0; i < d.length; i++) { const v = Math.abs(d[i]); if (v > pk) pk = v; if (v > 0.999) over++; }
    for (let s = 0; s + win <= d.length; s += win) {
      let sum = 0; for (let i = s; i < s + win; i++) sum += d[i] * d[i];
      rows.push([+(s / sr).toFixed(1), +(20 * Math.log10(Math.sqrt(sum / win) + 1e-9)).toFixed(1)]);
    }
    return { peak: +pk.toFixed(3), overSamples: over, rows };
  }
  return { ink: await render('ink'), tech: await render('tech'), errs: ERR };
})()
