/* 隐藏 bug 审查（2026-11-12）：读音链的「延迟链串台」与「掐音覆盖不全」
   期望值来自真机现象，不照实现写：
   ① MuMu 真手指点短语、引擎未就绪 → 150ms 后那条重试链没有代次检查；
      期间切词/退出，旧链照样起来并 ++speakGen，会把新词的朗读作废。
   ② 真机远程求值：朗读中调 mhBackAct() 退出会话，speakGen 保持 126 不变、
      lastRealAudio.paused 仍为 false —— 声音继续播，换源定时器也还活着。
   ③ 正常路径不能被修坏：没切词时 150ms 重试照常发生。
   跑法：node _shot_eval.js "<主程序.html绝对路径>" 324 740 x.png 1 - - _probe_hidden_audio.js 5000
*/
(async () => {
  const out = {}, errs = [];
  const ok = (n, c, e) => { if (!c) errs.push(n + (e === undefined ? "" : " → " + e)); };
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const KeepAudio = window.Audio;
  let ttsMode = "not_ready";

  window.AndroidBridge = { audioFileUrl: () => null };
  window.AndroidTTS = {
    speak(){ return ttsMode; }, stop(){}, lastStatus(){ return "pending"; }, warm(){ return "ready"; }
  };
  /* 假 Audio：play→onplaying→onended；src="" 会异步触发 error（真机行为） */
  class FakeAudio {
    constructor(){ this._src=""; this.onerror=null; this.onplaying=null; this.onended=null; this.paused=false; }
    set src(v){ this._src=String(v); if(v===""){ const s=this; setTimeout(()=>{ if(s.onerror) s.onerror(); },0); } }
    get src(){ return this._src; }
    play(){ const s=this; setTimeout(()=>{ if(s.onplaying) s.onplaying(); },0);
            setTimeout(()=>{ if(s.onended) s.onended(); },60); return Promise.resolve(); }
    pause(){ this.paused=true; }
  }
  window.Audio = FakeAudio;

  try {
    /* ① 切词后，150ms 的旧重试链不许再起来 */
    ttsMode = "not_ready";
    speakLoose("take care");            /* 同步排下 150ms 重试 */
    const g0 = speakGen;
    stopSpeech();                       /* 模拟切到下一个词 */
    const g1 = speakGen;
    await wait(400);
    out["①切词后旧重试"] = { 开始:g0, 停止后:g1, 最终:speakGen };
    ok("① stopSpeech 确实让代次+1", g1 === g0 + 1, g0 + "→" + g1);
    ok("① 切词后旧重试不再启动新链", speakGen === g1, g1 + "→" + speakGen);

    /* ② 没切词时，正常重试必须还在（兜底链不能被修坏） */
    ttsMode = "not_ready";
    speakLoose("in the morning");
    const g2 = speakGen;
    await wait(400);
    out["②正常重试"] = { 开始:g2, 最终:speakGen };
    ok("② 没切词时 150ms 重试照常发生", speakGen > g2, g2 + "→" + speakGen);

    /* ③ 退出会话要掐音（真机：speakGen 不变、音频没暂停） */
    window.Audio = KeepAudio;
    let stopN = 0;
    const origStop = window.stopSpeech;
    window.stopSpeech = function(){ stopN++; return origStop.apply(this, arguments); };
    mSessionActive = true;
    try { mhBackAct(); } catch(e) { out["③退出异常"] = String(e); }
    out["③退出会话"] = { stopSpeech次数: stopN };
    ok("③ 退出会话会掐断朗读", stopN >= 1, stopN);
    window.stopSpeech = origStop;

    /* ④ 结算页同样要掐音 */
    stopN = 0;
    const origStop2 = window.stopSpeech;
    window.stopSpeech = function(){ stopN++; return origStop2.apply(this, arguments); };
    try { renderDeckDone(document.getElementById("deckArea") || document.createElement("div"), 1); }
    catch(e) { out["④结算异常"] = String(e); }
    out["④进结算页"] = { stopSpeech次数: stopN };
    ok("④ 进结算页会掐断朗读", stopN >= 1, stopN);
    window.stopSpeech = origStop2;

  } catch(e) { errs.push("异常: " + e.message + " @" + (e.stack||"").split("\n")[1]); }
  finally {
    window.Audio = KeepAudio;
    out["结论"] = errs.length ? ("失败 " + errs.length + " 项：" + errs.join(" / ")) : "全部通过";
    out.ALL_PASS = !errs.length; out.bad = errs;
    return out;
  }
})();
