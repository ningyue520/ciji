(function(){
  document.body.classList.add('pure');
  applyPreset('celadon');
  document.querySelectorAll('#samples button')[5].click();
  return document.getElementById('word').textContent;
})();
