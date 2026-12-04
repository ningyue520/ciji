(async () => {
  const tap = document.getElementById('tapStart'); if (tap) tap.classList.add('gone');
  document.querySelector('#btnTech').click();
  await new Promise(r => setTimeout(r, 800));
  const anims = document.getAnimations();
  const top = s => { const el = document.querySelector(s); return el ? +el.getBoundingClientRect().top.toFixed(1) : null; };
  const rows = [];
  for (const T of [0, 1400, 1700, 2000, 2300, 2700]) {
    anims.forEach(a => { try { a.pause(); a.currentTime = T; } catch (e) {} });
    await new Promise(r => requestAnimationFrame(r));
    await new Promise(r => requestAnimationFrame(r));
    rows.push({ T, up: top('.hatch.up'), lock: top('.lock-layer'), ear: top('.ear'), earL: top('.ear-layer') });
  }
  window.__R = rows;
  return 'ok';
})()
