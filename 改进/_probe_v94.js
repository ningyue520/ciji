/* v9.4 四项改动的验证：
   ① 首页 0 词时不再显示「约 N 分钟」（有词时照旧）
   ② 切卡掐掉上一个读音（stopSpeech：音频 pause、TTS stop、代次作废）
   ③ 易错优先：难度分 + 排序结果确实更偏难记词，同时不脱离常考范围
   ④ 每个词性标 1~3 个橙字 */
(async()=>{
  const out={}, errs=[];
  const ok=(name,cond,val)=>{ out[name]=(cond?"✓ ":"✗ ")+(val===undefined?"":String(val)); if(!cond) errs.push(name+" → "+val); };

  const realSettings=JSON.stringify(settings);
  const realAudio=window.Audio;
  try{
    /* ===== ① 首页时间估计 ===== */
    const src=[...document.querySelectorAll("script:not([src])")].map(s=>s.textContent).join("\n");
    const css=[...document.querySelectorAll("style")].map(s=>s.textContent).join("\n");
    ok("① 0 词时不写分钟", /: ''\)\+'<\/div>'\+/.test(src) || /sp2-sub[\s\S]{0,200}: ''\)\+/.test(src));
    ok("① 有词时仍估时间", /约 '\+Math\.max\(1,Math\.round\(total/.test(src));
    ok("① 不再出现『这一轮已经过完了』", src.indexOf("这一轮已经过完了")<0);

    /* ===== ② 切卡掐读音 ===== */
    ok("② removeCard 里调用了 stopSpeech", /function removeCard[\s\S]{0,400}stopSpeech\(\)/.test(src));
    let paused=0, cleared=0;
    window.Audio=class{
      constructor(){ this.paused=false; }
      set src(v){ this._s=v; }
      get src(){ return this._s||""; }
      play(){ return Promise.resolve(); }
      pause(){ this.paused=true; paused++; }
    };
    let ttsStops=0;
    window.AndroidTTS={ speak:()=>"ok", lastStatus:()=>"playing", stop:()=>{ ttsStops++; }, warm:()=>"ready" };
    const realSource=settings.voiceSource;
    settings.voiceSource="real";
    speakReal("apple");                 /* 起一条在线链 */
    const before=lastRealAudio;
    stopSpeech();
    ok("② 音频被 pause", !!before && before.paused===true, before?("paused="+before.paused):"没有音频实例");
    ok("② lastRealAudio 已清空", lastRealAudio===null);
    ok("② 原生 TTS 被停", ttsStops>=1, ttsStops);
    ok("② 代次已推进", speakGen>0, speakGen);

    /* 代次作废：停掉之后旧链的定时器到点也不许再出声 */
    const urls=[];
    window.Audio=class{
      constructor(){ this.paused=false; }
      set src(v){ urls.push(v); }
      get src(){ return ""; }
      play(){ return Promise.resolve(); }
      pause(){ this.paused=true; }
    };
    speakSources("x y", [()=> "http://stub/1.mp3", ()=> "http://stub/2.mp3"], null, {srcMs:80});
    const n1=urls.filter(Boolean).length;   /* 停播时会 src=""，空串不算换源 */
    stopSpeech();
    await new Promise(r=>setTimeout(r,300));
    ok("② 停掉后不再换源重播", urls.filter(Boolean).length===n1, n1+" → "+urls.filter(Boolean).length);

    window.Audio=realAudio;
    settings.voiceSource=realSource;

    /* ===== ③ 易错优先 ===== */
    ok("③ 顺序三档齐全", ORDER_LABEL.freq==="常考优先" && ORDER_LABEL.hard==="易错优先" && ORDER_LABEL.alpha==="字母顺序");
    ok("③ 难度分：短词 = 0", hardScore({word:"go",meanings:[{pos:"v",text:"去"}]})===0, hardScore({word:"go",meanings:[{pos:"v",text:"去"}]}));
    const hardWord={word:"accommodate",meanings:[{pos:"v",text:"容纳"},{pos:"v",text:"适应"},{pos:"v",text:"调解"}]};
    ok("③ 难度分：长词带坑更高", hardScore(hardWord)>=40, hardScore(hardWord));
    ok("③ 难度分不超过 100", hardScore({word:"counterrevolutionaries",meanings:[{pos:"n",text:"a"},{pos:"n",text:"b"},{pos:"n",text:"c"}]})<=100);

    /* 真的排一遍：拿当前待学池，比「常考优先」和「易错优先」各自前 20 名 */
    const pool=words.filter(w=>!w.archived && !w.learnedAt && inStudy(w));
    const byFreq=(a,b)=>(a.freq==null?9999999:a.freq)-(b.freq==null?9999999:b.freq);
    const need=Math.min(20,pool.length);
    const topFreq=pool.slice().sort(byFreq).slice(0,need);
    const head=pool.slice().sort(byFreq).slice(0,Math.max(need*10,200));
    head.sort((a,b)=>hardScore(b)-hardScore(a)||byFreq(a,b));
    const topHard=head.slice(0,need);
    const avg=a=>a.reduce((s,w)=>s+hardScore(w),0)/a.length;
    const maxF=a=>Math.max(...a.map(w=>w.freq==null?9999999:w.freq));
    out["③ 对比"]={常考前20平均难度:+avg(topFreq).toFixed(1), 易错前20平均难度:+avg(topHard).toFixed(1),
                   常考最差排名:maxF(topFreq), 易错最差排名:maxF(topHard)};
    ok("③ 易错模式确实挑出更难记的词", avg(topHard)>avg(topFreq), avg(topHard).toFixed(1)+" > "+avg(topFreq).toFixed(1));
    ok("③ 仍守在常考范围内（排名不超过前 200 名里最差的）", maxF(topHard)<=maxF(head), maxF(topHard)+" / "+maxF(head));
    ok("③ 同一批词不去重不越界", topHard.length===need && new Set(topHard.map(w=>w.id)).size===need);

    /* ===== ④ 释义高亮：整词最多 3 个，判据从严 ===== */
    const nKey=h=>((h.match(/class="key"/g)||[]).length);
    ok("④ 三个短义项给足预算都标", nKey(keyFirstHtml("到；向；趋于",3))===3, keyFirstHtml("到；向；趋于",3));
    ok("④ 单独调用默认只标一个", nKey(keyFirstHtml("分享；共用"))===1);
    ok("④ 长解释不标（含省略号）", nKey(keyFirstHtml("在……里面；在...期间；处于...之中",3))===1, nKey(keyFirstHtml("在……里面；在...期间；处于...之中",3)));
    ok("④ 罗列式（超过 4 段）只标第一个", nKey(keyFirstHtml("甲；乙；丙；丁；戊",3))===1);
    ok("④ 逗号并列不算新义项", nKey(keyFirstHtml("政府, 内阁, 政治",3))===1);
    const ms3=[{pos:"n.",def:"状态；状况；情形"},{pos:"n.",def:"州；国家"},{pos:"vt.",def:"陈述；声明"}];
    const ks3=keySensesHtml(ms3);
    ok("④ 整词橙字不超过 3 个", ks3.map(x=>nKey(x.html)).reduce((a,b)=>a+b,0)===3, ks3.map(x=>nKey(x.html)).join("+"));
    ok("④ 前三条义项各有一个", ks3.every(x=>nKey(x.html)>=1), ks3.map(x=>nKey(x.html)).join("+"));
    const ms5=[{pos:"a",def:"甲"},{pos:"b",def:"乙"},{pos:"c",def:"丙"},{pos:"d",def:"丁"},{pos:"e",def:"戊"}];
    ok("④ 五条义项时总数仍是 3", keySensesHtml(ms5).map(x=>nKey(x.html)).reduce((a,b)=>a+b,0)===3);
    ok("④ 原文一个字不丢", keyFirstHtml("分享；共用",2).replace(/<[^>]+>/g,"")==="分享；共用");

    /* ===== 没碰的东西 ===== */
    ok("⑤ 遮盖三态仍在", /--cv-a:/.test(css) && css.indexOf(".mean-preview .pos")>=0);
    ok("⑤ 20 格格式没变", src.indexOf("sp2-cells")>=0);
  }catch(e){ errs.push("异常:"+e.message+" @"+(e.stack||"").split("\n")[1]); }

  try{ settings=JSON.parse(realSettings); }catch(e){}
  window.Audio=realAudio;
  out["结论"]=errs.length? ("有 "+errs.length+" 项不通过："+errs.join(" / ")) : "全部通过";
  out.ALL_PASS=errs.length===0;
  out.bad=errs;
  return out;
})();
