(function(){
  return new Promise(function(res){
    try{
      var SR = 44100, D = 3.0;
      var oc = new OfflineAudioContext(1, Math.floor(SR*D), SR);
      AC = oc;
      MASTER = oc.createGain(); MASTER.gain.value = 0.9; MASTER.connect(oc.destination);
      var n = 0.02;
      creak(n, 1.75);
      servo(n + 1.2, 1.42);
      slam(n + 2.6);
      oc.startRendering().then(function(buf){
        var d = buf.getChannelData(0), seg = Math.floor(SR*0.1), out = [];
        for(var i=0; i<d.length; i+=seg){
          var pk=0, sum=0, c=0;
          for(var j=i; j<Math.min(i+seg, d.length); j++){ var v=d[j]; if(Math.abs(v)>pk) pk=Math.abs(v); sum+=v*v; c++; }
          out.push({t:+(i/SR).toFixed(1), pk:+pk.toFixed(3), rms:+Math.sqrt(sum/Math.max(1,c)).toFixed(4)});
        }
        /* 只回有声音的段，省得刷屏 */
        res(out.filter(function(x){ return x.pk > 0.004; }));
      }, function(e){ res('render fail: '+e.message); });
    }catch(e){ res('err: '+e.message); }
  });
})()
