/* 验证：采样包加载成功、解码成功、三段按计划的参数都能真的响 */
(async () => {
  const errs = [];
  window.addEventListener('error', e => errs.push(e.message));
  const r = { hasPack: !!window.SFX_DEMO, ids: window.SFX_DEMO ? Object.keys(window.SFX_DEMO) : [] };
  if (!window.SFX_DEMO) return Object.assign(r, { errs, note: 'pack 没加载（script src 没走到）' });
  loadSamples();
  // 等解码
  for (let i = 0; i < 40 && Object.keys(SAMP).length < 3; i++) await new Promise(x => setTimeout(x, 100));
  r.decoded = Object.keys(SAMP).map(k => k + ':' + SAMP[k].duration.toFixed(2) + 's/' + SAMP[k].sampleRate);
  r.gains = Object.keys(window.SFX_DEMO).map(k => k + '=' + window.SFX_DEMO[k].gain);
  // 按实际时间轴参数试放（同时验证不会抛错、返回 true）
  const n = ac().currentTime + 0.05;
  const plan = [
    ['1163', { off: 0.45, dur: 1.38, fadeIn: 0.05, fadeOut: 0.18 }],
    ['200',  { off: 0,    dur: 1.42, fadeIn: 0.05, fadeOut: 0.10 }],
    ['2709', { off: 0.02, dur: 0.66, fadeIn: 0.02, fadeOut: 0.15 }]
  ];
  r.playOk = plan.map(([id, o]) => id + ':' + samp(id, n + 0.3 * plan.findIndex(p => p[0] === id), o));
  r.busOk = !!sampBus();
  r.errs = errs;
  return r;
})()
