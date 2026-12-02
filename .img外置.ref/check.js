
;

(function(){
  var b = document.getElementById('yyHomeBtn');
  if (!b) return;
  b.addEventListener('click', function(ev){
    ev.preventDefault();
    var onLibCdn = location.protocol !== 'file:' && location.pathname.indexOf('/page/') === 0;
    location.href = onLibCdn ? 'https://www.workbuddy.cn/space/d/MZcSsAEoflJhicyKoAJG94' : '../index.html';
  });
})();

;

/* ===== DATA ===== */
const CORE=[
 {"w": "things", "ipa": "/θɪŋz/", "cn": "东西", "use": "good things 好用的东西"},
 {"w": "back", "ipa": "/bæk/", "cn": "背部", "use": "on your back 仰着"},
 {"w": "find", "ipa": "/faɪnd/", "cn": "找到；发现", "use": "find out 弄明白"},
 {"w": "how", "ipa": "/haʊ/", "cn": "怎样", "use": "how to swim 怎样游泳"},
 {"w": "your", "ipa": "/jɔː(r)/", "cn": "你的", "use": "your arms 你的手臂"},
 {"w": "next", "ipa": "/nekst/", "cn": "接下来", "use": "Next you will... 接下来你会…"},
 {"w": "use", "ipa": "/juːz/", "cn": "使用", "use": "use your arms 使用手臂"},
 {"w": "soon", "ipa": "/suːn/", "cn": "很快", "use": "Soon you will... 很快你会…"}];
const KEY=[
 {"w": "bubbles", "ipa": "/ˈbʌblz/", "cn": "泡泡", "e": "🫧", "use": "small balls of air 小气泡"},
 {"w": "dive", "ipa": "/daɪv/", "cn": "跳水", "e": "🤿", "use": "jump into water head-first 头朝下入水"},
 {"w": "float", "ipa": "/fləʊt/", "cn": "漂浮", "e": "🛟", "use": "to be on top of water 浮在水面上"},
 {"w": "pool", "ipa": "/puːl/", "cn": "游泳池", "e": "🏊", "use": "full of water for swimming 游泳水池"},
 {"w": "swim", "ipa": "/swɪm/", "cn": "游泳", "e": "🏊‍♀️", "use": "move through water 在水里移动"},
 {"w": "swim board", "ipa": "/swɪm bɔːd/", "cn": "浮板", "e": "🛟", "use": "a small board to help you float 帮你漂浮的小板"}];
const ANIMALS=[
 {"w": "teacher", "ipa": "/ˈtiːtʃə/", "cn": "老师", "e": "👩‍🏫", "cs": "老师"},
 {"w": "pool", "ipa": "/puːl/", "cn": "游泳池", "e": "🏊", "cs": "游泳池"},
 {"w": "water", "ipa": "/ˈwɔːtə/", "cn": "水", "e": "💧", "cs": "水"},
 {"w": "bubbles", "ipa": "/ˈbʌblz/", "cn": "泡泡", "e": "🫧", "cs": "泡泡"},
 {"w": "board", "ipa": "/bɔːd/", "cn": "浮板", "e": "🛟", "cs": "浮板"},
 {"w": "kick", "ipa": "/kɪk/", "cn": "踢腿动作", "e": "🦵", "cs": "打腿"},
 {"w": "arms", "ipa": "/ɑːmz/", "cn": "手臂", "e": "💪", "cs": "手臂"},
 {"w": "breathe", "ipa": "/briːð/", "cn": "呼吸", "e": "🌬️", "cs": "换气"},
 {"w": "dive", "ipa": "/daɪv/", "cn": "跳水", "e": "🤿", "cs": "跳水"},
 {"w": "swim", "ipa": "/swɪm/", "cn": "游泳", "e": "🏊‍♀️", "cs": "游泳"}];
const PHRASES=[
 {"p": "find out", "cn": "弄明白；学会", "full": "You will find out how to swim.", "e": "🤔"},
 {"p": "show you", "cn": "演示给你看", "full": "Your teacher will show you what to do.", "e": "👩‍🏫"},
 {"p": "in the water", "cn": "在水里", "full": "You will walk and jump in the water.", "e": "💦"},
 {"p": "blow bubbles", "cn": "吹泡泡", "full": "You will find out how to blow bubbles in the water.", "e": "🫧"},
 {"p": "float on your back", "cn": "仰面漂浮", "full": "Next you will find out how to float on your back.", "e": "🛟"},
 {"p": "use your arms", "cn": "使用手臂", "full": "Next you will find out how to use your arms.", "e": "💪"}];
const SENTS=[
 {"en": "You will have a teacher to help you find out how to swim.", "cn": "你会有一位老师帮你学会怎么游泳。", "e": "🏊"},
 {"en": "Your teacher will show you what to do.", "cn": "老师会演示给你看该怎么做。", "e": "👩‍🏫"},
 {"en": "You will have good things to help you.", "cn": "你会有好用的东西来帮你。", "e": "🛟"},
 {"en": "You will walk and jump in the water.", "cn": "你会在水里走一走、跳一跳。", "e": "💦"},
 {"en": "You will find out how to blow bubbles in the water.", "cn": "你会学会怎么在水里吹泡泡。", "e": "🫧"},
 {"en": "Your teacher will show you how to make a good kick.", "cn": "老师会教你怎样做出漂亮的打腿动作。", "e": "🦵"},
 {"en": "Next you will find out how to float on your back.", "cn": "接下来你会学会怎样仰面漂浮。", "e": "🛟"},
 {"en": "You will find out how to breathe in the water.", "cn": "你会学会在水里怎么换气。", "e": "🌬️"},
 {"en": "Then you will go for a little swim.", "cn": "然后你会去小小地游一段。", "e": "🏊"},
 {"en": "You will have a board to help you.", "cn": "你会有一块浮板帮你。", "e": "🛟"},
 {"en": "Next you will find out how to use your arms.", "cn": "接下来你会学会怎样使用手臂。", "e": "💪"},
 {"en": "Then you will swim a little way.", "cn": "然后你就能游一小段啦。", "e": "🏊"},
 {"en": "Soon you will go for a big swim.", "cn": "很快你就能去大大地游一场了。", "e": "🌊"},
 {"en": "You will find out how to swim on your back.", "cn": "你会学会怎样仰泳。", "e": "🔄"},
 {"en": "You will find out how to dive some day, too!", "cn": "将来有一天你还会学会跳水呢！", "e": "🤿"}];
const PAGE_IMGS=["pages_237/p01.webp","pages_237/p02.webp","pages_237/p03.webp","pages_237/p04.webp","pages_237/p05.webp","pages_237/p06.webp","pages_237/p07.webp","pages_237/p08.webp","pages_237/p09.webp","pages_237/p10.webp","pages_237/p11.webp","pages_237/p12.webp","pages_237/p13.webp","pages_237/p14.webp","pages_237/p15.webp"];
const FRAMES=[
 {"sent": "You will find out how to swim.", "knock": "find out", "opts": ["find out", "show you", "blow bubbles"], "cn": "弄明白；学会"},
 {"sent": "You will have a teacher to help you find out how to swim.", "knock": "how to swim", "opts": ["how to swim", "how to dive", "how to kick"], "cn": "怎样游泳"},
 {"sent": "Your teacher will show you what to do.", "knock": "show you", "opts": ["show you", "help you", "find out"], "cn": "演示给你看"},
 {"sent": "You will walk and jump in the water.", "knock": "in the water", "opts": ["in the water", "on your back", "some day"], "cn": "在水里"},
 {"sent": "You will find out how to blow bubbles in the water.", "knock": "blow bubbles", "opts": ["blow bubbles", "make a good kick", "float on your back"], "cn": "吹泡泡"},
 {"sent": "Your teacher will show you how to make a good kick.", "knock": "make a good kick", "opts": ["make a good kick", "blow bubbles", "use your arms"], "cn": "做出漂亮的打腿动作"},
 {"sent": "Next you will find out how to float on your back.", "knock": "float on your back", "opts": ["float on your back", "use your arms", "swim on your back"], "cn": "仰面漂浮"},
 {"sent": "Next you will find out how to use your arms.", "knock": "use your arms", "opts": ["use your arms", "make a good kick", "show you"], "cn": "使用手臂"},
 {"sent": "You will have a board to help you.", "knock": "board", "opts": ["board", "bubble", "ball"], "cn": "浮板"},
 {"sent": "You will find out how to dive some day, too!", "knock": "some day", "opts": ["some day", "all day", "every day"], "cn": "将来有一天"}];
const ALL=[...CORE.map(x=>({...x,g:"core"})),...KEY.map(x=>({...x,g:"key"})),...ANIMALS.map(x=>({...x,g:"animal"}))];
const ALLCARD=[...CORE,...KEY,...ANIMALS];
const LS="learning_to_swim_v1";
let state=JSON.parse(localStorage.getItem(LS)||"{}");
state.steps=state.steps||{};state.days=state.days||{};
/* v4 迁移：打卡节点由 1/3/7/14 天改为 1/4/11 天，保留已点亮的记录 */
function migrateDays(){
 if(!state.days||typeof state.days!=='object'){state.days={};return;}
 if(state.days[3]){state.days[4]=true;delete state.days[3];}
 if(state.days[7]){state.days[11]=true;delete state.days[7];}
 delete state.days[14];
}
migrateDays();
state.record=state.record||{times:0,retell:0};state.wrongs=state.wrongs||{};state.mastery=state.mastery||{};
state.quizzes=state.quizzes||[];
/* 旧存档步骤编号迁移：原 step2=合书复述(现6)、step3=用词造句(现4) */
if(state.steps[2]&&!state.steps[6]){state.steps[6]=state.steps[2];delete state.steps[2];}
if(state.steps[3]&&!state.steps[4]){state.steps[4]=state.steps[3];delete state.steps[3];}
/* v3 迁移：v2 存档里 6=复述→8、4=造句→6（先迁复述再迁造句，避免覆盖） */
if(state.steps[6]&&!state.steps[8]){state.steps[8]=state.steps[6];delete state.steps[6];}
if(state.steps[4]&&!state.steps[6]){state.steps[6]=state.steps[4];delete state.steps[4];}
state.wordMemo=state.wordMemo||{};state.phMemo=state.phMemo||{};state.pzMemo=state.pzMemo||{};state.gxMemo=state.gxMemo||{};
let fileHandle=null,__syncTimer=null;
function save(){localStorage.setItem(LS,JSON.stringify(state));queueSync();}

/* ===== SPEECH 微软神经语音（单一音源，避免双发音） ===== */
const synth=window.speechSynthesis;
let accent="en-GB",rate=0.9;
let voices=[],engine="local";
const SRC_LABEL={microsoft:'微软神经语音（Azure）'};
let voiceSrc='microsoft'; /* 仅保留微软神经语音，忽略旧存档中的其他音源 */
const vstatus=document.getElementById('voiceStatus');
function setStatus(msg,cls){vstatus.textContent=msg;vstatus.className='voice-status'+(cls?' '+cls:'');}
document.getElementById('accent').onchange=e=>{accent=e.target.value;};
const srcSel=document.getElementById('voiceSrc');srcSel.value='microsoft';
srcSel.onchange=e=>{voiceSrc='microsoft';e.target.value='microsoft';detectEngine();};
function setRate(v){
 rate=+v;
 document.getElementById('rate').value=rate;
 document.getElementById('rateLbl').textContent=rate.toFixed(1)+'×';
 localStorage.setItem(LS+'_rate',rate);
}
document.getElementById('rate').oninput=e=>setRate(e.target.value);
const savedRate=parseFloat(localStorage.getItem(LS+'_rate'));
if(!isNaN(savedRate)&&savedRate>=0.6&&savedRate<=1.2)setRate(savedRate);
function loadVoices(){try{voices=synth?synth.getVoices():[];}catch(e){voices=[];}}
if(synth){loadVoices();if('onvoiceschanged' in synth)synth.onvoiceschanged=()=>{loadVoices();detectEngine();};}
function pickVoice(){
 const wantLang=accent.toLowerCase().replace('_','-');
 const isEn=v=>v.lang&&v.lang.toLowerCase().replace('_','-').startsWith('en');
 const ms=voices.filter(v=>isEn(v)&&/microsoft/i.test(v.name||''));
 const natural=ms.find(v=>/natural|online/i.test(v.name||'')&&v.lang.toLowerCase().replace('_','-')===wantLang)
            ||ms.find(v=>/natural|online/i.test(v.name||''))
            ||ms.find(v=>v.lang.toLowerCase().replace('_','-')===wantLang)
            ||ms[0];
 return natural||voices.find(v=>isEn(v)&&v.lang.toLowerCase().replace('_','-')===wantLang)||voices.find(isEn)||null;
}
/* 微软语音优先朗读；若浏览器无可用英文语音或朗读未真正发声，自动切在线发音兜底 */
let onlineAudio=null;
function playOnline(text,el){
 return new Promise(res=>{
  if(!text){res();return;}
  try{
   if(onlineAudio){try{onlineAudio.pause();}catch(e){}}
   const a=new Audio('https://fanyi.baidu.com/gettts?lan=en&text='+encodeURIComponent(text)+'&spd=3&source=web&t='+Date.now());
   a.playbackRate=Math.max(0.6,Math.min(1.3,rate/0.9));
   onlineAudio=a;
   let done=false;const fin=()=>{if(done)return;done=true;if(el)el.classList.remove('playing');res();};
   a.onended=fin;a.onerror=fin;
   if(el)el.classList.add('playing');
   const p=a.play();if(p&&p.catch)p.catch(fin);
   setTimeout(fin,25000+text.length*150);
  }catch(e){if(el)el.classList.remove('playing');res();}
 });
}
function speakLocal(text,el){
 return new Promise(res=>{
  let settled=false,started=false;
  const cleanup=()=>{
   if(settled)return;settled=true;
   try{synth.cancel();}catch(e){}
   if(el)el.classList.remove('playing');
  };
  const finish=()=>{if(settled)return;cleanup();res();};
  const fallback=()=>{
   if(settled)return;cleanup();
   playOnline(text,el).then(res);
  };
  try{
   if(synth.paused)synth.resume();
   loadVoices();
   const u=new SpeechSynthesisUtterance(text);u.lang=accent;u.rate=rate;u.pitch=1.05;
   const match=pickVoice();
   if(match)u.voice=match;
   if(el)el.classList.add('playing');
   u.onstart=()=>{started=true;};
   u.onend=finish;
   u.onerror=fallback;
   setTimeout(()=>{try{synth.speak(u);}catch(e){fallback();}},30);
   /* 看门狗：2 秒内未真正开始发声（如浏览器无英文语音时静默失败）→ 切在线发音 */
   setTimeout(()=>{if(!started&&!settled)fallback();},2000);
   /* 总保险：朗读意外挂起时清理，避免「正在播放」状态卡死 */
   setTimeout(()=>{if(!settled)finish();},Math.min(30000,6000+text.length*400));
  }catch(e){fallback();}
 });
}
function speak(text,el){
 stopSpeak(); /* 先停掉上一段，避免连读/连点时两段声音叠加 */
 if(!text)return Promise.resolve();
 return speakLocal(text,el);
}
function stopSpeak(){
 if(synth)try{synth.cancel();}catch(e){}
 document.querySelectorAll('.playing').forEach(x=>x.classList.remove('playing'));
}
function detectEngine(){
 loadVoices();
 engine='local';
 const ms=voices.filter(v=>v.lang&&v.lang.toLowerCase().startsWith('en')&&/microsoft/i.test(v.name||'')&&/natural|online/i.test(v.name||''));
 if(ms.length){setStatus('🪟 微软神经语音就绪（'+ms.length+' 个在线音色，浏览器内置 Azure 语音），点「测试发音」听听看','ok');}
 else{setStatus('⚠️ 当前浏览器未提供微软在线语音，将用本地英文语音朗读；建议用 Edge 浏览器体验最佳音质','err');}
}
setTimeout(detectEngine,300);
document.getElementById('testVoice').onclick=()=>{
 setStatus('🔊 正在播放测试句…','');
 speak(SENTS[0].en).then(()=>setStatus('✅ '+(SRC_LABEL[voiceSrc]||voiceSrc)+'发音已播放','ok'));
};
document.getElementById('titleSpeak').onclick=function(){speak("Learning to Swim",this);};

/* ===== STEPPER ===== */
function showStep(i){
 document.querySelectorAll('.step').forEach((s,k)=>s.classList.toggle('active',k===i));
 document.querySelectorAll('.sp').forEach((s,k)=>s.classList.toggle('active',k===i));
 stopSpeak();window.scrollTo({top:0,behavior:'smooth'});
}
document.querySelectorAll('.step').forEach(s=>s.onclick=()=>showStep(+s.dataset.s));
document.getElementById('stepArrowL').onclick=()=>document.getElementById('stepper').scrollBy({left:-260,behavior:'smooth'});
document.getElementById('stepArrowR').onclick=()=>document.getElementById('stepper').scrollBy({left:260,behavior:'smooth'});
function refreshProgress(){
 const DONE_STEPS=[0,1,2,3,4,5,6,8];
 const n=DONE_STEPS.filter(i=>state.steps[i]).length;
 const pct=document.getElementById('pct');
 if(pct){pct.textContent=n+" / "+DONE_STEPS.length+" 步完成";
  document.getElementById('barFill').style.width=(n/DONE_STEPS.length*100)+"%";}
 document.querySelectorAll('.step').forEach((s,k)=>s.classList.toggle('done',!!state.steps[k]&&DONE_STEPS.includes(k)));
}
document.querySelectorAll('.done-btn').forEach(b=>{
 const i=+b.dataset.step;
 if(state.steps[i]){b.classList.add('marked');b.textContent='✓ 已完成（点可取消）';}
 b.onclick=()=>{
  state.steps[i]=!state.steps[i];save();refreshProgress();
  b.classList.toggle('marked',!!state.steps[i]);
  b.textContent=state.steps[i]?'✓ 已完成（点可取消）':'✓ 完成这一步';
 };
});
refreshProgress();

/* 段落左右切换通用函数（一段一屏，点按钮横滑；第一/二/三步共用） */
function makeSlider(viewId,prevId,posId,nextId,count){
 const view=document.getElementById(viewId),pos=document.getElementById(posId),
       prev=document.getElementById(prevId),next=document.getElementById(nextId);
 const GAP=14;let idx=0,timer=null;
 const X=i=>i*(view.clientWidth+GAP);
 const upd=()=>{pos.textContent='第 '+(idx+1)+' / '+count+' 段';prev.disabled=idx<=0;next.disabled=idx>=count-1;};
 const go=i=>{idx=Math.max(0,Math.min(count-1,i));view.scrollTo({left:X(idx),behavior:'smooth'});upd();};
 prev.onclick=()=>go(idx-1);next.onclick=()=>go(idx+1);
 view.addEventListener('scroll',()=>{ /* 手指/滚轮滑动后同步当前段号 */
  clearTimeout(timer);
  timer=setTimeout(()=>{idx=Math.max(0,Math.min(count-1,Math.round(view.scrollLeft/(view.clientWidth+GAP))));upd();},120);
 });
 window.addEventListener('resize',()=>view.scrollTo({left:X(idx)}));
 upd();
 return go;
}

function segTexts(){
 return [
  "You will have a teacher to help you find out how to swim. Your teacher will show you what to do.",
  "You will have good things to help you. You will walk and jump in the water.",
  "You will find out how to blow bubbles in the water. Your teacher will show you how to make a good kick.",
  "Next you will find out how to float on your back. You will find out how to breathe in the water.",
  "Then you will go for a little swim. You will have a board to help you.",
  "Next you will find out how to use your arms. Then you will swim a little way.",
  "Soon you will go for a big swim. You will find out how to swim on your back.",
  "Some day you will find out how to dive, too!"
 ];
}
const SEGS=segTexts();

/* ===== STEP1 盲听整本（8 段横滑） ===== */
let blind=true;
const blindSw=document.getElementById('blindSw');blindSw.classList.add('on');
blindSw.onclick=()=>{blind=!blind;blindSw.classList.toggle('on',blind);listenBlur();};
function listenCnOf(i){return SENTS.slice(2*i,2*i+2).filter(s=>s).map(s=>s.cn).join(' ');}
document.getElementById('listenTrack').innerHTML=SEGS.map((en,i)=>
 `<div class="seg-card" data-li="${i}">
   <div class="seg-t">第 ${i+1} 段 · 盲听</div>
   <div class="seg-pics">${[2*i,2*i+1].filter(k=>k<PAGE_IMGS.length).map(k=>`<img src="${PAGE_IMGS[k]}" alt="第 ${k+1} 页配图">`).join('')}</div>
   <div class="listen-text">${en}</div>
   <div class="listen-cn">${listenCnOf(i)}</div>
   <div class="seg-ctrl">
     <button class="icon-btn" title="听这一段" data-ls="${i}">🔊</button>
   </div></div>`).join('');
function listenBlur(){
 document.querySelectorAll('#listenTrack .listen-text,#listenTrack .listen-cn').forEach(el=>el.classList.toggle('blur',blind));
}
listenBlur();
document.querySelectorAll('[data-ls]').forEach(b=>b.onclick=()=>speak(SEGS[+b.dataset.ls],b,b.closest('.seg-card').querySelector('.listen-text')));
let listeningAll=false;
const listenGo=makeSlider('listenView','listenPrev','listenPos','listenNext',SEGS.length);
document.getElementById('listenAll').onclick=async()=>{
 stopSpeak();listeningAll=true;
 for(let i=0;i<SEGS.length;i++){if(!listeningAll)break;listenGo(i);await speak(SEGS[i]);}
 listeningAll=false;
};
document.getElementById('listenStop').onclick=()=>{listeningAll=false;stopSpeak();};

/* ===== STEP2 连贯跟读 + 打分 ===== */
const segView=document.getElementById('segView');
document.getElementById('segTrack').innerHTML=SEGS.map((en,i)=>
 `<div class="seg-card"><div class="seg-t">第 ${i+1} 段 · 连贯朗读</div>
   <div class="seg-pics">${[2*i,2*i+1].filter(k=>k<PAGE_IMGS.length).map(k=>`<img src="${PAGE_IMGS[k]}" alt="第 ${k+1} 页配图">`).join('')}</div>
   <div class="seg-en">${en.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;")}</div>
   <div class="seg-ctrl">
     <button class="icon-btn" title="听范读" data-fan="${i}">🔊</button>
   </div></div>`).join('');
document.querySelectorAll('[data-fan]').forEach(b=>b.onclick=()=>speak(SEGS[+b.dataset.fan],b,b.closest('.seg-card').querySelector('.seg-en')));
/* 段落左右切换（通用函数 makeSlider 定义见第一步上方） */
makeSlider('segView','segPrev','segPos','segNext',SEGS.length);
/* ===== STEP3 合书复述（8 段横滑，点图片看句子） ===== */
document.getElementById('storyTrack').innerHTML=SEGS.map((en,i)=>{
 const cn=SENTS.slice(2*i,2*i+2).filter(s=>s).map(s=>s.cn).join(' ');
 return `<div class="seg-card" data-si="${i}">
   <div class="seg-t">第 ${i+1} 段 · 合书复述（点图片看句子）</div>
   <div class="seg-pics">${[2*i,2*i+1].filter(k=>k<PAGE_IMGS.length).map(k=>`<img src="${PAGE_IMGS[k]}" alt="第 ${k+1} 页配图">`).join('')}</div>
   <div class="story-reveal">${en}<span class="sr-cn">${cn}</span><button class="story-hide" data-hide="${i}">🙈 隐藏句子文字</button></div>
 </div>`;}).join('');
document.querySelectorAll('#storyTrack .seg-card').forEach(card=>{
 card.querySelector('.seg-pics').onclick=()=>{
  const i=+card.dataset.si;
  document.querySelectorAll('#storyTrack .seg-card').forEach(c=>c.classList.remove('revealed'));
  card.classList.add('revealed');
  const cn=SENTS.slice(2*i,2*i+2).filter(s=>s).map(s=>s.cn).join(' ');
  document.getElementById('retellWord').textContent=`第 ${i+1} 段：${SEGS[i]}　「${cn}」`;
 };
});
document.querySelectorAll('[data-hide]').forEach(b=>b.onclick=()=>{
 const card=b.closest('.seg-card');card.classList.remove('revealed');
 document.getElementById('retellWord').textContent='🙈 已隐藏句子文字，点每张图可再次显示。';
});
makeSlider('storyView','storyPrev','storyPos','storyNext',SEGS.length);

/* ===== STEP7 选词填空（15 词来自 Key Words/词汇表/本课新单词） ===== */
function sentWithBlank(f,filled){
 const parts=f.sent.split(f.knock);
 const blank=filled?f.knock:'______';
 return parts[0]+'<span class="blank'+(filled?' filled':'')+'">'+blank+'</span>'+(parts[1]||'');
}
state.fillAnswers=state.fillAnswers||{};
document.getElementById('frameList').innerHTML=FRAMES.map((f,i)=>{
 const _fa=state.fillAnswers[i], _done=_fa&&_fa.ok;
 return `<div class="fill-card" data-fi="${i}">
   <div class="fill-head">
     <button class="btn sm ghost" data-read="${i}">🔊 听整句</button>
     <div class="fill-sent" id="fs${i}">${sentWithBlank(f,!!_done)}</div>
   </div>
   <div class="fill-opts">${f.opts.map(o=>`<button class="fill-opt" data-fo="${o}" data-fi="${i}">${o}</button>`).join('')}</div>
   <div class="fill-fb" id="ffb${i}"></div>
 </div>`;}).join('');
document.querySelectorAll('[data-fo]').forEach(b=>b.onclick=()=>{
 const i=+b.dataset.fi, f=FRAMES[i], okWord=(b.dataset.fo===f.knock);
 state.fillAnswers[i]={ok:okWord,word:b.dataset.fo,ts:Date.now()};save();
 const card=document.querySelector('.fill-card[data-fi="'+i+'"]');
 card.querySelectorAll('[data-fo]').forEach(x=>x.classList.remove('right','wrong'));
 b.classList.add(okWord?'right':'wrong');
 const fb=document.getElementById('ffb'+i);
 if(okWord){
   document.getElementById('fs'+i).innerHTML=sentWithBlank(f,true);
   fb.style.color='var(--green)';fb.textContent='✅ 填对啦！点"听整句"跟着读一遍';
 }else{
   fb.style.color='var(--red)';fb.textContent='再想想～ 提示：' + f.cn;
 }
});
document.querySelectorAll('[data-read]').forEach(b=>b.onclick=()=>speak(FRAMES[+b.dataset.read].sent));
/* ===== STEP3 单词学习（本课新单词卡片，仿 vocabulary.html） ===== */
const NEWWORDS=[{"word": "bubble", "abbr": "n.", "ipa": "/ˈbʌbl/", "meaning": "泡泡；气泡", "en": "a little ball of air in water or soap water", "morph": "复数：bubbles", "exs": ["You will find out how to blow bubbles in the water Your teacher will show you how to make a good kick.", "The ice in an iceberg has lots of small bubbles of air.", "The children blew big bubbles in the park."], "emoji": "🫧"}, {"word": "board", "abbr": "n.", "ipa": "/bɔːd/", "meaning": "木板；板（如滑板、冲浪板）", "en": "a long flat thin piece of wood", "morph": "复数：boards", "exs": ["Then you will go for a little swim.", "There are some wooden boards behind the garage.", "The surfers rode their boards on the waves."], "emoji": "🏄"}, {"word": "meet", "abbr": "v.", "ipa": "/miːt/", "meaning": "见面；迎接", "en": "to come together with someone at a place", "morph": "过去式：met；进行时：meeting", "exs": ["You will have a teacher to help you find out how to swim.", "We will meet our old friends at the zoo.", "I met my new teacher yesterday."], "emoji": "🤝"}, {"word": "learn", "abbr": "v.", "ipa": "/lɜːn/", "meaning": "学习；学会", "en": "to get knowledge or skill by studying", "morph": "过去式：learnt；进行时：learning", "exs": ["Teachers help children to learn about the world", "You will have good things to help you.", "We learnt a lot about space last week."], "emoji": "📚"}, {"word": "breathe", "abbr": "v.", "ipa": "/briːð/", "meaning": "呼吸", "en": "to take air in and out through your nose", "morph": "过去式：breathed；进行时：breathing", "exs": ["Some masks help people to breathe.", "Next they put their heads out of the water.", "The fish breathed under the water all day."], "emoji": "💨"}, {"word": "next", "abbr": "adv.", "ipa": "/nekst/", "meaning": "接下来；下一个", "en": "coming just after this one", "morph": "—（无比较级变化）", "exs": ["Next find big buttons for your puppet's eyes.", "Next you will find out how to float on your back You will find out how to breathe in the water", "Next, we painted the puppet's face."], "emoji": "➡️"}, {"word": "soon", "abbr": "adv.", "ipa": "/suːn/", "meaning": "不久；很快", "en": "after alittle bit of time", "morph": "—（无比较级变化）", "exs": ["\"It will come out soon.\"", "Soon you will go for a big swim.", "The school bus will arrive soon."], "emoji": "⏩"}];
function escV(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;")}
function vcard(w,i){
 const exs=w.exs.map((e,k)=>`<span class="wex"><b>${k+1}、</b>${escV(e)}</span>`).join("");
 return `
 <div class="wscene"><div class="wcard" data-wi="${i}">
  <div class="wface front">
    <div class="wring"><div class="ww ${w.word.length>10?'ww-long':(w.word.length>6?'ww-mid':'')}">${escV(w.word)}</div><div class="wi">${escV(w.ipa)}</div></div>
    <div class="wabbr">${escV(w.abbr)}</div>
    <div class="wplay" data-wsay="${escV(w.word)}"><span>🔊</span>播放发音</div>
    <div class="wmemo" data-w="${escV(w.word)}">
      <span class="wm" data-m="know">会</span><span class="wm" data-m="half">半熟</span><span class="wm" data-m="forget">忘了</span>
    </div>
    <div class="whint">— 点击卡片翻面 —</div>
  </div>
  <div class="wface wback">
    <div class="winner">
      <div class="wbhead"><div class="wbword">${escV(w.word)}</div><div class="wbipa">${escV(w.abbr)}&nbsp;&nbsp;${escV(w.ipa)}</div></div>
      <div class="wrow"><span class="wlab">中文</span><span class="wval">${escV(w.meaning)}</span></div>
      <div class="wrow"><span class="wlab ex">英文</span><span class="wval">${escV(w.en)}</span></div>
      <div class="wrow"><span class="wlab">形态</span><span class="wval">${escV(w.morph)}</span></div>
      <div class="wrow"><span class="wlab ex">例句</span>${exs}</div>
    </div>
    <div class="wflip">— 点击返回 —</div>
  </div>
 </div></div>`;
}
const wgrid=document.getElementById('wgrid');
wgrid.innerHTML=NEWWORDS.map((w,i)=>vcard(w,i)).join('');
function applyWMemo(word){
 const scene=wgrid.querySelector('.wmemo[data-w="'+CSS.escape(word)+'"]');
 if(!scene)return;
 const cur=state.wordMemo[word];
 scene.querySelectorAll('.wm').forEach(el=>{
  el.className='wm'+((cur&&el.dataset.m===cur)?' on-'+cur:'');
 });
}
wgrid.addEventListener('click',e=>{
 const play=e.target.closest('.wplay');
 if(play){speak(play.dataset.wsay,play);return;}
 const mb=e.target.closest('.wm');
 if(mb){const w=mb.parentElement.dataset.w;
  state.wordMemo[w]=(state.wordMemo[w]===mb.dataset.m)?undefined:mb.dataset.m;
  if(!state.wordMemo[w])delete state.wordMemo[w];
  save();applyWMemo(w);renderWordStats();return;}
 const card=e.target.closest('.wcard');
 if(card)card.classList.toggle('flipped');
});

/* ===== STEP4 自然拼读（本课拼读卡片，仿 phonics.html） ===== */
const PHONICS=[{"name": "u_e /juː/", "letter": "u_e", "ipa": "/juː/", "cat": "长元音与元音组合", "sub": "Magic E", "examples": ["use", "cute"], "notes": ["部分为常见词"], "count": 2}];
/* ===== STEP5 短语卡数据（来自「本课新短语」列；本课该列为空，显示空状态，不兜底） ===== */
const PHRASE_CARDS=[{"p": "find out", "cn": "查明；弄清楚", "full": "You will have a teacher to help you find out how to swim. Your teacher will show you what to do.", "e": "🔗"}];
/* ===== STEP6 语法加油站数据（来自「本课新语法」列） ===== */
const GRAMMAR=[{"t": "一般将来时 will", "tag": "一般将来时", "body": "课文例句：<b>You will have a teacher.</b>"}, {"t": "疑问词 how + to do", "tag": "疑问词", "body": "课文例句：<b>find out how to swim（怎样…）</b>"}, {"t": "and 连接并列动作", "tag": "and", "body": "课文例句：<b>You will walk and jump in the water.</b>"}, {"t": "your / you 的用法", "tag": "your", "body": "课文例句：<b>your teacher、float on your back</b>"}, {"t": "动词不定式 to do", "tag": "动词不定式", "body": "课文例句：<b>a teacher to help you（用来帮助你的老师）</b>"}, {"t": "时间顺序词", "tag": "时间顺序词", "body": "课文例句：<b>then、next、soon、some day（表示先后顺序）</b>"}];
function pcard(w,i){
 const exHtml=w.examples.map(e=>`<span class="pex" data-psay="${escV(e)}">${escV(e)}</span>`).join("");
 const noteHtml=w.notes.length?`<div class="wrow"><span class="wlab ex">备注</span><span class="wval">${escV(w.notes.join("；"))}</span></div>`:"";
 return `
 <div class="wscene"><div class="wcard" data-pi="${i}">
  <div class="wface front">
    <div class="wring"><div class="ww pletter">${escV(w.letter)}</div><div class="wi">${escV(w.ipa)}</div></div>
    <div class="wabbr">${escV(w.cat)} · ${escV(w.sub)}</div>
    <div class="wplay" data-psay="${escV(w.examples.slice(0,3).join(", "))}"><span>🔊</span>例词发音</div>
    <div class="wmemo" data-pw="${escV(w.name)}">
      <span class="wm" data-m="know">会</span><span class="wm" data-m="half">半熟</span><span class="wm" data-m="forget">忘了</span>
    </div>
    <div class="whint">— 点击卡片翻面 —</div>
  </div>
  <div class="wface wback">
    <div class="winner">
      <div class="wbhead"><div class="wbword">${escV(w.name)}</div><div class="wbipa">拼读&nbsp;&nbsp;${escV(w.ipa)}</div></div>
      <div class="wrow"><span class="wlab">分类</span><span class="wval">${escV(w.cat)} · ${escV(w.sub)}</span></div>
      <div class="wrow"><span class="wlab ex">例词</span><span class="wval">${exHtml}</span></div>
      ${noteHtml}
      <div class="wrow"><span class="wlab cnt">课文</span><span class="wval">在全部读本正文中累计出现 ${w.count} 次（本课重点练习）</span></div>
    </div>
    <div class="wflip">— 点击返回 —</div>
  </div>
 </div></div>`;
}
const pgrid=document.getElementById('pgrid');
pgrid.innerHTML=PHONICS.length?PHONICS.map((w,i)=>pcard(w,i)).join(''):'<div class="wrong-empty" style="grid-column:1/-1">🌱 本课没有新增自然拼读点（「本课新自然拼读」列为空），直接进入下一步吧。</div>';
function applyPMemo(name){
 const scene=pgrid.querySelector('.wmemo[data-pw="'+CSS.escape(name)+'"]');
 if(!scene)return;
 const cur=state.phMemo[name];
 scene.querySelectorAll('.wm').forEach(el=>{
  el.className='wm'+((cur&&el.dataset.m===cur)?' on-'+cur:'');
 });
}
pgrid.addEventListener('click',e=>{
 const pex=e.target.closest('.pex');
 if(pex){speak(pex.dataset.psay,pex);return;}
 const play=e.target.closest('.wplay');
 if(play){speak(play.dataset.psay,play);return;}
 const mb=e.target.closest('.wm');
 if(mb){const w=mb.parentElement.dataset.pw;
  state.phMemo[w]=(state.phMemo[w]===mb.dataset.m)?undefined:mb.dataset.m;
  if(!state.phMemo[w])delete state.phMemo[w];
  save();applyPMemo(w);renderPhonicsStats();return;}
 const card=e.target.closest('.wcard');
 if(card)card.classList.toggle('flipped');
});

/* ===== STEP5 短语卡渲染（仿 RoadRules_Summary_PS 短语卡模块） ===== */
const pzList=document.getElementById('pzList');
pzList.innerHTML=PHRASE_CARDS.length?PHRASE_CARDS.map(p=>
 `<div class="pz-item"><div class="head"><span>${escV(p.p)}</span><span class="cn">${escV(p.cn)}</span></div>
  <div class="body">例句：${escV(p.full)} <button class="btn sm ghost" data-pzs="${escV(p.full)}">🔊 听例句</button></div>
  <div class="wmemo" data-pz="${escV(p.p)}">
    <span class="wm" data-m="know">会</span><span class="wm" data-m="half">半熟</span><span class="wm" data-m="forget">忘了</span>
  </div></div>`).join('')
 :'<div class="wrong-empty" style="margin-bottom:8px">🌱 本课「本课新短语」列为空，没有新短语卡，直接进入下一步吧。以后该列有内容时会自动生成短语卡。</div>';
pzList.querySelectorAll('.pz-item .head').forEach(h=>h.onclick=()=>h.parentElement.classList.toggle('open'));
pzList.querySelectorAll('[data-pzs]').forEach(b=>b.onclick=()=>speak(b.dataset.pzs,b));
function applyPzMemo(p){
 const scene=pzList.querySelector('.wmemo[data-pz="'+CSS.escape(p)+'"]');
 if(!scene)return;
 const cur=state.pzMemo[p];
 scene.querySelectorAll('.wm').forEach(el=>{
  el.className='wm'+((cur&&el.dataset.m===cur)?' on-'+cur:'');
 });
}
pzList.addEventListener('click',e=>{
 const mb=e.target.closest('.wm');
 if(mb){const p=mb.parentElement.dataset.pz;
  state.pzMemo[p]=(state.pzMemo[p]===mb.dataset.m)?undefined:mb.dataset.m;
  if(!state.pzMemo[p])delete state.pzMemo[p];
  save();applyPzMemo(p);renderPzStats();return;}
});
PHRASE_CARDS.forEach(p=>applyPzMemo(p.p));
/* ===== STEP6 语法加油站渲染（仿 RoadRules_Summary_PS 语法加油站模块） ===== */
const gxList=document.getElementById('gxList');
gxList.innerHTML=GRAMMAR.map((g,i)=>
 `<div class="gx-acc open"><div class="head"><span class="n">${i+1}</span>${escV(g.t)}<span class="chip">${escV(g.tag)}</span></div>
  <div class="body"><div class="gx-rule">${g.body}</div>
   <div class="wmemo" data-gx="${escV(g.t)}">
     <span class="wm" data-m="know">会</span><span class="wm" data-m="half">半熟</span><span class="wm" data-m="forget">忘了</span>
   </div>
  </div></div>`).join('');
gxList.querySelectorAll('.gx-acc .head').forEach(h=>h.onclick=()=>h.parentElement.classList.toggle('open'));
function applyGxMemo(t){
 const scene=gxList.querySelector('.wmemo[data-gx="'+CSS.escape(t)+'"]');
 if(!scene)return;
 const cur=state.gxMemo[t];
 scene.querySelectorAll('.wm').forEach(el=>{
  el.className='wm'+((cur&&el.dataset.m===cur)?' on-'+cur:'');
 });
}
gxList.addEventListener('click',e=>{
 const mb=e.target.closest('.wm');
 if(mb){const t=mb.parentElement.dataset.gx;
  state.gxMemo[t]=(state.gxMemo[t]===mb.dataset.m)?undefined:mb.dataset.m;
  if(!state.gxMemo[t])delete state.gxMemo[t];
  save();applyGxMemo(t);renderGxStats();return;}
});
GRAMMAR.forEach(g=>applyGxMemo(g.t));

/* ===== 复习记录：单词 / 拼读 记忆度统计 ===== */
const MEMO_LABEL={know:['会了','var(--green)'],half:['半熟','var(--orange)'],forget:['忘了','var(--red)']};
function renderWordStats(){
 const g={know:[],half:[],forget:[],none:[]};
 NEWWORDS.forEach(w=>{const v=state.wordMemo[w.word];(g[v]||g.none).push(w);});
 document.getElementById('wmStat').textContent=(NEWWORDS.length-g.none.length)+' / '+NEWWORDS.length;
 let html='';
 for(const k of ['know','half','forget']){
  if(g[k].length) html+=g[k].map(w=>`<div class="wrong-item">
    <button class="spk" data-wsk="${escV(w.word)}" title="听发音">🔊</button>
    <span class="wi-w">${escV(w.word)}</span><span class="wi-cn">${escV(w.meaning)}</span>
    <span class="wi-n" style="background:${MEMO_LABEL[k][1]}">${MEMO_LABEL[k][0]}</span></div>`).join('');
 }
 if(g.none.length) html+=`<div class="wrong-empty">还有 ${g.none.length} 个词未标记：${g.none.map(w=>w.word).join('、')}</div>`;
 const list=document.getElementById('wmList');
 list.innerHTML=html;
 list.querySelectorAll('[data-wsk]').forEach(b=>b.onclick=()=>speak(b.dataset.wsk,b));
}
function renderPhonicsStats(){
 const list=document.getElementById('phList');
 if(!PHONICS.length){
  document.getElementById('phStat').textContent='0 / 0';
  list.innerHTML='<div class="wrong-empty">本课没有新增自然拼读点，无需统计。</div>';
  return;
 }
 const g={know:[],half:[],forget:[],none:[]};
 PHONICS.forEach(w=>{const v=state.phMemo[w.name];(g[v]||g.none).push(w);});
 document.getElementById('phStat').textContent=(PHONICS.length-g.none.length)+' / '+PHONICS.length;
 let html='';
 for(const k of ['know','half','forget']){
  if(g[k].length) html+=g[k].map(w=>`<div class="wrong-item">
    <span class="wi-w">${escV(w.name)}</span><span class="wi-cn">${escV(w.examples.join('、'))}</span>
    <span class="wi-n" style="background:${MEMO_LABEL[k][1]}">${MEMO_LABEL[k][0]}</span></div>`).join('');
 }
 if(g.none.length) html+=`<div class="wrong-empty">还有 ${g.none.length} 个拼读点未标记：${g.none.map(w=>w.name).join('、')}</div>`;
 list.innerHTML=html;
}
function renderPzStats(){
 const list=document.getElementById('pzListStat');
 if(!PHRASE_CARDS.length){
  document.getElementById('pzStat').textContent='0 / 0';
  list.innerHTML='<div class="wrong-empty">本课没有新短语，无需统计。</div>';
  return;
 }
 const g={know:[],half:[],forget:[],none:[]};
 PHRASE_CARDS.forEach(p=>{const v=state.pzMemo[p.p];(g[v]||g.none).push(p);});
 document.getElementById('pzStat').textContent=(PHRASE_CARDS.length-g.none.length)+' / '+PHRASE_CARDS.length;
 let html='';
 for(const k of ['know','half','forget']){
  if(g[k].length) html+=g[k].map(p=>`<div class="wrong-item">
    <span class="wi-w">${escV(p.p)}</span><span class="wi-cn">${escV(p.cn)}</span>
    <span class="wi-n" style="background:${MEMO_LABEL[k][1]}">${MEMO_LABEL[k][0]}</span></div>`).join('');
 }
 if(g.none.length) html+=`<div class="wrong-empty">还有 ${g.none.length} 条短语未标记：${g.none.map(p=>p.p).join('、')}</div>`;
 list.innerHTML=html;
}
function renderGxStats(){
 const list=document.getElementById('gxListStat');
 const g={know:[],half:[],forget:[],none:[]};
 GRAMMAR.forEach(gm=>{const v=state.gxMemo[gm.t];(g[v]||g.none).push(gm);});
 document.getElementById('gxStat').textContent=(GRAMMAR.length-g.none.length)+' / '+GRAMMAR.length;
 let html='';
 for(const k of ['know','half','forget']){
  if(g[k].length) html+=g[k].map(gm=>`<div class="wrong-item">
    <span class="wi-w">${escV(gm.t)}</span><span class="wi-cn">${escV(gm.tag)}</span>
    <span class="wi-n" style="background:${MEMO_LABEL[k][1]}">${MEMO_LABEL[k][0]}</span></div>`).join('');
 }
 if(g.none.length) html+=`<div class="wrong-empty">还有 ${g.none.length} 条语法点未标记：${g.none.map(gm=>gm.t).join('、')}</div>`;
 list.innerHTML=html;
}
NEWWORDS.forEach(w=>applyWMemo(w.word));PHONICS.forEach(w=>applyPMemo(w.name));
renderWordStats();renderPhonicsStats();renderPzStats();renderGxStats();

/* ===== QUIZ ===== */
let qs=[],qi=0,score=0,locked=false,qAnswers=[];
function shuffle(a){a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;}
let quizBank=null;
function startQuiz(bank){quizBank=bank||null;const pool=bank&&bank.length?bank:ALL;
 qs=shuffle(pool).slice(0,Math.min(10,pool.length));qi=0;score=0;qAnswers=[];
 document.getElementById('qStars').textContent='⭐ 0';document.getElementById('qNext').style.display='none';
 document.getElementById('qPrev').style.display='none';showQ();}
function showQ(){locked=false;const q=qs[qi];const listen=qi%2===0;q._listen=listen;
 document.getElementById('qPrev').style.display=qi>0?'inline-block':'none';
 document.getElementById('qNext').style.display=(qAnswers[qi]!==undefined)?'inline-block':'none';
 document.getElementById('qNext').textContent=qi===qs.length-1?'查看成绩 🏆':'下一题 →';
 document.getElementById('qProgress').textContent=`第 ${qi+1} / ${qs.length} 题`;
 document.getElementById('qPrompt').textContent=listen?'🔊 听一听，选出你听到的单词':'🇨🇳 看中文，选出对应的英文';
 document.getElementById('qSub').textContent=listen?'点喇叭播放发音，可以反复听':`正确答案含义：「${q.cn}」`;
 document.getElementById('qAudio').style.display=listen?'inline-block':'none';
 document.getElementById('qFb').textContent='';
 const opts=shuffle([q,...shuffle(ALL.filter(x=>x.w!==q.w)).slice(0,3)]);
 document.getElementById('qOpts').innerHTML=opts.map(o=>`<button class="opt" data-w="${o.w}">${listen?o.w+' <span style="font-size:12pt;color:#999">'+(o.ipa||'')+'</span>':(o.e||'')+' '+o.w}</button>`).join('');
 document.getElementById('qOpts').querySelectorAll('.opt').forEach(b=>b.onclick=()=>answer(b.dataset.w));
 if(listen)setTimeout(()=>speak(q.w),250);}
function playQaudio(){if(qs[qi])speak(qs[qi].w);}
function redoQuestion(){if(qi>=qs.length)return;delete qAnswers[qi];score=qAnswers.filter(x=>x).length;
 document.getElementById('qStars').textContent='⭐ '+score;showQ();}
function answer(w){if(locked)return;locked=true;const q=qs[qi],right=w===q.w;
 qAnswers[qi]=right;score=qAnswers.filter(x=>x).length;
 document.querySelectorAll('#qOpts .opt').forEach(b=>{b.disabled=true;
  if(b.dataset.w===q.w)b.classList.add('correct');else if(b.dataset.w===w)b.classList.add('wrong');});
 const fb=document.getElementById('qFb');
 if(right){fb.style.color='var(--green)';fb.textContent='✅ 答对啦！+1 ⭐';}
 else{
  fb.style.color='var(--red)';fb.textContent=`❌ 正确答案是 ${q.w}（${q.cn}）`;
  const rec=state.wrongs[q.w]||{w:q.w,ipa:q.ipa||'',cn:q.cn,e:q.e||'',n:0,cleared:false};
  rec.n++;rec.cleared=false;rec.last=Date.now();state.wrongs[q.w]=rec;save();renderWrongs();
 }
 document.getElementById('qStars').textContent='⭐ '+score;
 document.getElementById('qNext').style.display='inline-block';
 document.getElementById('qNext').textContent=qi===qs.length-1?'查看成绩 🏆':'下一题 →';}
document.getElementById('qNext').onclick=()=>{
 if(qi<qs.length-1){qi++;showQ();}
 else{const n=qs.length;state.quizzes.push(score/n);save();renderRecord();
  const msg=score===n?'🏆 全部正确！':score>=8?'🏆 几乎全对！':score>=5?'🎉 继续加油！':'💪 还得加把劲啊！';
  document.getElementById('qPrompt').textContent=msg;
  document.getElementById('qSub').textContent=`本次得分：${score} / ${n}`;
  document.getElementById('qOpts').innerHTML='';document.getElementById('qAudio').style.display='none';
  document.getElementById('qNext').style.display='none';
  document.getElementById('qFb').textContent='点「重做这道题」再练一遍';document.getElementById('qPrev').style.display='none';}};
document.getElementById('qPrev').onclick=()=>{if(qi>0){qi--;showQ();}};
startQuiz();

/* ===== RECORD ===== */
function renderRecord(){
 document.getElementById('rTimes').textContent=state.record.times||0;
 document.getElementById('rRetell').textContent=state.record.retell||0;
 const q=state.quizzes||[];
 document.getElementById('rAcc').textContent=q.length?Math.round(q.reduce((a,b)=>a+b,0)/q.length*100)+'%':'—';
}
document.querySelectorAll('.stepper-btn').forEach(b=>b.onclick=()=>{
 const k=b.dataset.r,d=+b.dataset.d;state.record[k]=Math.max(0,(state.record[k]||0)+d);save();renderRecord();});
renderRecord();
document.querySelectorAll('.day-chip').forEach(c=>{
 c.classList.toggle('on',!!state.days[c.dataset.day]);
 c.onclick=()=>{const d=c.dataset.day;state.days[d]=!state.days[d];c.classList.toggle('on',!!state.days[d]);save();};
});

/* ===== 待复习清单 ===== */
function renderWeak(){
 const items=ALLCARD.filter(x=>state.mastery[x.w]==='weak');
 document.getElementById('weakCount').textContent=items.length;
 const list=document.getElementById('weakList');
 if(!items.length){list.innerHTML='<div class="wrong-empty">还没有待复习词。词卡或造句里标"未掌握"的词会出现在这里。</div>';return;}
 list.innerHTML=items.map(x=>`<div class="wrong-item">
   <button class="spk" data-wk="${x.w}" title="听发音">🔊</button>
   <span class="wi-w">${x.w}</span><span class="wi-ipa">${x.ipa||''}</span>
   <span class="wi-cn">${x.cn||''}</span>
   <button class="icon-btn" style="width:26px;height:26px;font-size:12pt;background:var(--green)" data-markknown="${x.w}" title="已掌握，移出">✓</button>
 </div>`).join('');
 list.querySelectorAll('[data-wk]').forEach(b=>b.onclick=()=>speak(b.dataset.wk,b));
 list.querySelectorAll('[data-markknown]').forEach(b=>b.onclick=()=>{state.mastery[b.dataset.markknown]='known';save();renderWeak();});
}
renderWeak();
document.getElementById('playWeak').onclick=async()=>{
 const items=ALLCARD.filter(x=>state.mastery[x.w]==='weak');
 if(!items.length){alert('还没有待复习词。');return;}
 stopSpeak();for(const x of items){await speak(x.w);await new Promise(r=>setTimeout(r,200));}
};
document.getElementById('clearWeak').onclick=()=>{
 if(!confirm('清除所有"未掌握"标记吗？'))return;
 for(const k in state.mastery)if(state.mastery[k]==='weak')delete state.mastery[k];
 save();renderWeak();
};

/* ===== 错题本 ===== */
function renderWrongs(){
 const items=Object.values(state.wrongs).filter(x=>!x.cleared).sort((a,b)=>b.n-a.n);
 document.getElementById('wrongCount').textContent=items.length;
 const list=document.getElementById('wrongList');
 if(!items.length){list.innerHTML='<div class="wrong-empty">🎉 目前没有错题！小测答错的词会自动收进这里。</div>';return;}
 list.innerHTML=items.map(x=>`<div class="wrong-item">
   <button class="spk" data-wr="${x.w}" title="听发音">🔊</button>
   <span class="wi-w">${x.w}</span><span class="wi-ipa">${x.ipa||''}</span>
   <span class="wi-cn">${x.cn||''}</span><span class="wi-n">错 ${x.n} 次</span>
   <button class="icon-btn" style="width:26px;height:26px;font-size:12pt;background:var(--green)" data-clear="${x.w}" title="已掌握，移出">✓</button>
 </div>`).join('');
 list.querySelectorAll('[data-wr]').forEach(b=>b.onclick=()=>speak(b.dataset.wr,b));
 list.querySelectorAll('[data-clear]').forEach(b=>b.onclick=()=>{
  const r=state.wrongs[b.dataset.clear];if(r){r.cleared=true;save();renderWrongs();}
 });
}
document.getElementById('redoWrong').onclick=()=>{
 const items=Object.values(state.wrongs).filter(x=>!x.cleared);
 if(!items.length){alert('错题本是空的，先去做几道小测题吧！');return;}
 showStep(7);startQuiz(items);
};
document.getElementById('clearWrong').onclick=()=>{
 if(confirm('确定清空整个错题本吗？')){state.wrongs={};save();renderWrongs();}
};
renderWrongs();

document.getElementById('resetAll').onclick=async()=>{
 if(!confirm('确定清除本书所有复习记录吗？本机和文件里本课的这一行都会删除。'))return;
 localStorage.removeItem(LS);
 if(fileHandle){try{await removeLessonRow(fileHandle);}catch(e){}}
 location.reload();
};


/* ===== 复习记录文件（JSONL，每本书一行；file:// 下经用户授权读写） ===== */
const LESSON_KEY = decodeURIComponent((location.pathname.split('/').pop()||'').replace(/\.html$/i,''));
const IDB_NAME='rr_review_file_store', IDB_KEY='review_jsonl';
const statusEl=document.getElementById('syncStatus');
function setSyncStatus(msg){if(statusEl)statusEl.textContent=msg;}

function idbOpen(){
 return new Promise((res,rej)=>{
  const rq=indexedDB.open(IDB_NAME,1);
  rq.onupgradeneeded=()=>{try{rq.result.createObjectStore('handles');}catch(e){}};
  rq.onsuccess=()=>res(rq.result);
  rq.onerror=()=>rej(rq.error);
 });
}
async function idbSetHandle(h){
 const db=await idbOpen();
 return new Promise((res,rej)=>{
  const tx=db.transaction('handles','readwrite');
  tx.objectStore('handles').put(h,IDB_KEY);
  tx.oncomplete=()=>res();tx.onerror=()=>rej(tx.error);
 });
}
async function idbGetHandle(){
 try{
  const db=await idbOpen();
  return await new Promise((res,rej)=>{
   const tx=db.transaction('handles','readonly');
   const rq=tx.objectStore('handles').get(IDB_KEY);
   rq.onsuccess=()=>res(rq.result||null);rq.onerror=()=>rej(rq.error);
  });
 }catch(e){return null;}
}

/* 权限判断只做 query，绝不在这里 requestPermission：
   file:// 下对本地文件句柄调用 requestPermission 会直接失败，
   而 showSaveFilePicker 本身就是授权动作，选中后即可读写。 */
async function hasPerm(h,mode){
 try{ return (await h.queryPermission({mode:mode}))==='granted'; }
 catch(e){ return false; }
}
function isPermErr(e){
 const n=e&&e.name;
 return n==='NotAllowedError'||n==='SecurityError'||n==='InvalidStateError'||/permission|denied/i.test((e&&e.message)||'');
}
async function readRows(h){
 /* 直接 IO：读得到即权限有效；失败交给上层提示重新连接 */
 const file=await h.getFile();
 const text=await file.text();
 return text.split(/\r?\n/).filter(l=>l.trim()).map(l=>{try{return JSON.parse(l);}catch(e){return null;}}).filter(Boolean);
}
async function writeRows(h,rows){
 const w=await h.createWritable();
 await w.write(rows.map(r=>JSON.stringify(r)).join('\n')+'\n');
 await w.close();
}
/* 在用户点击手势内取一个可读写句柄：权限有效则复用，否则弹 picker 重选同一文件 */
async function ensureHandle(){
 if(fileHandle && await hasPerm(fileHandle,'readwrite')) return fileHandle;
 const h=await showSaveFilePicker({
  suggestedName:'复习记录.jsonl',
  types:[{description:'复习记录文件',accept:{'text/plain':['.jsonl','.txt','.json']}}]
 });
 fileHandle=h;
 try{await idbSetHandle(h);}catch(e){}
 return h;
}
/* 整体序列化 state（含 steps/days/record/wrongs/mastery/quizzes/wordMemo/phMemo/pzMemo/gxMemo/fillAnswers），未来加字段也不漏 */
function rowFromState(){
 let rate=null;try{rate=localStorage.getItem(LS+'_rate');}catch(e){}
 return {lesson:LESSON_KEY,ts:Date.now(),state:JSON.parse(JSON.stringify(state)),rate:rate};
}
function mergeRowIntoState(row){
 if(row && row.state){
  try{
   const src=(typeof row.state==='string')?JSON.parse(row.state):row.state;
   if(src && typeof src==='object') state=src;
  }catch(e){}
 }
 /* 结构守卫：保证各模块字段存在，避免旧文件/缺字段报错 */
 state.steps=state.steps||{};state.days=state.days||{};
 state.record=state.record||{times:0,retell:0};state.wrongs=state.wrongs||{};state.mastery=state.mastery||{};
 state.quizzes=state.quizzes||[];state.wordMemo=state.wordMemo||{};state.phMemo=state.phMemo||{};state.pzMemo=state.pzMemo||{};state.gxMemo=state.gxMemo||{};state.fillAnswers=state.fillAnswers||{};
 migrateDays();
 localStorage.setItem(LS,JSON.stringify(state));
 if(row && row.rate!=null){try{localStorage.setItem(LS+'_rate',row.rate);}catch(e){}}
}
async function syncToFile(){
 if(!fileHandle)return;
 try{
  const rows=await readRows(fileHandle);
  const row=rowFromState();
  const idx=rows.findIndex(r=>r&&r.lesson===LESSON_KEY);
  if(idx>=0)rows[idx]=row;else rows.push(row);
  await writeRows(fileHandle,rows);
  setSyncStatus('已保存到文件 · '+new Date().toLocaleTimeString('zh-CN',{hour12:false}));
 }catch(e){
  setSyncStatus(isPermErr(e)?'保存失败：请点「连接 / 新建文件」重新选择同一文件':('保存失败：'+(e&&e.message||e)));
 }
}
function queueSync(){
 if(!fileHandle)return;
 clearTimeout(__syncTimer);
 __syncTimer=setTimeout(syncToFile,1200);
}
async function removeLessonRow(h){
 const rows=await readRows(h);
 await writeRows(h,rows.filter(r=>!(r&&r.lesson===LESSON_KEY)));
}
function applyAndReload(row){
 mergeRowIntoState(row);
 try{sessionStorage.setItem('__rr_file_restored','1');}catch(e){}
 location.reload();
}
async function autoRestore(h){
 h=h||fileHandle;
 if(!h)return;
 try{
  /* 页面加载无用户手势，不能调 requestPermission；仅当权限仍有效时才读回 */
  if(!await hasPerm(h,'readwrite'))return;
  const rows=await readRows(h);
  const row=rows.find(r=>r&&r.lesson===LESSON_KEY);
  if(row)applyAndReload(row);
 }catch(e){}
}
async function connectFile(){
 if(!window.showSaveFilePicker){setSyncStatus('当前浏览器不支持文件读写，请用 Edge / Chrome 打开本文件');return;}
 try{
  /* picker 处于用户手势中，选中即获授权，直接读，不要再 requestPermission */
  const h=await showSaveFilePicker({
   suggestedName:'复习记录.jsonl',
   types:[{description:'复习记录文件',accept:{'text/plain':['.jsonl','.txt','.json']}}]
  });
  fileHandle=h;
  try{await idbSetHandle(h);}catch(e){}
  setSyncStatus('已连接：'+h.name+' · 正在读取…');
  const rows=await readRows(h);
  const row=rows.find(r=>r&&r.lesson===LESSON_KEY);
  if(row){applyAndReload(row);}
  else{setSyncStatus('已连接：'+h.name+' · 本课暂无记录，点「立即保存」写入第一行');}
 }catch(e){
  if(e && e.name==='AbortError'){setSyncStatus('已取消连接');}
  else{setSyncStatus('连接失败：'+(e&&e.message||e));}
 }
}
async function restoreFromFile(){
 if(!window.showSaveFilePicker){setSyncStatus('当前浏览器不支持文件读写，请用 Edge / Chrome 打开本文件');return;}
 try{
  /* 若记住的句柄权限失效，在用户手势里重弹 picker 重选同一文件 */
  const h=await ensureHandle();
  const rows=await readRows(h);
  const row=rows.find(r=>r&&r.lesson===LESSON_KEY);
  if(!row){setSyncStatus('文件中还没有本课的复习记录');return;}
  applyAndReload(row);
 }catch(e){
  if(e&&e.name==='AbortError'){setSyncStatus('已取消选择');return;}
  setSyncStatus(isPermErr(e)?'读取失败：请点「连接 / 新建文件」重新选择同一文件':('读取失败：'+(e&&e.message||e)));
 }
}
document.getElementById('syncConnect').onclick=connectFile;
/* 保存/读回都走 ensureHandle：权限失效时借用户手势重弹 picker，避免死循环 */
document.getElementById('syncSave').onclick=async()=>{
 try{ await ensureHandle(); await syncToFile(); }
 catch(e){
  if(e&&e.name==='AbortError'){setSyncStatus('已取消选择');return;}
  setSyncStatus('保存失败：'+(e&&e.message||e));
 }
};
document.getElementById('syncRestore').onclick=restoreFromFile;

/* 页面加载：若已连接过文件且已授权，先从文件反读覆盖本机，再渲染（一次，避免 reload 循环） */
(async function(){
 const h=await idbGetHandle();
 if(!h)return;
 fileHandle=h;
 const ok=await hasPerm(h,'readwrite');
 setSyncStatus('已记住文件：'+(h.name||'复习记录.jsonl')+(ok?' · 自动同步中':' · 点「保存 / 读回」时重选同一文件即可'));
 try{
  if(sessionStorage.getItem('__rr_file_restored'))return;
 }catch(e){}
 await autoRestore(h);
})();

