(async () => {
  const g = document.querySelector('.glowRing');
  const sun = document.querySelector('.sun');
  const ans = document.getAnimations();
  ans.forEach(a => a.pause());
  const out = [];
  [0,150,300,500,700,900,1100,1300].forEach(t => {
    ans.forEach(a => { try { a.currentTime = t; } catch(e){} });
    out.push('t=' + t + ' 蓝光环opacity=' + getComputedStyle(g).opacity +
      ' 太阳轮tf=' + (getComputedStyle(sun).transform || '').slice(0,28));
  });
  return out.join('\n');
})()
