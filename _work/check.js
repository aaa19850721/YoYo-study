

const PAGES=["pages/p01.jpg", "pages/p02.jpg", "pages/p03.jpg", "pages/p04.jpg", "pages/p05.jpg", "pages/p06.jpg", "pages/p07.jpg", "pages/p08.jpg", "pages/p09.jpg", "pages/p10.jpg", "pages/p11.jpg", "pages/p12.jpg", "pages/p13.jpg", "pages/p14.jpg"];
const SEG_TEXTS=["", "Keywords. AG. Ben. Get. Hen. Pen. Dad. That. Sight words. Well. Yes.", "", "Ben gets a hen.", "Hen gets a pen.", "Eggs for Ben. Not yet.", "Hen gets a bed.", "X for Ben. Not yet.", "Ben gets the vet. Hen is well.", "Eggs for Ben. Not yet.", "A cat is in the hen's pen.", "A cat in the pen. Cat cat.", "Eggs for Ben. Yes, yes.", ""];
const AUDIO_SRC="audio/audio.mp3";
// 每页独立音频：无朗读原声的页用短静音占位
const PAGE_AUDIO=PAGES.map((_,i)=>"audio/p"+String(i+1).padStart(2,"0")+".mp3");
const SILENT_PAGES=new Set([0,2,13]);
const TITLE="Eggs for Ben";
const track=document.getElementById('segTrack');
track.innerHTML=PAGES.map((src,i)=>`<div class="seg-card"><div class="seg-t">第 ${i+1} 页 · 连贯跟读</div>
  <div class="seg-pics"><img src="${src}" alt="第 ${i+1} 页配图" loading="lazy"></div>
  ${SEG_TEXTS[i]?`<div class="seg-en">${SEG_TEXTS[i]}</div>`:''}
  <div class="seg-ctrl">${SILENT_PAGES.has(i)?'<span class="noaudio">此页无朗读原声</span>':`<button type="button" class="icon-btn bookaudio" data-fan="${i}" title="听本页范读">🔊</button>`}</div>
</div>`).join('');

const view=document.getElementById('segView'),pos=document.getElementById('segPos'),
      prev=document.getElementById('segPrev'),next=document.getElementById('segNext');
const GAP=14;let idx=0,timer=null;
const X=i=>i*(view.clientWidth+GAP);
const upd=()=>{pos.textContent='第 '+(idx+1)+' / '+PAGES.length+' 页';prev.disabled=idx<=0;next.disabled=idx>=PAGES.length-1;};
const go=i=>{idx=Math.max(0,Math.min(PAGES.length-1,i));view.scrollTo({left:X(idx),behavior:'smooth'});upd();};
prev.onclick=()=>go(idx-1);next.onclick=()=>go(idx+1);
view.addEventListener('scroll',()=>{clearTimeout(timer);timer=setTimeout(()=>{idx=Math.max(0,Math.min(PAGES.length-1,Math.round(view.scrollLeft/(view.clientWidth+GAP))));upd();},120);});
window.addEventListener('resize',()=>view.scrollTo({left:X(idx)}));
upd();

let audio=null;
if(AUDIO_SRC){audio=new Audio(AUDIO_SRC);audio.preload='none';}
let pageAudio=null;
function stopPageAudio(){if(pageAudio){try{pageAudio.pause();pageAudio.currentTime=0;}catch(e){}pageAudio=null;}}
function stopAll(){
  if(audio){try{audio.pause();audio.currentTime=0;}catch(e){}}
  stopPageAudio();
  try{speechSynthesis.cancel();}catch(e){}
  if(onlineAudio){try{onlineAudio.pause();}catch(e){}onlineAudio=null;}
  document.querySelectorAll('.playing').forEach(x=>x.classList.remove('playing'));
}
let onlineAudio=null;
function ttsSpeak(text,btn){
  if(!text)return;
  if(btn)btn.classList.add('playing');
  let started=false;
  const fin=()=>{if(btn)btn.classList.remove('playing');};
  try{
    speechSynthesis.cancel();
    const u=new SpeechSynthesisUtterance(text);u.lang='en-US';u.rate=.85;
    u.onstart=()=>{started=true;};u.onend=fin;u.onerror=()=>{if(!started)onlineFallback(text,btn);else fin();};
    speechSynthesis.speak(u);
    setTimeout(()=>{if(!started){try{speechSynthesis.cancel();}catch(e){}onlineFallback(text,btn);}},1600);
  }catch(e){onlineFallback(text,btn);}
}
function onlineFallback(text,btn){
  try{
    const a=new Audio('https://fanyi.baidu.com/gettts?lan=en&text='+encodeURIComponent(text)+'&spd=3&source=web&t='+Date.now());
    onlineAudio=a;let done=false;const fin2=()=>{if(done)return;done=true;if(btn)btn.classList.remove('playing');};
    a.onended=fin2;a.onerror=fin2;
    if(btn)btn.classList.add('playing');
    const p=a.play();if(p&&p.catch)p.catch(fin2);
    setTimeout(fin2,20000+text.length*120);
  }catch(e){if(btn)btn.classList.remove('playing');}
}
function playFan(i,btn){
  stopAll();
  if(SILENT_PAGES.has(i))return;
  const src=PAGE_AUDIO[i];
  if(src){
    pageAudio=new Audio(src);pageAudio.preload='none';
    if(btn)btn.classList.add('playing');
    pageAudio.onended=()=>{if(btn)btn.classList.remove('playing');};
    pageAudio.play().catch(()=>{
      if(btn)btn.classList.remove('playing');
      if(SEG_TEXTS[i])ttsSpeak(SEG_TEXTS[i],btn);
    });
  }else if(SEG_TEXTS[i]){
    ttsSpeak(SEG_TEXTS[i],btn);
  }
}
document.querySelectorAll('[data-fan]').forEach(b=>b.onclick=()=>playFan(+b.dataset.fan,b));
const allBtn=document.getElementById('playAll');
allBtn.onclick=()=>{
  if(allBtn.classList.contains('playing')){stopAll();allBtn.classList.remove('playing');return;}
  stopAll();allBtn.classList.add('playing');
  if(audio){
    audio.onended=()=>allBtn.classList.remove('playing');
    audio.play().catch(()=>allBtn.classList.remove('playing'));
  }else{
    let k=0;
    const step=()=>{
      if(k>=SEG_TEXTS.length){allBtn.classList.remove('playing');return;}
      const txt=SEG_TEXTS[k++];if(!txt){step();return;}
      if(!allBtn.classList.contains('playing'))return;
      const b={classList:{add:()=>{},remove:()=>{}}};
      ttsSpeak(txt,null);
      const wait=Math.min(9000,2500+txt.length*90);
      setTimeout(step,wait);
    };
    step();
  }
};
const KEY='polaris_phonics_done_'+TITLE;
const doneBtn=document.getElementById('doneBtn');
if(localStorage.getItem(KEY))doneBtn.classList.add('marked');
doneBtn.onclick=()=>{const on=doneBtn.classList.toggle('marked');if(on)localStorage.setItem(KEY,'1');else localStorage.removeItem(KEY);};

