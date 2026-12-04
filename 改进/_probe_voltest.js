/* 音效音量链路自检：settings.sfxVol → 总线 gain → 各处音效。
   只改内存，不写存档。 */
(function(){
  try{
    const ctx = audioCtx();
    const bus = sfxBus(ctx);
    const bus2 = sfxBus(ctx);          /* 第二次必须拿同一个，不能重复建 */
    const same = bus === bus2;
    const snap = [];
    [100, 60, 0, 35].forEach(v=>{
      settings.sfxVol = v;
      applySfxVol();
      snap.push(v + "→" + Math.round(bus.gain.value * 1000) / 1000);
    });
    /* 缺字段（老存档）时的兜底 */
    delete settings.sfxVol;
    applySfxVol();
    const fallback = Math.round(bus.gain.value * 1000) / 1000;
    settings.sfxVol = 100;
    applySfxVol();
    return "bus共用=" + same + " 音量=" + snap.join(" ") + " 缺字段兜底=" + fallback
         + " 总线数=" + (typeof _sfxBuses !== "undefined" ? _sfxBuses.length : "?");
  }catch(e){ return "ERR " + e.message; }
})()
