/* Efek suara Meja Kartu - dibuat langsung lewat WebAudio, tanpa file audio.
   Pakai:  <script src="assets/suara/sfx.js"></script>
           SFX.kartu();  SFX.chip();  SFX.menang();  ...
   Browser baru mengizinkan suara setelah pemain menekan/mengetuk sesuatu. */
const SFX=(()=>{
 let ctx,mute=false,vol=.6;
 const out=()=>{const c=ctx||(ctx=new(window.AudioContext||window.webkitAudioContext)());if(c.state=='suspended')c.resume();return c};
 const noise=(d,o={})=>{const{f=2000,q=1,type='bandpass',g=.5,t=0}=o,c=out(),n=c.sampleRate*d|0,b=c.createBuffer(1,n,c.sampleRate),a=b.getChannelData(0);
  for(let i=0;i<n;i++)a[i]=(Math.random()*2-1)*(1-i/n);
  const s=c.createBufferSource(),fl=c.createBiquadFilter(),gn=c.createGain();
  s.buffer=b;fl.type=type;fl.frequency.value=f;fl.Q.value=q;gn.gain.value=g*vol;
  s.connect(fl);fl.connect(gn);gn.connect(c.destination);s.start(c.currentTime+t)};
 const tone=(fr,d,o={})=>{const{type='sine',g=.3,t=0,to=fr}=o,c=out(),os=c.createOscillator(),gn=c.createGain(),st=c.currentTime+t;
  os.type=type;os.frequency.setValueAtTime(fr,st);os.frequency.exponentialRampToValueAtTime(to,st+d);
  gn.gain.setValueAtTime(g*vol,st);gn.gain.exponentialRampToValueAtTime(.0001,st+d);
  os.connect(gn);gn.connect(c.destination);os.start(st);os.stop(st+d+.02)};
 const P=f=>(...a)=>{if(mute)return;try{f(...a)}catch(e){}};
 const clack=(t=0)=>{tone(2400,.05,{type:'triangle',g:.25,t,to:1500});noise(.04,{f:4500,q:2,g:.35,t})};
 return{
  kartu:P(()=>{noise(.07,{f:3500,q:.8,g:.6});noise(.03,{f:1200,g:.4,t:.05})}),
  kocok:P(()=>{for(let i=0;i<14;i++)noise(.05,{f:2500+Math.random()*2500,q:.8,g:.45,t:i*.045})}),
  chip:P(()=>{clack();clack(.07)}),
  allin:P(()=>{for(let i=0;i<8;i++)clack(i*.06);tone(180,.35,{type:'sine',g:.3,t:.4,to:90})}),
  klik:P(()=>tone(900,.05,{type:'square',g:.12,to:700})),
  giliran:P(()=>{tone(660,.12,{type:'sine',g:.25});tone(880,.18,{type:'sine',g:.25,t:.12})}),
  fold:P(()=>noise(.25,{f:700,type:'lowpass',g:.5})),
  menang:P(()=>[523,659,784,1047].forEach((f,i)=>{tone(f,.28,{type:'triangle',g:.28,t:i*.11});tone(f*2,.2,{type:'sine',g:.08,t:i*.11})})),
  kalah:P(()=>[392,349,294,220].forEach((f,i)=>tone(f,.32,{type:'sawtooth',g:.14,t:i*.17,to:f*.97}))),
  mute:m=>{mute=m===undefined?!mute:!!m;return mute},
  volume:v=>{vol=Math.max(0,Math.min(1,v))}
 }
})();
