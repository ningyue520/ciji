/* 9 档 UI 跟随检查：档位点 9 格、设置页间隔 8 段、记忆阶梯 9 级、详情页等级文案 */
(function(){
  var out={}, errs=[];
  function ok(n,c,d){ out[n]=c?true:(d===undefined?"FAIL":String(d)); if(!c) errs.push(n); }
  try{
    var w={id:"_ui_probe", word:"probe", phonetic:"", meanings:[{pos:"n.",text:"探针"}],
      stage:7, lastResultAt:Date.now()-1000, nextReviewAt:Date.now()+1000, reviewCount:3,
      learnedAt:Date.now()-86400e3*90, archived:false, mark:0};
    var html=cardHtml(w);
    var dots=(html.match(/class="dot/g)||[]).length;
    ok("卡片档位点 = 9 格", dots===9, dots);
    ok("卡片轮次文案 = 第9关 · 轮次9/9（L8）", /第9关 · 轮次9\/9/.test(html), (html.match(/第\d+关 · 轮次[^<]*/)||[""])[0]);

    var w0={id:"_ui_probe0", word:"probe0", meanings:[{pos:"",text:"x"}], stage:0, lastResultAt:null, learnedAt:Date.now(), reviewCount:0, archived:false};
    ok("新词卡片第1关", /第1关 · 轮次1\/9/.test(cardHtml(w0)));

    /* 9 格档位条的逐格色阶：末段（第7/8/9格）必须同为红色，不能退回第1格的浅金。
       老版 CSS 只写到 nth-child(7)，第8/9格点亮时颜色会跳回去。 */
    var cbox=document.createElement("div"); cbox.className="card";
    cbox.innerHTML=cardHtml(w); document.body.appendChild(cbox);
    try{
      var ds=cbox.querySelectorAll(".track-box .dot"), bgs=[];
      for(var di=0;di<ds.length;di++) bgs.push(getComputedStyle(ds[di]).backgroundImage);
      ok("9 格末段色阶：第7/8/9格同色", ds.length===9 && bgs[6]===bgs[7] && bgs[7]===bgs[8],
         ds.length+" / "+bgs[6]+" | "+bgs[8]);
      ok("9 格末段色阶：末段≠首格", ds.length===9 && bgs[8]!==bgs[0], bgs[8]);
    }finally{ cbox.remove(); }

    ok("间隔表 8 段（9 级之间的 8 段）", INTERVALS.length===8 && INTERVAL_NAMES.length===8, INTERVALS.length+"/"+INTERVAL_NAMES.length);
    ok("间隔表首项=1小时", INTERVAL_NAMES[0]==="1小时", INTERVAL_NAMES[0]);
    ok("间隔表末项=60天", INTERVAL_NAMES[7]==="60天", INTERVAL_NAMES[7]);

    ok("记忆阶梯 9 级", statLadder().length===9, statLadder().length);
    ok("等级 L8 的映射", levelOf({stage:7,lastResultAt:1})===8);
    ok("等级 L0 的映射", levelOf({stage:0,lastResultAt:null})===0);

    /* 执行队列与点进去的名单同源（结构性一致）。
       注意：首页三档「数字」从 2026-11-08 复核起是另一套统计口径，见 _probe_9audit.js 的 C 组。 */
    var g=sessionGroups(Date.now(),todayStart()).g;
    var sum=g.r1.length+g.seg1.length+g.r5.length+g.seg2.length+g.seg3.length;
    var pk=poolByKind("review",Date.now(),todayStart()).length;
    ok("到期复习：执行队列 = 点进去的名单", sum===pk, sum+"/"+pk);

    /* 设置页间隔行渲染（借一个临时容器） */
    var box=document.createElement("div"); box.id="intervalRows"; document.body.appendChild(box);
    try{
      renderIntervalRows();
      var rows=box.querySelectorAll(".iv-num").length;
      var labels=[].map.call(box.querySelectorAll("span"),function(s){return s.textContent;});
      ok("设置页间隔 8 行", rows===8, rows);
      ok("首行 L0 → L1", labels.indexOf("L0 → L1")>=0, labels.join("|"));
      ok("末行 L7 → L8（循环）", labels.indexOf("L7 → L8（循环）")>=0, labels.join("|"));
    }finally{ box.remove(); }
  }catch(e){ out["异常"]=String(e&&e.stack||e); errs.push("异常"); }
  out["结论"]=errs.length? ("有 "+errs.length+" 项不通过："+errs.join(" / ")) : "全部通过";
  return out;
})();
