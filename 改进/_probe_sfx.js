(async () => {
  const IDS = ["183", "187", "188", "189", "190", "193", "195", "199", "200", "201", "203", "1163", "1534", "1637", "1924", "2527", "2709", "2856", "2858", "3157"];
  const c = new (window.OfflineAudioContext||window.webkitOfflineAudioContext)(1,1,44100);
  const out = {};
  for (const id of IDS){
    try{
      const r = await fetch('音效素材/_raw/'+id+'.mp3');
      const b = await r.arrayBuffer();
      const buf = await c.decodeAudioData(b.slice(0));
      const chs = []; for (let k=0;k<buf.numberOfChannels;k++) chs.push(buf.getChannelData(k));
      const d = chs[0], sr = buf.sampleRate, L = d.length;
      let pk=0, sum=0;
      for (let i=0;i<L;i++){ const v=Math.abs(d[i]); if(v>pk)pk=v; sum+=d[i]*d[i]; }
      const TH=0.006; let s=0; while(s<L && Math.abs(d[s])<TH) s++;
      let e=L-1; while(e>0 && Math.abs(d[e])<TH) e--;
      out[id]={dur:+buf.duration.toFixed(3), sr, ch:buf.numberOfChannels,
        peak:+pk.toFixed(3), rmsDB:+(20*Math.log10(Math.sqrt(sum/L)+1e-9)).toFixed(1),
        head:+(s/sr).toFixed(2), tail:+((L-1-e)/sr).toFixed(2), kb:Math.round(b.byteLength/1024)};
    }catch(e){ out[id]='ERR '+e.message; }
  }
  return out;
})()