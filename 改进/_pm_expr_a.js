(function(){
  try{ var sp=document.getElementById("wnSplash"); if(sp) sp.style.display="none"; }catch(e){}
  try{ var tc=document.getElementById("scrTech"); if(tc) tc.style.display="none"; }catch(e){}
  try{ settings.theme="light"; applyTheme(); }catch(e){}
  /* 网页预览里没有原生桥，这里造一份和 MainActivity.permissionAudit() 同格式的数据 */
  window.AndroidBridge = window.AndroidBridge || {};
  window.AndroidBridge.permissionAudit = function(){
    return JSON.stringify({items:[
      {k:"notif",  n:"通知权限",   s:0,  d:"系统不让发通知，提醒设了也看不见"},
      {k:"chan",   n:"提醒通道",   s:0,  d:"通道被调成静音，通知会被系统丢掉"},
      {k:"battery",n:"电池不优化", s:0,  d:"省电策略会清后台，到点唤不醒 App"},
      {k:"auto",   n:"允许自启动", s:-1, d:"重启后要重挂闹钟，不少手机默认禁止"},
      {k:"bg",     n:"允许后台运行", s:-1, d:"长期不开会被冻结，到点就不响"}
    ], brand:"OPPO", sdk:34});
  };
  var a = permAuditRaw();
  if(!a) return "audit null";
  openPermSheet(a, null);
  return "ok items="+a.items.length;
})()
