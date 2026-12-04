/* 临时统计：给「易错优先」和「多义项高亮」定规则用的数据画像。
   不改任何状态，只读 words / sensesOf / freq。 */
(()=>{
  const out={};
  try{
    const live=words.filter(w=>!w.archived);
    out.总词数=live.length;

    /* ① freq（词频排名）分布 */
    const fr=live.map(w=>w.freq).filter(x=>typeof x==="number"&&x<9999999).sort((a,b)=>a-b);
    const q=p=>fr[Math.min(fr.length-1,Math.floor(fr.length*p))];
    out.freq={有排名:fr.length, 最小:fr[0], p10:q(.1), p25:q(.25), 中位:q(.5), p75:q(.75), p90:q(.9), 最大:fr[fr.length-1]};

    /* ② 已学词的档位 / 回炉分布（易错信号的可用性） */
    const learned=live.filter(w=>w.learnedAt);
    out.已学={数量:learned.length,
      回炉过:learned.filter(w=>(w.lapseTotal||0)>0).length,
      档位分布:[0,1,2,3,4,5,6,7].map(s=>learned.filter(w=>Math.min(w.stage||0,7)===s).length)};

    /* ③ 每个词的义项条数 */
    const cnt={1:0,2:0,3:0,4:0,"5+":0};
    live.forEach(w=>{ const n=sensesOf(w).length; cnt[n>=5?"5+":n]++; });
    out.义项条数=cnt;

    /* ④ 义项里「；」的段数分布（决定一个词性能标几个橙字） */
    const segs={1:0,2:0,3:0,"4+":0};
    let sample=[];
    live.slice(0,20000).forEach(w=>{
      sensesOf(w).forEach(m=>{
        const n=String(m.def||"").split(/[;；]/).filter(x=>x.trim()).length;
        segs[n>=4?"4+":n]++;
        if(n>=2 && sample.length<8) sample.push(w.word+" | "+m.pos+" | "+m.def);
      });
    });
    out.分号段数=segs;
    out.多段样例=sample;

    /* ⑤ 词长分布（做难度分用） */
    const len=live.map(w=>String(w.word).length).sort((a,b)=>a-b);
    const lq=p=>len[Math.floor(len.length*p)];
    out.词长={中位:lq(.5), p90:lq(.9), 最大:len[len.length-1], 含空格或连字符:live.filter(w=>/[\s-]/.test(w.word)).length};

    /* ⑥ 词性种类数量（每个词里有几个不同词性） */
    const posN={1:0,2:0,"3+":0};
    live.forEach(w=>{ const n=new Set(sensesOf(w).map(m=>String(m.pos||"").split(/[.\s]/)[0])).size; posN[n>=3?"3+":n]++; });
    out.词性数=posN;
  }catch(e){ out.异常=e.message+" @"+(e.stack||"").split("\n")[1]; }
  return out;
})();
