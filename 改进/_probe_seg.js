/* 量指定窗口的 RMS/峰值，用来定增益 */
(async () => {
  const SEG = { '1163': [0.45, 1.40], '200': [0.00, 1.42], '2709': [0.00, 0.80] };
  const c = new (window.OfflineAudioContext || window.webkitOfflineAudioContext)(1, 1, 44100);
  const out = {};
  for (const id in SEG) {
    const bin = atob(SFX_PACK[id].b64);
    const u8 = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    const buf = await c.decodeAudioData(u8.buffer);
    const d = buf.getChannelData(0), sr = buf.sampleRate;
    const s0 = Math.floor(SEG[id][0] * sr), n = Math.floor(SEG[id][1] * sr);
    let sum = 0, pk = 0;
    for (let i = s0; i < Math.min(s0 + n, d.length); i++) { sum += d[i] * d[i]; if (Math.abs(d[i]) > pk) pk = Math.abs(d[i]); }
    const rms = Math.sqrt(sum / n);
    out[id] = { dur: +buf.duration.toFixed(2), rmsDB: +(20 * Math.log10(rms)).toFixed(1), peak: +pk.toFixed(3),
      g_neg16: +(Math.pow(10, (-16 - 20 * Math.log10(rms)) / 20)).toFixed(2),
      g_neg17: +(Math.pow(10, (-17 - 20 * Math.log10(rms)) / 20)).toFixed(2),
      peakAt_g_neg16: +(pk * Math.pow(10, (-16 - 20 * Math.log10(rms)) / 20)).toFixed(2) };
  }
  return out;
})()
