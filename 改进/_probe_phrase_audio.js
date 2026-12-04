/* 短语读音提速（A+B）验收探针
   在真页面上把桥和 Audio 换成假实现，量「点下去 → 真的开始播」的时间：
   1) 短语不再去查本地单词音频包（A）
   2) 引擎没就绪时只等 150ms（原 400）
   3) TTS 说 ok 但没出声，450ms 后判失败、先掐引擎再走在线（原 700 且不掐）
   4) 单个源没出声的超时可由 opt.srcMs 收紧（短语 900，单词仍 2600）
   5) 单词那条链一个字都没动（仍然本地包优先）
   6) ttsWarm 会过桥且 15 秒内不重复
   用法：node 改进/_shot_eval.js <html> 324 740 x.png 1 - - 改进/_probe_phrase_audio.js 4000 */
(async () => {
  const R = {}, ok = [], bad = [];
  let t0 = 0, playAt = [], urls = [], localCalls = 0, stopCalls = 0, warmCalls = 0;
  let ttsMode = "not_ready", ttsOk = "ok", lastSt = "pending";
  const t = () => Math.round(performance.now() - t0);
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const chk = (name, cond, extra) => { (cond ? ok : bad).push(name + (extra === undefined ? "" : " → " + extra)); };

  window.AndroidBridge = window.AndroidBridge || {};
  window.AndroidBridge.audioFileUrl = () => { localCalls++; return null; };
  window.AndroidTTS = {
    warm(){ warmCalls++; return "ready"; },
    stop(){ stopCalls++; },
    lastStatus(){ return lastSt; },
    speak(){ return ttsMode === "ready" ? ttsOk : "not_ready"; }
  };
  const KeepAudio = window.Audio;
  window.Audio = class {
    constructor(){ this._src=""; this.onerror=null; this.onplaying=null; this.onended=null; }
    set src(v){ this._src=v; urls.push(String(v)); }
    get src(){ return this._src; }
    play(){ playAt.push(t()); if(this.onplaying) this.onplaying(); return Promise.resolve(); }
    pause(){}
  };
  const reset = () => { playAt = []; urls = []; localCalls = 0; stopCalls = 0; };

  try { settings.sentVoice = "offline"; } catch(e){ bad.push("改不了 settings.sentVoice"); }

  /* ① 短语：引擎没就绪 → 150ms 后重试，仍不行就联网 */
  reset(); ttsMode = "not_ready"; t0 = performance.now();
  speakLoose("take care of");
  await wait(600);
  R["①首个音频"] = { ms: playAt[0], 本地包查询: localCalls, url: (urls[0]||"").slice(0,70) };
  chk("① 短语不去查本地单词包", localCalls === 0, localCalls);
  chk("① 出声 ≈150ms（原 400+）", playAt[0] !== undefined && playAt[0] >= 120 && playAt[0] <= 400, playAt[0]);
  chk("① 走百度整句音源", /fanyi\.baidu\.com\/gettts/.test(urls[0]||""));
  chk("① 末尾补句号（防截断）", /take%20care%20of\./.test(urls[0]||""));

  /* ② TTS 说 ok 但没出声：≈450ms 判失败 → 掐引擎 → 在线 */
  reset(); ttsMode = "ready"; ttsOk = "ok"; lastSt = "pending"; t0 = performance.now();
  speakLoose("in the morning");
  await wait(900);
  R["②静默失败转在线"] = { ms: playAt[0], 掐引擎次数: stopCalls };
  chk("② 判失败先掐掉引擎（防双重朗读）", stopCalls >= 1, stopCalls);
  chk("② 转在线 ≈450ms（原 1100+）", playAt[0] !== undefined && playAt[0] >= 400 && playAt[0] <= 800, playAt[0]);

  /* ③ srcMs 生效：假 Audio 的 play() 永不 resolve、也不 onplaying（等于死源），
        120ms 后就该放弃换下一个源 / 掉到 TTS
        ⚠ 真浏览器里 play() 的 promise 是「真的开始播」才 resolve，所以这里必须挂住，
        否则 p.then(clear) 会把超时计时器提前清掉（第一次写这个探针就是这么被骗的） */
  reset();
  const DeadAudio = class {
    constructor(){ this.onplaying=null; this.onerror=null; this.onended=null; }
    set src(v){ urls.push(String(v)); }
    get src(){ return ""; }
    play(){ return new Promise(()=>{}); }
    pause(){}
  };
  window.Audio = DeadAudio;
  let failAt = -1, failSt = "";
  t0 = performance.now();
  speakSources("x y", [() => "http://stub/never.mp3"], st => { failAt = t(); failSt = st; }, { srcMs: 120 });
  await wait(400);
  R["③单源超时"] = { 放弃时刻: failAt, 状态: failSt };
  chk("③ srcMs 收紧生效（120ms 就放弃死源）", failAt >= 100 && failAt <= 350, failAt);
  window.Audio = KeepAudio;

  /* ④ 单词链没动：本地包优先，仍是原来的 2600 超时 */
  reset(); ttsMode = "ready"; ttsOk = "ok"; lastSt = "playing"; t0 = performance.now();
  /* 换回会记账的假 Audio（③ 用的是「死源」那个） */
  window.Audio = class {
    constructor(){ this.onplaying=null; this.onerror=null; this.onended=null; }
    set src(v){ urls.push(String(v)); }
    get src(){ return ""; }
    play(){ playAt.push(t()); if(this.onplaying) this.onplaying(); return Promise.resolve(); }
    pause(){}
  };
  window.AndroidBridge.audioFileUrl = () => { localCalls++; return "file:///android_asset/audio/a_us.mp3"; };
  speakReal("apple");
  await wait(200);
  R["④单词"] = { 本地包查询: localCalls, url: (urls[0]||"").slice(0,50) };
  chk("④ 单词仍先查本地音频包", localCalls >= 1, localCalls);
  chk("④ 单词仍播本地文件", /android_asset\/audio/.test(urls[0]||""));
  window.AndroidBridge.audioFileUrl = () => { localCalls++; return null; };

  /* ⑤ 预热：会过桥；15 秒内不重复（先把节流打回未预热状态）
     注意 lastStatus 要先离开 playing —— 11-12 起「正在朗读时不动引擎」是保护，
     否则预热会被自己跳过，这不是 bug。 */
  lastSt = "done"; ttsWarmAt = 0; ttsWarmState = "";
  const w0 = warmCalls;
  ttsWarm(); ttsWarm(); ttsWarm();
  chk("⑤ 15 秒内预热只过桥一次", warmCalls === w0 + 1, warmCalls - w0);

  /* ⑥ 参数还在位 */
  R.参数 = PH_OPT;
  chk("⑥ 短语参数 = 150/450/900", PH_OPT.readyMs === 150 && PH_OPT.verifyMs === 450 && PH_OPT.srcMs === 900, JSON.stringify(PH_OPT));

  /* ⑦ 引擎一开始没就绪、重试才回 ok 但不真出声 → 仍要落到在线（11-12 补的漏洞） */
  reset(); ttsMode = "ready"; let firstSpeak = true;
  const origSpeak = window.AndroidTTS.speak;
  window.AndroidTTS.speak = function(){ const r = firstSpeak ? "not_ready" : "ok"; firstSpeak = false; return r; };
  lastSt = "pending"; t0 = performance.now();
  speakLoose("look forward to");
  await wait(1000);
  R["⑦重试后仍静默"] = { 转在线ms: playAt[0], 掐引擎: stopCalls };
  chk("⑦ 重试拿到 ok 却没声 → 仍能落到在线", playAt[0] !== undefined && playAt[0] <= 1000, playAt[0]);
  chk("⑦ 落到在线前掐了引擎", stopCalls >= 1, stopCalls);
  window.AndroidTTS.speak = origSpeak;

  R.通过 = ok.length; R.失败 = bad.length;
  R.明细通过 = ok; R.明细失败 = bad;
  return R;
})()
