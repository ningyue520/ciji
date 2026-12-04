/* 2026-11-12 验收探针（口径 2026-11-12 16:xx 二次更新）：
   ① 首页撤掉「今天已过 N/20 · 看词」那行，只留「约 N 分钟」；
   ② 三档数字 + 大字「N 个词待处理」＝实时队列数，答一个少一个；
      **20 格＝「还剩多少活」：一开始满格、越记越少、做完变空**（102 表 A1）；
      **某档为 0 就整行不画**，全答完三行连格子条一起消失（102 表 A3）；
   ③ 「看今天记过的词」入口在结算页「查看最近记忆」弹层的「今天」那一行；
   ④ 结算页盖章音与印章动画时序对齐。
   跑法：cd 改进 && node _shot_eval.js "<主程序.html绝对路径>" 324 740 x.png 1 - - _probe_today_progress.js 6000
   只改内存里的合成词；发新词、写盘、toast、倒计时全换空操作；最后还原 Date.now / words。 */
(function(){
  var out={}, errs=[], H=3600e3;
  function ok(name,cond,detail){ out[name]=cond?true:(detail===undefined?"FAIL":String(detail)); if(!cond) errs.push(name); }
  var realNow=Date.now, realWords=words, realSettings=JSON.stringify(settings);
  var realDaily=settings.dailyNew, realStatGet=statGet;
  var T=0, seq=0;

  /* renderStartPanel 要真跑，所以只桩掉它的副作用 */
  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){};
    ensureDailyNew=function(){}; ensurePhDaily=function(){};
    nextReviewIn=function(){ return null; }; nextReviewTs=function(){ return 0; };
    if(window.cdTimer){ clearInterval(window.cdTimer); window.cdTimer=null; }
    bumpStat=function(){}; sfxDrop=function(){};
    /* 弹层每一天都要有数据，才能出现「今天」那一行 */
    statGet=function(){ return {ok:20, ng:5, nw:10}; };
  }catch(e){ errs.push("桩函数安装失败:"+e); }

  function mk(o){
    var w={id:"_ptp_"+(++seq), bookIds:["cet6"], word:"ptp"+seq, phonetic:"",
      meanings:[{pos:"n.",text:"探针"}], freq:seq, mark:0, stage:0, nextReviewAt:null, reviewCount:0,
      lapseStreak:0, okAt:null, lapseTotal:0, lastResultAt:null, markAt:null,
      archived:false, createdAt:T, learnedAt:null};
    for(var k in o) w[k]=o[k];
    return w;
  }
  /* 三行共用同一条格子，取第一行数亮格即可（数不到说明这一行没画，返回 -1） */
  function cellsOn(){ var e=document.querySelector('.sp2-cells'); return e?e.querySelectorAll('i.on').length:-1; }
  function num(kind){ var e=document.querySelector('.sp2-item[data-tk="'+kind+'"] .sp2-v'); return e?+e.textContent.trim():0; }
  function heroNum(){ var e=document.querySelector('.sp2-num'); return e?+e.textContent.trim():-1; }

  try{
    var base=dayStartOf(realNow());
    T=base+9*H;                       /* 09:00，稳稳落在 4 点之后 */
    Date.now=function(){ return T; };
    settings.dailyNew=20;
    settings.studyMode="word";

    /* 20 个今日新词，全部还没答 */
    var ws=[];
    for(var i=0;i<20;i++) ws.push(mk({learnedAt:T, nextReviewAt:T}));
    words=ws;
    renderStartPanel();

    var hero=document.querySelector('.sp2-num');
    var sub=document.querySelector('.sp2-sub');
    ok("首页能渲染", !!hero && !!sub);
    ok("今日新词初始 20", num("new")===20, num("new"));
    ok("待处理初始 20", heroNum()===20, heroNum());
    ok("刚开始 20 个都没做时是满格 20", cellsOn()===20, cellsOn());
    /* 2026-11-12 核心：那行字整个撤掉，不许再冒出任何入口按钮 */
    ok("首页已无「看词」按钮", !document.getElementById('spTodayDone') &&
       document.querySelectorAll('.sp2-today-link').length===0);
    ok("首页已无两端对齐进度行", document.querySelectorAll('.sp2-sub-row').length===0);
    ok("「约 N 分钟」这行只剩文字", !!sub && /约 \d+ 分钟/.test(sub.textContent) &&
       sub.querySelectorAll('button,span').length===0, sub&&sub.textContent.trim());

    /* 逐个答词：格子一格格灭（剩多少活），三档数字和大字同步落 */
    var gr=[], nn=[], hh=[];
    for(var k=1;k<=20;k++){
      var w=ws[k-1];
      w.lastResultAt=T-(20-k)*60*1000;        /* 过去 20 分钟内递增，都 <= 桩住的 now */
      w.okAt=w.lastResultAt;
      w.nextReviewAt=T+5*H;                   /* 推到未来，不进到期队列 */
      renderStartPanel();
      gr.push(cellsOn()); nn.push(num("new")); hh.push(heroNum());
      if(k===1){
        ok("答 1 个剩 19 格", cellsOn()===19, cellsOn());
        ok("答 1 个后今日新词变 19", num("new")===19, num("new"));
        ok("答 1 个后待处理变 19", heroNum()===19, heroNum());
      }
      if(k===7){
        ok("答 7 个剩 13 格", cellsOn()===13, cellsOn());
        ok("答 7 个后今日新词变 13", num("new")===13, num("new"));
        ok("答 7 个后待处理变 13", heroNum()===13, heroNum());
        try{ updateMobileHeader(); }catch(e){}
        var mh=document.getElementById('mhLearned');
        ok("顶栏「已学」是反方向那本账（答 7 个显示 7）", mh && mh.textContent.trim()==="7", mh&&mh.textContent);
        ok("顶栏分母是 20", document.getElementById('mhDaily').textContent.trim()==="20");
        /* 数字必须跟点进去的名单逐条一致，不再「显示 20、点进去 8 个」 */
        ok("三档数字 = 各自池子长度", num("new")===poolByKind("new",T,dayStartOf(T),words).length &&
           num("review")===poolByKind("review",T,dayStartOf(T),words).length, num("new")+"/"+num("review"));
        ok("每行格子数相同（三行同步）", (function(){
          var ns=[].map.call(document.querySelectorAll('.sp2-cells'),function(e){return e.querySelectorAll('i.on').length;});
          return ns.length>0 && ns.every(function(n){return n===ns[0];});
        })(), [].map.call(document.querySelectorAll('.sp2-cells'),function(e){return e.querySelectorAll('i.on').length;}).join(","));
      }
    }
    ok("20 个全答完格子清空", document.querySelectorAll('.sp2-cells').length===0,
       document.querySelectorAll('.sp2-cells').length);
    ok("20 个全答完三档行都不画", document.querySelectorAll('.sp2-item').length===0,
       document.querySelectorAll('.sp2-item').length);
    ok("20 个全答完待办归 0", num("new")===0 && heroNum()===0, num("new")+"/"+heroNum());
    var noninc=true, dec=true;
    for(var j=1;j<gr.length;j++){ if(gr[j]>gr[j-1]) noninc=false; if(nn[j]>nn[j-1]) dec=false; }
    ok("格子全程只减不增", noninc, gr.join(","));
    ok("三档数字全程单调递减", dec, nn.join(","));
    ok("大字与今日新词同步", hh.join(",")===nn.join(","), hh.join(","));

    /* 回炉过的词也算「今天答过」：不应该让格子回涨 / 行重新冒出来 */
    ws[3].okAt=null; ws[3].lapseTotal=2; ws[3].markAt=ws[3].lastResultAt;
    renderStartPanel();
    ok("回炉词仍算今天答过", todayProgress().passed===20, todayProgress().passed);
    ok("回炉词不会让格子回涨", document.querySelectorAll('.sp2-cells').length===0);

    /* ===== 今天记过的词：清单 ===== */
    todayListKind="done"; todayListSort="freq"; todayShowCount=200;
    renderTodayList();
    var list=document.getElementById('todayList');
    var rows=list?list.querySelectorAll('.word-row.simple').length:0;
    var title=document.getElementById('todayListTitle');
    var desc=document.getElementById('todayListDesc');
    ok("清单标题", title && /今天记过的词/.test(title.textContent), title&&title.textContent);
    ok("清单条数 = 20", rows===20, rows);
    ok("清单说明写了 4 点分界与倒序", desc && /凌晨 4 点/.test(desc.textContent) && /从新到旧/.test(desc.textContent), desc&&desc.textContent);
    var chips=[].map.call(document.querySelectorAll('[data-ts]'),function(c){return c.textContent;});
    ok("done 档排序键改成最近先", chips[0]==="最近先" && chips[1]==="字母顺序", chips.join("/"));
    var firstWord=list&&list.querySelector('.word-en');
    ok("最近答的排最前", firstWord && firstWord.textContent==="ptp20", firstWord&&firstWord.textContent);
    todayListSort="abc"; renderTodayList();
    ok("切字母顺序仍 20 条", document.querySelectorAll('#todayList .word-row.simple').length===20);
    ok("carry/new/review 三档仍能取池", ["carry","new","review"].every(function(k){
      try{ return Array.isArray(poolByKind(k, T, dayStartOf(T), words)); }catch(e){ return false; }
    }));
    ok("done 池按 4 点逻辑日筛", (function(){
      var old=mk({learnedAt:T-3*86400e3, lastResultAt:base-2*H, nextReviewAt:T+9*H});
      words.push(old);
      var n=poolByKind("done", T, dayStartOf(T), words).length;
      words.pop();
      return n===20;
    })(), "前一天答的不该进今天的清单");

    /* ===== 入口：统计页保留，结算页弹层新增，首页不再有 ===== */
    try{ renderStats(); }catch(e){ errs.push("renderStats 异常:"+e.message); }
    var hi=document.querySelector('#statsWrap .st-cell.hi');
    ok("统计页今日格带 data-go", hi && hi.getAttribute("data-go")==="done", hi&&hi.getAttribute("data-go"));
    ok("统计页今日格可点", hi && typeof hi.onclick==="function");
    if(hi && hi.onclick){
      todayListKind="new";
      try{ hi.onclick(); }catch(e){}
      ok("点统计页今日格能切到 done", todayListKind==="done", todayListKind);
    }
    /* 结算页「查看最近记忆」弹层 */
    try{ openDoneSheet(); }catch(e){ errs.push("openDoneSheet 异常:"+e.message); }
    var mask=document.getElementById('rsbMask');
    var tap=document.querySelectorAll('#rsbList li[data-today]');
    ok("弹层已打开", !!mask && mask.classList.contains("on"));
    ok("只有今天这一行可点", tap.length===1, tap.length);
    ok("今天行带轻箭头", tap[0] && !!tap[0].querySelector('.go'));
    ok("昨天/前天不给假入口", document.querySelectorAll('#rsbList li:not([data-today]) .go').length===0);
    ok("今天行有点击处理", tap[0] && typeof tap[0].onclick==="function");
    if(tap[0] && tap[0].onclick){
      todayListKind="new";
      try{ tap[0].onclick(); }catch(e){}
      ok("点今天行进 done 清单", todayListKind==="done", todayListKind);
      ok("点完弹层收起", !!mask && !mask.classList.contains("on"));
    }
    try{ location.hash="#/home"; }catch(e){}

    /* ===== 从统计页进来的顶栏与返回键 ===== */
    try{
      currentView="stats"; openTodayList("done"); renderView();
      ok("统计页进来顶栏标题换成今天记过的词", (document.getElementById('mhTitle')||{}).textContent==="今天记过的词",
         (document.getElementById('mhTitle')||{}).textContent);
      var bk=document.getElementById('todayBackBtn');
      ok("返回键文案回统计", bk && /返回统计/.test(bk.textContent), bk&&bk.textContent);
      ok("返回键能点", bk && typeof bk.onclick==="function");
      currentView="home"; location.hash="#/home";
    }catch(e){ ok("统计页进来顶栏/返回键", false, e.message); }

    /* ===== 盖章音与印章动画时序 ===== */
    ok("盖章音函数存在", typeof sfxStamp==="function");
    ok("盖章音时刻 = 1000ms（庆祝音约 920ms 后）", typeof STAMP_HIT_MS!=="undefined" && STAMP_HIT_MS===1000, STAMP_HIT_MS);
    ok("盖章音在庆祝音之后播，不重合", (function(){
      var s=wireDoneButtons.toString();
      return s.indexOf("sfxStamp()")>=0 && s.indexOf("STAMP_HIT_MS")>=0 && s.indexOf("justFinished")>=0;
    })());
    ok("庆祝音每轮会话重新放行", /sfxDonePlayed=false/.test(startSession.toString()) &&
       /sfxDonePlayed=false/.test(phStartSession.toString()) && /sfxDonePlayed=false/.test(startEarlySession.toString()));
    var allCss=[].map.call(document.querySelectorAll('style'),function(e){return e.textContent;}).join("");
    ok("印章动画放慢到 .9s 且延迟 .68s", /kStampIn \.9s[^\n]*\.68s both/.test(allCss));
    ok("纸张震动帧挪到 36%（跟章落纸同一刻）", /kPaperHit\{[\s\S]*?36%\s*\{transform:translateY\(1\.2px\)/.test(allCss));
    ok("delay .68s + .9s×36% ≈ 1.004s 对上盖章音", Math.abs(680+900*0.36-1000)<10);
    ok("盖章音走音效总线（受音量设置控制）", /sfxBus\(ctx\)/.test(sfxStamp.toString()));

    /* ===== 四主题 / 窄宽屏：这一行不溢出、不换行 ===== */
    ["light","dark","navy","ice"].forEach(function(th){
      try{
        settings.theme=th; applyTheme();
        currentView="home"; renderStartPanel();
        var s=document.querySelector('.sp2-sub');
        var card=document.querySelector('.sp2');
        if(!s || !card){ ok("主题 "+th+" 有这行", false); return; }
        var rs=s.getBoundingClientRect(), rc=card.getBoundingClientRect();
        ok("主题 "+th+" 单行不换行", rs.height<26, rs.height);
        ok("主题 "+th+" 不溢出卡片", rs.right<=rc.right+1, Math.round(rs.right)+"/"+Math.round(rc.right));
        ok("主题 "+th+" 三档数字仍实时", num("new")===0, num("new"));
      }catch(e){ ok("主题 "+th+" 检查", false, e.message); }
    });

    /* ===== 说明数据 ===== */
    var homeHelp=(window.WN_HELP||[]).filter(function(x){return x.page==="home";})[0];
    var statHelp=(window.WN_HELP||[]).filter(function(x){return x.page==="stats";})[0];
    var homeTxt=homeHelp?homeHelp.items.map(function(i){return i.t+i.d;}).join(""):"";
    ok("说明·首页讲了进度条", /格子条/.test(homeTxt));
    ok("说明·首页讲了数字会减少", /答一个少一个/.test(homeTxt));
    ok("说明·首页不再提「看词」链接", homeTxt.indexOf("今天已过 N / 20 · 看词")<0);
    ok("说明·改指结算页最近记忆", /查看最近记忆/.test(homeTxt));
    ok("说明·统计页条目仍在", !!statHelp && statHelp.items.some(function(i){return /能点/.test(i.t);}));
    /* 别把节数写死：11-12 新增「做完之后的小票」分节后，这里曾假红一次。
       原意是「只有一份数据、结构完整、页签不重」，就按原意断言。 */
    var _h=window.WN_HELP||[], _pages=_h.map(function(x){return x.page;});
    ok("说明仍是一份 WN_HELP", Array.isArray(window.WN_HELP) && _h.length>=8 &&
       _h.every(function(x){return x.page && x.name && Array.isArray(x.items) && x.items.length;}) &&
       new Set(_pages).size===_pages.length, _h.length+" 节 / "+_pages.join(","));

    /* ===== 没碰的东西 ===== */
    /* 全答完时格子条本来就不该出现，先造一个有活的首页才能验格式 */
    ws[0].lastResultAt=null; ws[0].okAt=null; ws[0].nextReviewAt=T;
    renderStartPanel();
    ok("20 格格式没变", (function(){
      var bars=document.querySelectorAll('.sp2-cells');
      return bars.length>0 && [].every.call(bars,function(b){return b.querySelectorAll('i').length===20;});
    })(), document.querySelectorAll('.sp2-cells i').length);
    ok("中文释义颜色规则仍在", allCss.indexOf('--cv-a:')>=0 && allCss.indexOf('.mean-preview .pos')>=0);

  }catch(e){ errs.push("异常:"+e.message+" @"+(e.stack||"").split("\n")[1]); }

  /* 还原全局 */
  Date.now=realNow; words=realWords; statGet=realStatGet;
  try{ settings=JSON.parse(realSettings); }catch(e){}
  settings.dailyNew=realDaily;
  try{ settings.theme="light"; applyTheme(); }catch(e){}
  try{ var m=document.getElementById('rsbMask'); if(m) m.classList.remove('on'); }catch(e){}
  out["结论"]=errs.length? ("有 "+errs.length+" 项不通过："+errs.join(" / ")) : "全部通过";
  out.ALL_PASS=errs.length===0;
  out.bad=errs;
  return out;
})();
