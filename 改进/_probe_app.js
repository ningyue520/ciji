(function(){
  function g(s){ var e=document.querySelector(s); if(!e) return null; var r=e.getBoundingClientRect(); return {x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height),txt:(e.textContent||'').replace(/[\n\r\t ]+/g,' ').slice(0,40)}; }
  return JSON.stringify({
    hash: location.hash,
    theme: (typeof settings!=='undefined')?settings.theme:'?',
    bodyCls: document.body.className,
    vw: innerWidth, vh: innerHeight,
    splashDisp: (document.getElementById('wnsp')||{}).style ? document.getElementById('wnsp').style.display : 'none',
    bodyBg: getComputedStyle(document.body).backgroundColor,
    num: g('.sp2-num'),
    rows: [...document.querySelectorAll('.sp2-item')].map(e=>e.textContent.replace(/\s+/g,' ').trim()),
    cells: document.querySelectorAll('.sp2-cells i').length,
    deco: g('.hf-deco'),
    foot: g('.home-foot'),
    quote: g('.hf-quote'),
    data: g('.hf-data'),
    tabs: g('#tabbar'),
    header: g('#mobileHeader'),
    deck: g('#deckArea'),
    scW: document.documentElement.scrollWidth, clW: document.documentElement.clientWidth
  }, null, 1);
})()
