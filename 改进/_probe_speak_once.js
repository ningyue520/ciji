/* 一次点击只念一次（2026-11-12 用户报「点一次念三次，还不是同一个音频」）
   根因：播完为省内存执行 a.src="" 在安卓 WebView 上会再抛一次 error，
        被 a.onerror 当成「这个源加载失败」→ next() → 下一个音源又整词读一遍。
   本探针的期望值来自真机事件流（MuMu 远程求值抓到：本地包 138ms 出声、
        1288ms 被 pause、谷歌 1332ms 出声、2331ms 被 pause、有道 2408ms 出声、
        3809ms 被 pause，最后 ttsSpeak）——不是照着实现写的。
   假 Audio 必须还原真机的两个关键行为：
     ① play() 之后先 onplaying、再 onended；
     ② 把 src 设成 "" 会异步触发 onerror（这一步正是三连读的扳机）。
   跑法：node _shot_eval.js "<主程序.html绝对路径>" 324 740 x.png 1 - - _probe_speak_once.js 5000
*/
(async () => {
  const out = {}, errs = [];
  const ok = (name, cond, extra) => { if (!cond) errs.push(name + (extra === undefined ? "" : " → " + extra)); };
  const wait = ms => new Promise(r => setTimeout(r, ms));

  let playN = 0, ttsCalls = 0, urls = [], audioMode = "ok";
  const KeepAudio = window.Audio;
  window.AndroidBridge = { audioFileUrl: () => "file:///android_asset/audio_us/historic_us.mp3" };
  window.AndroidTTS = {
    speak(){ ttsCalls++; return "ok"; },
    stop(){}, lastStatus(){ return "playing"; }, warm(){ return "ready"; }
  };
  class FakeAudio {
    constructor(){ this._src=""; this.onerror=null; this.onplaying=null; this.onended=null; this.paused=false; }
    set src(v){
      this._src = String(v);
      if (v) urls.push(String(v));
      /* 真机：播完把 src 清空会抛 error / abort */
      if (v === "") { const self=this; setTimeout(()=>{ if(self.onerror) self.onerror(); }, 0); }
    }
    get src(){ return this._src; }
    play(){
      playN++;
      const self=this;
      if (audioMode === "dead") return new Promise(()=>{});
      setTimeout(()=>{ if(self.onplaying) self.onplaying(); }, 0);
      setTimeout(()=>{ if(self.onended) self.onended(); }, 60);
      return Promise.resolve();
    }
    pause(){ this.paused=true; }
  }
  window.Audio = FakeAudio;
  const reset = () => { playN=0; ttsCalls=0; urls=[]; audioMode="ok"; };

  try {
    /* ① 正常单词：本地包播完就收工，不得再碰后面两个源，也不得兜底系统 TTS */
    reset();
    speakReal("historic");
    await wait(400);
    out["①正常一词"] = { 播放次数: playN, 音源: urls.slice(), TTS次数: ttsCalls };
    ok("① 一次点击只播 1 个音频", playN === 1, playN);
    ok("① 只用了第一个源（本地包）", urls.length === 1 && /audio_us/.test(urls[0]), urls.join(" | "));
    ok("① 没有兜底到系统 TTS", ttsCalls === 0, ttsCalls);

    /* ② 连点两个词（切词）：每次都只念一次，且第二次仍能正常出声
          ——防止把 done 写成跨会话的全局锁 */
    reset();
    speakReal("historic");
    await wait(150);
    speakReal("clinical");
    await wait(400);
    out["②连点两词"] = { 播放次数: playN, 音源: urls.slice(), TTS次数: ttsCalls };
    ok("② 两次点击共播 2 次", playN === 2, playN);
    ok("② 第二次没有再兜底 TTS", ttsCalls === 0, ttsCalls);

    /* ③ 真失败仍要能换源：第一个源死掉（永不 onplaying），超时后应切到下一个源，
          兜底链不能被这次修复改坏。用短 srcMs 加速。 */
    reset();
    audioMode = "dead";
    const deadUrls = [()=>"http://stub/a.mp3", ()=>"http://stub/b.mp3"];
    speakSources("zzz", deadUrls, null, {srcMs: 80});
    await wait(300);
    out["③死源换源"] = { 尝试音源: urls.slice(), TTS次数: ttsCalls };
    ok("③ 死源仍会切到下一个源", urls.length >= 2, urls.join(" | "));

    /* ④ 短语链同样受益：在线整句 mp3 播完，不再额外兜底一次系统 TTS */
    reset();
    window.AndroidBridge.audioFileUrl = () => null;   /* 含空格文本本来就不查本地包 */
    speakSources("take care of", [()=>"https://fanyi.baidu.com/gettts?text=take%20care%20of."], ()=>{}, {srcMs: 900});
    await wait(400);
    out["④整句"] = { 播放次数: playN, TTS次数: ttsCalls };
    ok("④ 整句 mp3 播完只播 1 次", playN === 1, playN);
    ok("④ 整句播完不再兜底 TTS", ttsCalls === 0, ttsCalls);

  } catch(e) { errs.push("异常: " + e.message + " @" + (e.stack||"").split("\n")[1]); }
  finally {
    window.Audio = KeepAudio;
    out["结论"] = errs.length ? ("失败 " + errs.length + " 项：" + errs.join(" / ")) : "全部通过";
    out.ALL_PASS = !errs.length; out.bad = errs;
    return out;   /* _shot_eval.js 靠 awaitPromise 取返回值，不是读 console */
  }
})();
