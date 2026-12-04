(async () => {
  const svg = document.getElementById('mechSvg');
  const mech = document.getElementById('mech');
  const mb = mech.getBoundingClientRect();
  const S = mb.width / 360;                       // 1 SVG 单位 = ? 屏幕 px
  const U = e => [(e.x - mb.x) / S, (e.right - mb.x) / S];   // 元素的 SVG x 范围
  const V = e => [(e.y - mb.y) / S, (e.bottom - mb.y) / S];  // 元素的 SVG y 范围

  const rods = Array.from(svg.querySelectorAll('rect'))
    .filter(e => e.getAttribute('fill') === 'url(#mtRod)' && e.getAttribute('width') === '14');
  const legs = Array.from(svg.querySelectorAll('rect'))
    .filter(e => e.getAttribute('fill') === 'url(#mtFrame)' && e.getAttribute('width') === '8' && e.getAttribute('height') === '62');
  const slot = Array.from(svg.querySelectorAll('rect')).filter(e => e.getAttribute('height') === '12' && +e.getAttribute('width') > 100)[0];
  const pin = svg.querySelector('circle[cx="180"][cy="214"][r="7"]');
  const earL = document.querySelector('.ear.l');
  const R = e => e.getBoundingClientRect();

  const ans = document.getAnimations();
  ans.forEach(a => a.pause());
  const lines = ['vw=' + innerWidth + '  1单位=' + S.toFixed(3) + '屏幕px' +
    '  槽 ' + U(R(slot))[0].toFixed(1) + '~' + U(R(slot))[1].toFixed(1) + '  偏心销宽=' +
    (U(R(pin))[1] - U(R(pin))[0]).toFixed(1) + '单位'];
  [0, 300, 500, 700, 900, 1060, 1250, 1400, 1600, 2400].forEach(t => {
    ans.forEach(a => { try { a.currentTime = t; } catch (e) {} });
    void mech.offsetHeight;
    const p = U(R(pin)), sl = U(R(slot));
    const tipU = V(R(rods[0]))[1], legB = V(R(legs[0]))[1];
    const earV = V(R(earL));
    lines.push('t=' + t +
      ' 销 ' + p[0].toFixed(1) + '~' + p[1].toFixed(1) +
      ' 槽余量 L=' + (p[0] - sl[0]).toFixed(1) + ' R=' + (sl[1] - p[1]).toFixed(1) +
      (p[0] < sl[0] - .5 || p[1] > sl[1] + .5 ? ' ★出槽★' : ' ok') +
      ' | 销尖=' + tipU.toFixed(1) + ' 座底=' + legB.toFixed(1) +
      ' 销≤座:' + (tipU <= legB ? 'yes' : 'NO') +
      ' | 销尖-壳底262=' + (tipU - 262).toFixed(1) + ' 座底-262=' + (legB - 262).toFixed(1) +
      ' | 耳 ' + earV[0].toFixed(1) + '~' + earV[1].toFixed(1));
  });
  return lines.join('\n');
})()
