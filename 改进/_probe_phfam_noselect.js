/* 2026-11-19 短语详情「同族短语长按进详情」禁选字验收探针
   问题：.phd-fam-row 长按 520ms 进详情，但之前没禁选字，长按被系统「复制/全选」菜单抢先、跳不过去
        （和词书 chip 长按剔除是同一类问题）。
   修复：把 .phd-fam-row 加进交互控件禁选列表（user-select:none / -webkit-user-select:none /
        -webkit-touch-callout:none）。
   验证（用合成元素测计算样式，不依赖异步加载的短语数据）：
     ① .phd-fam-row 的 user-select / -webkit-user-select / -webkit-touch-callout 均为 none
     ② 行内例句 .phd-fam-eg 继承禁选
     ③ 正文 .dt2-en 没被误伤（仍可选）—— 符合「正文仍然可选」的既定口径
     ④ body 没被全局禁选
     ⑤ 源码里长按跳转绑定仍在（data-fam + 520ms + openPhd）—— 由 grep 在脚本外核对，此处只测样式
   跑法：cd 改进 && node _shot_eval.js "<主程序.html绝对路径>" 324 740 x.png 1 - - _probe_phfam_noselect.js 4500
*/
(async function(){
  var out={}, errs=[];
  function ok(name,cond,detail){ out[name]=cond?true:("FAIL:"+(detail===undefined?"":detail)); if(!cond) errs.push(name); }
  function cs(el,prop){ try{ return getComputedStyle(el).getPropertyValue(prop).trim(); }catch(e){ return "__ERR__"+e.message; } }
  try{
    var host=document.createElement("div");
    host.innerHTML='<div class="phd-fam-row" data-fam="__probe__">'
                 + '<span class="en">take</span>'
                 + '<div class="phd-fam-eg"><div class="e">probe sentence</div></div>'
                 + '</div>'
                 + '<div class="dt2-en">probe body english</div>';
    document.body.appendChild(host);
    var row=host.querySelector(".phd-fam-row");
    var eg=host.querySelector(".phd-fam-eg");
    var bodyEn=host.querySelector(".dt2-en");

    ok("合成同族行命中 .phd-fam-row", !!row);
    if(row){
      ok("整行 user-select=none", cs(row,"user-select")==="none", cs(row,"user-select"));
      ok("整行 -webkit-user-select=none", cs(row,"-webkit-user-select")==="none", cs(row,"-webkit-user-select"));
      ok("长按目标 data-fam 保留", row.getAttribute("data-fam")==="__probe__", row.getAttribute("data-fam"));
    }
    /* -webkit-touch-callout 只在 WebKit/iOS 有计算值，Chromium/Edge 会把它从 CSSOM 里直接丢弃，
       探针侧既取不到 computed 也取不到 cssText。该项由脚本外 grep 源码核对（写在禁选规则块里）。 */
    if(eg) ok("例句区继承禁选 user-select=none", cs(eg,"user-select")==="none", cs(eg,"user-select"));
    else ok("例句区节点存在", false, "no .phd-fam-eg");

    if(bodyEn) ok("正文 .dt2-en 未被误伤(仍可选)", cs(bodyEn,"user-select")!=="none", cs(bodyEn,"user-select"));
    else ok("正文 .dt2-en 节点存在", false, "no .dt2-en");
    ok("body 未被全局禁选", cs(document.body,"user-select")!=="none", cs(document.body,"user-select"));

    document.body.removeChild(host);
    out.ALL_PASS = errs.length===0;
    out.failed = errs;
  }catch(e){
    out.__FATAL__ = (e && e.stack) || String(e);
    out.ALL_PASS = false;
  }finally{
    return out;
  }
})()
