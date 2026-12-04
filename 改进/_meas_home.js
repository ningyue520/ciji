(function(){
  function r(sel){
    var e = document.querySelector(sel);
    if(!e) return null;
    var b = e.getBoundingClientRect();
    var cs = getComputedStyle(e);
    return {t:+b.top.toFixed(1), b:+b.bottom.toFixed(1), h:+b.height.toFixed(1),
            fs:cs.fontSize, lh:cs.lineHeight, mt:cs.marginTop, pt:cs.paddingTop, pb:cs.paddingBottom};
  }
  var ph = document.getElementById('phone') || document.querySelector('.notebook').parentNode;
  var deck = document.getElementById('deckArea');
  var out = {
    vp: [innerWidth, innerHeight],
    phone: r('#phone'),
    header: r('#mobileHeader'),
    deck: r('#deckArea'),
    card: r('.sp2'),
    eyebrow: r('.sp2-eyebrow'),
    num: r('.sp2-num'),
    sub: r('.sp2-sub'),
    list: r('.sp2-list'),
    item1: r('.sp2-item'),
    start: r('.sp2-start'),
    early: r('.sp2-early'),
    foot: r('.sp2-foot'),
    hfContent: r('.hf-content'),
    quote: r('.hf-quote'),
    data: r('.hf-data'),
    deco: r('.hf-deco'),
    decoImg: r('.hf-deco img'),
    tabbar: r('#tabbar'),
    deckScroll: deck ? {sh: deck.scrollHeight, ch: deck.clientHeight} : null,
    font: getComputedStyle(document.body).fontFamily
  };
  return out;
})()
