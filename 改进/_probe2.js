(function(){
  var lw = words.filter(function(w){return !!w.learnedAt;});
  var s = {n:words.length, learned:lw.length, st:lw.map(function(w){return w.stage;}).join(''),
           sample: lw[0] ? {word:lw[0].word, stage:lw[0].stage, la:lw[0].learnedAt, nr:lw[0].nextReviewAt, lr:lw[0].lastResultAt} : null,
           rows:[].map.call(document.querySelectorAll('.sp2-item'),function(e){return e.textContent.replace(/ +/g,' ').trim();}),
           num:(document.querySelector('.sp2-num')||{}).textContent,
           week:(document.querySelector('.hf-data')||{}).textContent,
           theme:settings.theme, bg:getComputedStyle(document.body).backgroundColor};
  return JSON.stringify(s);
})()
