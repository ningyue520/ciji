/* 核对探针报错是否来自「当前时刻在凌晨」这一前提，而非实现错误。 */
(function(){
  var now=Date.now(), D=86400e3, t0=todayStart();
  function at(h,m){ var d=new Date(); d.setHours(h,m||0,0,0); return d.getTime(); }
  function f(ts){ var d=new Date(ts); return (d.getMonth()+1)+'-'+d.getDate()+' '+String(d.getHours()).padStart(2,'0')+':00'; }
  var a2=dayStartOf(at(2)), a5=dayStartOf(at(5)+D), nine=at(9);
  return JSON.stringify({
    此刻:f(now),
    todayStart:f(t0),
    "今天2点的归属":f(a2),
    "明天5点的归属":f(a5),
    "凌晨2点应归到前一天":a2===t0-D,
    "凌晨2点其实归到今天(因现在就是凌晨)":a2===t0,
    "明天5点应归到次日":a5===t0+D,
    "探针期望的次日":f(t0+D),
    "首日序号":Math.round((dayStartOf(nine)-t0)/D),
    "stage3落点":f(nextAtFor(3,nine)),
    "stage3相对首日天数":Math.round((dayStartOf(nextAtFor(3,nine))-t0)/D)
  });
})();
