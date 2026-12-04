(async () => {
  const svg = document.getElementById('mechSvg');
  const bb = el => { const b = el.getBBox(); return [+b.x.toFixed(1), +b.y.toFixed(1), +(b.x + b.width).toFixed(1), +(b.y + b.height).toFixed(1)]; };
  const out = {};
  /* 顶层子元素逐个报：能看清顺序 */
  out.children = [...svg.children].map((el, i) => ({ i, tag: el.tagName, cls: el.getAttribute('class') || '', bbox: bb(el) }));
  const yoke = svg.querySelector('.yoke');
  out.yoke = yoke ? bb(yoke) : null;
  out.yokeKids = yoke ? [...yoke.children].map((el, i) => ({ i, tag: el.tagName, bbox: bb(el) })) : [];
  const g = svg.querySelector('.guides');
  out.guides = g ? bb(g) : null;
  out.guideKids = g ? [...g.children].map((el, i) => ({ i, tag: el.tagName, bbox: bb(el) })) : [];
  const t = [...svg.querySelectorAll('text')].map(el => ({ txt: el.textContent, bbox: bb(el) }));
  out.text = t;
  out.ring = [...svg.querySelectorAll('circle')].filter(c => +c.getAttribute('r') >= 60).map(c => ({ r: c.getAttribute('r'), bbox: bb(c) }));
  /* 屏幕上：门缝、齿条、锁耳 */
  const r = el => { if (!el) return null; const b = el.getBoundingClientRect(); return [+b.x.toFixed(1), +b.y.toFixed(1), +b.width.toFixed(1), +b.height.toFixed(1)]; };
  out.screen = {
    viewport: [innerWidth, innerHeight],
    groove: r(document.querySelector('.groove')),
    teethUp: r(document.querySelector('.hatch.up .teeth')),
    teethDown: r(document.querySelector('.hatch.down .teeth')),
    ears: [...document.querySelectorAll('.ear')].map(r),
    mech: r(document.getElementById('mech')),
    hatches: ['.hatch.up', '.hatch.down'].map(s => r(document.querySelector(s)))
  };
  return out;
})()
