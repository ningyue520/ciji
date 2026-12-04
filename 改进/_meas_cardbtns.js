(async () => {
  const host = document.getElementById('deckArea') || document.body;
  host.innerHTML = '<div class="card" id="probeCard"><div class="btns">' +
    '<div class="btn2 forget" id="pF">↺ 回炉<span class="cnt"></span></div>' +
    '<div class="btn2 next-btn" id="pN">认识 ✓</div></div></div>';
  await new Promise(r => setTimeout(r, 120));
  const f = document.getElementById('pF').getBoundingClientRect();
  const n = document.getElementById('pN').getBoundingClientRect();
  const row = document.getElementById('pF').parentNode.getBoundingClientRect();
  return {
    viewport: [innerWidth, innerHeight],
    row: +row.width.toFixed(1),
    forget: +f.width.toFixed(1),
    next: +n.width.toFixed(1),
    diff: +(f.width - n.width).toFixed(2),
    ratio: +(f.width / n.width).toFixed(3),
    gap: +(n.left - f.right).toFixed(1),
    fits: (row.left + row.width) <= innerWidth
  };
})()
