import gsap from 'gsap'
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)]
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches; if(calm)gsap.globalTimeline.timeScale(60)
const tall=()=>matchMedia('(max-aspect-ratio:4/5)').matches
const wait=s=>new Promise(r=>gsap.delayedCall(s,r)), img=u=>`./img/${u}.webp`
const load=u=>{const i=new Image();i.alt='';i.src=img(u);return i}
const spring='elastic.out(1.1,.36)'

/* ---- the story ---- */
const STEPS=[
 {tab:'Bag',time:[5,30,'pm'],c:'#ffd12e',wall:'#ff9440',type:'#8f1d14',on:'#1c1a3a',deep:'#a8480a',sun:1,lamp:0},
 {tab:'Pencil',time:[6,15,'pm'],c:'#ffb3d0',wall:'#0a7c50',type:'#ffd64a',on:'#ffffff',deep:'#064a30',sun:.7,lamp:0},
 {tab:'Tin',time:[7,0,'pm'],c:'#a9d4ff',wall:'#ff86b4',type:'#d8261a',on:'#1c1a3a',deep:'#b03a6b',sun:.4,lamp:.1},
 {tab:'Books',time:[7,45,'pm'],c:'#ffb27a',wall:'#0b6a78',type:'#ffc20e',on:'#ffffff',deep:'#063c45',sun:.1,lamp:.35},
 {tab:'Check',time:[8,30,'pm'],c:'#c9b8ff',wall:'#43257e',type:'#ff9ec4',on:'#ffffff',deep:'#201043',sun:0,lamp:.45},
 {tab:'Pack',time:[9,0,'pm'],c:'#ff9a94',wall:'#6b1233',type:'#ffc20e',on:'#ffffff',deep:'#33061a',sun:0,lamp:.6},
 {tab:'Go',time:[7,0,'am'],c:'#fff6e0',wall:'#ffc420',type:'#d8261a',on:'#1c1a3a',deep:'#a87400',sun:1,lamp:0}]
/* array order = what lies on top in the tin. w,g = rupees, grams; at:'side' goes next to the tin, not in it */
const T=[
 {id:'clipboard',n:'Exam clipboard',w:160,g:310,at:'side'},{id:'protractor',n:'Protractor',w:40,g:14,f:0},{id:'square',n:'Set square',w:40,g:9,f:1},{id:'ruler',n:'Ruler',w:35,g:18,f:2},{id:'sharpener',n:'Sharpener',w:30,g:14,f:7},{id:'ink',n:'Ink',w:120,g:95},{id:'compass',n:'Compass',w:140,g:52,f:3},
 {id:'glue',n:'Glue stick',w:45,g:30},{id:'brush',n:'Paintbrush',w:40,g:8},{id:'pencil',n:'Pencil',w:25,g:5},{id:'red',n:'Red crayon',w:10,g:6},{id:'blue',n:'Blue crayon',w:10,g:6},{id:'green',n:'Green crayon',w:10,g:6},
 {id:'pen',n:'Fountain pen',w:180,g:21,f:5},{id:'coin',n:'Samosa money',w:0,g:7,f:8},{id:'eraser',n:'Eraser',w:15,g:22,f:6}]
const by=id=>T.find(t=>t.id===id)
const BAG=1450,TIN=240,GBAG=620,GTIN=186
/* shelf, class list, exercise books (more = offered, not on the list), and what one book costs and weighs */
const CLASS=[
 {n:'Class 1',line:'Crayons, rhymes and the lightest bag they will ever carry.',shelf:['red','blue','green','brush','glue','eraser','sharpener','coin'],books:['Maths','English','Nepali','Rhymes','Drawing'],more:[],pb:60,gb:120,
  neat:'All covered. Expect stickers by Monday.',bye:'Whoever finds the coin buys the samosas.'},
 {n:'Class 6',line:'The first geometry set. Mind the pointy end.',shelf:['protractor','square','ruler','compass','eraser','sharpener','coin'],books:['Maths','Science','English','Nepali'],more:['Art'],pb:90,gb:210,
  neat:'All covered. They will stay this neat until about Wednesday.',bye:'Whoever finds the coin buys the samosas.'},
 {n:'Class 10',line:'Real ink, six subjects and exams at the end of it.',shelf:['pen','ink','clipboard','ruler','compass','square','eraser','coin'],books:['Maths','Science','English','Nepali','Accounts','Computer'],more:[],pb:120,gb:260,
  neat:'All six covered. That is one way to put off revising.',bye:'Do not panic. Read it again. Buy a samosa.'}]
CLASS.forEach(c=>c.need=c.shelf.filter(i=>i!=='coin'))
const COL={yellow:'#ffc20e',red:'#d8261a',blue:'#1f49c6',pink:'#ff7fae'}
const st={name:'',cls:1,col:'yellow',turn:0,stamped:false,tin:new Set(),books:new Set(),packed:0,rung:false}
const who=()=>st.name||'You', C=()=>CLASS[st.cls], need=()=>C().need
const total=()=>BAG+TIN+25+T.reduce((a,t)=>a+(t.id!=='pencil'&&st.tin.has(t.id)?t.w:0),0)+st.books.size*C().pb
const rs=n=>'Rs '+n.toLocaleString('en-IN')
let cur=0,seen=0
const live=t=>$('#live').textContent=t

/* ---- sound: off until asked for ---- */
let ac,sound=false
const ctx=()=>{ac??=new (window.AudioContext||window.webkitAudioContext)();ac.resume();return ac}
function thud(g=20){if(!sound)return;const a=ctx(),t=a.currentTime,o=a.createOscillator(),v=a.createGain();o.frequency.setValueAtTime(g>100?120:300-g,t);o.frequency.exponentialRampToValueAtTime(g>100?48:130,t+.09);v.gain.setValueAtTime(.35,t);v.gain.exponentialRampToValueAtTime(.001,t+.16);o.connect(v).connect(a.destination);o.start(t);o.stop(t+.2)}
function bell(){try{const a=ctx(),t=a.currentTime;for(let k=0;k<14;k++)[1480,2210,3170].forEach((f,i)=>{const o=a.createOscillator(),v=a.createGain(),s=t+k*.085;o.type='triangle';o.frequency.value=f;v.gain.setValueAtTime(.09/(i+1),s);v.gain.exponentialRampToValueAtTime(.0008,s+(k===13?1.4:.16));o.connect(v).connect(a.destination);o.start(s);o.stop(s+1.5)})}catch{}}
$('#snd').onclick=e=>{sound=!sound;e.target.setAttribute('aria-pressed',sound);e.target.textContent=sound?'Sound on':'Sound off';thud(20)}

/* ---- frame: tabs, clock, wall ---- */
$('nav ol').innerHTML=STEPS.map((s,i)=>`<li><button type="button" data-i="${i}" style="--c:${s.c}">${s.tab}</button></li>`).join('')
const tabs=$$('nav button');$('nav ol').onclick=e=>{const b=e.target.closest('button');if(b&&!b.disabled)go(+b.dataset.i)}
const clk={m:17.5*60};const tick=()=>{const m=clk.m%1440,h=Math.floor(m/60),mm=Math.floor(m%60);$('.hh').setAttribute('transform',`rotate(${m/2} 20 20)`);$('.mh').setAttribute('transform',`rotate(${m*6} 20 20)`);$('.clock span').textContent=`${(h+11)%12+1}:${String(mm).padStart(2,'0')} ${h<12?'am':'pm'}`}
const money={v:0},setTotal=()=>{const t=seen?total():0;gsap.to(money,{v:t,duration:.5,onUpdate:()=>$('.total').textContent=money.v?rs(Math.round(money.v)):''})}
const names=()=>{$$('.n').forEach(e=>{e.textContent=st.name;e.style.scale=st.name.length>8?.78:1})}
const mark=()=>tabs.forEach((t,i)=>{t.disabled=i>seen||st.rung;i===cur?t.setAttribute('aria-current','step'):t.removeAttribute('aria-current')})
let moving=false
async function go(i,first){
  if(moving||(i===cur&&!first))return; moving=true; const s=STEPS[i],a=$('#s'+cur),b=$('#s'+i),d=i>cur?1:-1
  if(!first)seen=Math.max(seen,i); cur=i; mark(); document.body.dataset.s=i; enter[i]?.()
  const [h,m,p]=s.time; let to=(h%12+(p==='pm'?12:0))*60+m; if(i===6)to+=1440; 
  gsap.to(clk,{m:to,duration:first?0:i===6?2.6:1,ease:'power2.inOut',onUpdate:tick,onComplete:()=>{tick()}})
  gsap.to(document.documentElement,{'--wall':s.wall,'--type':s.type,'--on':s.on,'--deep':s.deep,'--sun':s.sun,'--lamp':s.lamp,duration:first?0:i===6?2.2:.8,ease:'power1.inOut'}); $('meta[name=theme-color]').content=s.wall
  if(!first){await gsap.to(a,{xPercent:-22*d,opacity:0,duration:.32,ease:'power2.in'});a.hidden=true;gsap.set(a,{clearProps:'all'})}
  b.hidden=false; gsap.set(b,{clearProps:'all'}); 
  const g=$$('.giant b',b);if(g.length)gsap.from(g,{yPercent:-130,duration:.8,stagger:.09,ease:'back.out(1.5)'})
  gsap.from([$('.say',b),$('.do',b)],{y:46,opacity:0,duration:.55,stagger:.08,ease:'back.out(1.4)'}); show[i]?.(first); setTotal()
  if(!first)$('h1,h2',b).focus({preventScroll:true}); moving=false
}
$$('[data-next]').forEach(b=>b.onclick=()=>go(cur+1))
$('.logo').onclick=e=>{e.preventDefault();if(!st.rung)go(0)}

/* ---- 0 the bag ---- */
$('.cls').innerHTML=CLASS.map((c,i)=>`<button type="button" data-i="${i}" aria-pressed="${i===st.cls}">${c.n}</button>`).join('')
$('.cls').onclick=e=>{const b=e.target.closest('button');if(!b)return;st.cls=+b.dataset.i;$$('.cls button').forEach((x,i)=>x.setAttribute('aria-pressed',i===st.cls));fit()}
/* a new class means a new list: put back what it does not use */
function fit(){st.tin.forEach(i=>{if(i!=='pencil'&&!C().shelf.includes(i)){st.tin.delete(i);lay.get(i).style.visibility='hidden'}});st.books.forEach(b=>{if(![...C().books,...C().more].includes(b))st.books.delete(b)});$('#s0 .hint').textContent=C().line;live(C().line);setTotal()}
const sway=(el,k=1)=>gsap.fromTo(el,{rotation:7*k},{rotation:0,duration:2.4,ease:'elastic.out(1.2,.22)',overwrite:true})
$('#name').oninput=e=>{st.name=e.target.value.trim();st.stamped=false;names();sway($('#s0 .swing'),.28)}
$('#who').onsubmit=e=>{e.preventDefault();if(!st.name){$('#name').focus();sway($('#s0 .swing'),1.4);live('Type a first name for the label.');$('#name').placeholder='Name first, please';return}go(1)}
$$('.swing').forEach(s=>{let x0=null;s.onpointerdown=e=>{x0=e.clientX;s.setPointerCapture(e.pointerId)};s.onpointermove=e=>{if(x0!=null)gsap.set(s,{rotation:Math.max(-24,Math.min(24,-(e.clientX-x0)*.09))})};s.onpointerup=s.onpointercancel=()=>{if(x0==null)return;x0=null;gsap.to(s,{rotation:0,duration:2.6,ease:'elastic.out(1.2,.2)'})}})

/* ---- 1 the pencil ---- */
const N=24,cv=$('canvas'),cx=cv.getContext('2d'),sets={};let want=0
const frames=c=>sets[c]??=[...Array(N)].map((_,i)=>{const m=load(`sh_${c}_${String(i).padStart(2,'0')}`);m.decode().then(()=>{m.ok=1;if(c===st.col)drawS()}).catch(()=>{});return m})
function drawS(){const f=frames(st.col);let i=want;while(i>=0&&!f[i].ok)i--;if(i<0)return;cx.clearRect(0,0,1520,848);cx.drawImage(f[i],0,0,1520,848)}
const own=$('.own'),gold=$('.gold'),stamp=$('.stamp'),turn=$('#turn'),h1=$('#s1 .hint')
$('.col').innerHTML=Object.entries(COL).map(([k,c])=>`<button type="button" data-c="${k}" aria-label="${k[0].toUpperCase()+k.slice(1)}" aria-pressed="${k===st.col}" style="--c:${c}"></button>`).join('')
$('.col').onclick=e=>{const b=e.target.closest('button');if(!b)return;st.col=b.dataset.c;$$('.col button').forEach(x=>x.setAttribute('aria-pressed',x===b));$('img',own).src=img('i_pencil_'+st.col);frames(st.col);drawS();if(st.turn>=100&&!st.stamped)gsap.fromTo(own,{y:-20},{y:0,duration:.6,ease:spring})}
function pencil(now){const done=st.turn>=100;turn.value=st.turn;turn.disabled=done;$('.tl').textContent=done?'Sharp enough':'Turn the pencil'
  gold.innerHTML='';[...(st.stamped?st.name:'')].forEach(c=>{const b=document.createElement('b');b.textContent=c===' '?'\u00a0':c;gold.append(b)})
  own.style.visibility=done?'visible':'hidden';cv.style.visibility=done?'hidden':'visible';stamp.disabled=!done;stamp.textContent=st.stamped?'Drop it in the tin':'Stamp the name'
  h1.textContent=st.stamped?`${st.name}, in gold. Nobody can borrow it by accident.`:done?'One long shaving. Now put the name on it.':'Pick a colour, then turn it in the sharpener.'
  want=Math.round(st.turn/100*(N-1));drawS()}
turn.oninput=()=>{st.turn=+turn.value;want=Math.round(st.turn/100*(N-1));drawS();if(st.turn>=100){pencil();thud(10);live('Pencil sharpened');gsap.fromTo(own,{x:innerWidth*.12},{x:0,duration:.8,ease:spring});stamp.focus({preventScroll:true})}}
stamp.onclick=async()=>{if(st.stamped)return go(2);st.stamped=true;pencil();stamp.disabled=true
  $$('b',gold).forEach((b,i)=>gsap.from(b,{scale:4,opacity:0,duration:.16,delay:i*.12,ease:'power3.in',onComplete:()=>{thud(30);gsap.fromTo(own,{y:5},{y:0,duration:.3,ease:spring})}}))
  await wait(st.name.length*.12+.3);stamp.disabled=false;stamp.focus({preventScroll:true})}

/* ---- 2 the tin ---- */
const tin=$('.tin'),shelf=$('.shelf'),lay=new Map()
const pic=t=>img('boxfly_'+(t.f??t.id))
T.forEach(t=>{const m=new Image();m.alt='';m.style.visibility='hidden';tin.append(m);lay.set(t.id,m);if(t.at==='side')tin.append(load('box_0'))})
const front=load('box_0');front.className='front';tin.append(front) // the front wall again, over everything inside
function drawShelf(){shelf.innerHTML=C().shelf.map(by).map(t=>{lay.get(t.id).src=pic(t);return `<li><button type="button" data-id="${t.id}"><img src="${img('i_'+t.id)}" alt=""><span>${t.n}<small>${t.w?rs(t.w):'from home'}</small></span></button></li>`}).join('');shelfState()}
const tinText=()=>{const miss=need().filter(i=>!st.tin.has(i)).length;$('#s2 .hint').textContent=miss?`${st.name}'s pencil is in. Tap or drag the rest. ${miss} still on the ${C().n} list.`:st.tin.has('coin')?'That is the whole list, and samosa money too.':'That is the whole list. Samosa money is up to you.'}
function shelfState(){$$('button',shelf).forEach(b=>{const id=b.dataset.id,on=st.tin.has(id);b.setAttribute('aria-pressed',on);b.parentNode.classList.toggle('need',!on&&need().includes(id))});tinText();setTotal()}
function drop(id,quiet){const t=by(id),m=lay.get(id),k=Math.min(1,t.g/40);st.tin.add(id);m.style.visibility='visible';if(quiet)return
  gsap.killTweensOf(m);if(t.at){gsap.fromTo(m,{x:tin.offsetWidth*.6,y:0,rotation:9},{x:0,rotation:0,duration:.5,ease:'back.out(1.2)'});gsap.delayedCall(.2,()=>thud(150));live(t.n+' beside the tin');return}
  gsap.timeline().fromTo(m,{y:-tin.offsetHeight*.75,rotation:id.length%2?14:-14,scale:1.2},{y:0,rotation:0,scale:1,duration:.38-.08*k,ease:'power2.in'}).add(()=>{thud(t.g);gsap.timeline().to(tin,{y:7+10*k,duration:.06}).to(tin,{y:0,duration:.7,ease:spring})}).to(m,{y:-7,duration:.08}).to(m,{y:0,duration:.12});live(t.n+' in the tin')}
function out(id){const m=lay.get(id);st.tin.delete(id);gsap.killTweensOf(m);gsap.to(m,{...(by(id).at?{x:tin.offsetWidth*.6}:{y:-tin.offsetHeight*.7}),rotation:12,duration:.3,ease:'power2.in',onComplete:()=>{m.style.visibility='hidden';gsap.set(m,{clearProps:'transform'})}});live(by(id).n+' taken out')}
const toggle=id=>{st.tin.has(id)?out(id):drop(id);shelfState()}
/* tap or drag from the shelf */
let hold=null
shelf.addEventListener('pointerdown',e=>{const b=e.target.closest('button');if(!b||e.button||st.tin.has(b.dataset.id))return;hold={b,x:e.clientX,y:e.clientY,g:null};b.setPointerCapture(e.pointerId)})
shelf.addEventListener('pointermove',e=>{if(!hold)return;const dx=e.clientX-hold.x,dy=e.clientY-hold.y;if(!hold.g){if(Math.hypot(dx,dy)<8)return;const s=$('img',hold.b),r=s.getBoundingClientRect();const g=hold.g=s.cloneNode();g.className='held';Object.assign(g.style,{left:r.left+'px',top:r.top+'px',width:r.width+'px'});document.body.append(g);s.style.opacity=.15}
  gsap.set(hold.g,{x:dx,y:dy,rotation:dx*.03,scale:1.5})})
let skip=false
const end=e=>{if(!hold)return;const {b,g}=hold;hold=null;if(!g)return;skip=true;setTimeout(()=>skip=false,60);const r=tin.getBoundingClientRect(),s=$('img',b);s.style.opacity='';const inside=e.type==='pointerup'&&e.clientX>r.left+r.width*.1&&e.clientX<r.right-r.width*.1&&e.clientY>r.top&&e.clientY<r.bottom
  if(inside){g.remove();toggle(b.dataset.id)}else gsap.to(g,{x:0,y:0,rotation:0,scale:1,duration:.35,ease:'back.out(1.4)',onComplete:()=>g.remove()})}
shelf.addEventListener('pointerup',end);shelf.addEventListener('pointercancel',end)
shelf.addEventListener('click',e=>{const b=e.target.closest('button');if(b&&!skip)toggle(b.dataset.id)})

/* ---- 3 the books ---- */
const books=$('.books')
const lbl=b=>`<span class="lbl" aria-hidden="true"><span class="ln" style="--b:55%"></span><span style="--b:34.5%" data-t="${C().n.replace('Class ','')}"></span><span style="--b:14%" data-t="${b}"></span></span>`
const fillN=r=>$$('.ln',r).forEach(e=>e.dataset.t=st.name)
const kraft=b=>`<img class="l" src="${img('k_kraft')}" alt=""><img class="r" src="${img('k_kraft')}" alt="">${lbl(b)}`
function drawBooks(){const list=C().books;books.dataset.n=list.length+C().more.length;books.innerHTML=[...list,...C().more].map(b=>`<li><button type="button" data-b="${b}" aria-pressed="${st.books.has(b)}" aria-label="${b}${list.includes(b)?', on the list':''}"><img src="${img('k_'+b.toLowerCase())}" alt="">${st.books.has(b)?kraft(b):''}</button></li>`).join('');fillN(books);bookText()}
const bookText=()=>{const miss=C().books.filter(b=>!st.books.has(b));$('#s3 .hint').textContent=miss.length?`Brown paper, one label each. Tap a book to cover it. ${C().n} needs ${miss.join(', ').replace(/, ([^,]*)$/,' and $1')}.`:C().neat}
books.onclick=e=>{const b=e.target.closest('button');if(!b)return;const n=b.dataset.b,on=!st.books.has(n);on?st.books.add(n):st.books.delete(n);b.setAttribute('aria-pressed',on);bookText();setTotal()
  if(on){b.insertAdjacentHTML('beforeend',kraft(n));fillN(b);const [l,r]=[$('.l',b),$('.r',b)],t=$('.lbl',b)
    gsap.timeline().set(b,{perspective:900}).fromTo(l,{scaleX:0,transformOrigin:'5% 50%',filter:'brightness(.6)'},{scaleX:1,filter:'brightness(1)',duration:.3,ease:'power2.inOut'}).fromTo(r,{scaleX:0,transformOrigin:'93% 50%',filter:'brightness(.6)'},{scaleX:1,filter:'brightness(1)',duration:.3,ease:'power2.inOut'},.2).add(()=>{thud(90);gsap.fromTo(b,{scale:.95},{scale:1,duration:.6,ease:spring})}).fromTo(t,{opacity:0,clipPath:'inset(0 100% 0 0)'},{opacity:1,clipPath:'inset(0 0% 0 0)',duration:.5})
  }else{const k=$$('.l,.r',b),t=$('.lbl',b);t.remove();gsap.to(k,{scaleX:0,duration:.25,onComplete:()=>k.forEach(x=>x.remove())})}}

/* ---- 4 the check: everything laid out from above ---- */
/* where each class's things lie: x y w turn, then the same for phones (percent of the board) */
const L=[
 {brush:[38,17,64,0,37,19,66],coin:[86,18,12,0,86,20,14],red:[18,30,28,0,18,31,30],blue:[49,30,28,0,50,31,30],green:[80,30,28,0,82,31,30],glue:[21,45,36,0,20,46,34],eraser:[55,45,21,0,55,46,22],sharpener:[84,45,14,0,84,46,16]},
 {ruler:[26,18,48,0,26,20,46],eraser:[64,18,17,0,62,20,17],sharpener:[80,18,11.5,0,75,20,12],coin:[93,18,9,0,92,20,9],protractor:[21,39,36,0,20,41,34],square:[54,39,24,0,53,41,23],compass:[82,39,11.5,0,82,41,10]},
 {ruler:[24,17,44,0,24,18,44],eraser:[57,17,15,0,56,18,15],coin:[70,17,8,0,71,18,9],clipboard:[88,31,24,3,88,29,22],square:[12,42,21,0,12,37,20],compass:[30,42,10,0,30,37,8],ink:[47,42,20,0,47,37,17],pen:[66,42,30,-62,66,37,24]}]
const board=$('.lay')
function drawLay(){const miss=[],put=(k,n,src,on,[x,y,w,r=0,mx=x,my=y,mw=w],extra='')=>`<li class="${on?'':'no'}" style="--x:${x}%;--y:${y}%;--w:${w}%;--r:${r}deg;--mx:${mx}%;--my:${my}%;--mw:${mw}%"><button type="button" data-k="${k}" data-n="${n}" aria-pressed="${on}" aria-label="${n}, ${on?'packed':'missing, tap to add'}"><img src="${img(src)}" alt="">${extra}</button></li>`
  const show=C().shelf.map(by),bk=[...C().books,...C().more].filter(b=>st.books.has(b)||C().books.includes(b)),n=bk.length,wide=n>5?16.2:n>4?19.5:23
  const bx=(i,m)=>m&&n>5?[50+(i%3-1)*30,i<3?61:86,20]:[50+(i-(n-1)/2)*(wide+.4),n>5?77:75,wide]
  let h=`<li style="--x:46%;--y:6%;--w:86%;--mx:50%;--my:6%;--mw:92%"><img src="${img('i_pencil_'+st.col)}" alt="${st.col} pencil"></li>`
  h+=show.map(t=>put(t.id,t.n,'i_'+t.id,st.tin.has(t.id),L[st.cls][t.id])).join('')
  h+=bk.map((b,i)=>put('b:'+b,b,'k_kraft',st.books.has(b),[...bx(i),i%2?1.5:-1.5,...bx(i,1)],st.books.has(b)?lbl(b):'')).join('')
  board.innerHTML=h;fillN(board)
  const left=[...need().filter(i=>!st.tin.has(i)),...C().books.filter(b=>!st.books.has(b)).map(b=>b+' book')]
  $('#s4 .hint').textContent=left.length?`${left.length} thing${left.length>1?'s':''} missing. Tap the pale shape${left.length>1?'s':''} to add ${left.length>1?'them':'it'}.`:st.tin.has('coin')?'Everything on the list. You even remembered the samosa money.':'Everything on the list. No samosa money, though.'
  const rows=[['School bag',BAG],['Tin and pencil',TIN+25],...T.filter(t=>t.id!=='pencil'&&t.w&&st.tin.has(t.id)).map(t=>[t.n,t.w]),...(st.books.size?[[`${st.books.size} covered book${st.books.size>1?'s':''}`,st.books.size*C().pb]]:[])]
  $('.bill').innerHTML=rows.map(([a,b])=>`<li><span>${a}</span><span>${b.toLocaleString('en-IN')}</span></li>`).join('');$('.sum b').textContent=rs(total())}
board.onclick=e=>{const b=e.target.closest('button');if(!b)return;const k=b.dataset.k,S=k.startsWith('b:')?st.books:st.tin,id=k.replace('b:','');S.has(id)?S.delete(id):S.add(id);if(S===st.tin)lay.get(id).style.visibility=S.has(id)?'visible':'hidden';drawLay();setTotal();thud(20);const q=$(`[data-k="${k}"]`,board);if(q){q.focus({preventScroll:true});gsap.fromTo(q,{scale:1.25},{scale:1,duration:.6,ease:spring})}}

/* ---- 5 into the bag ---- */
const open=$('#s5 .bag'),into=$('.into'),flap=$('.flap'),tag=$('.tag',open),holdB=$('.hold'),kg=$('.kg b');let tl,flaps=[]
function buildPack(){tl?.kill();into.innerHTML='';flap.style.visibility=tag.style.visibility='hidden';$$('img',open).slice(0,1).forEach(i=>i.style.visibility='visible');$('.front',open).style.visibility='visible';st.packed=0;holdB.style.setProperty('--p',0);$('span',holdB).textContent='Hold to pack';holdB.disabled=false
  if(!flaps.length)flaps=[1,2,3,4,5,6,7].map(i=>load('bag_f'+i)).concat(load('bag_closed'))
  const w={v:GBAG},say=()=>kg.textContent=(w.v/1000).toFixed(1);say();tl=gsap.timeline({paused:true,onUpdate:()=>holdB.style.setProperty('--p',tl.progress()),onComplete:donePack})
  const things=[...[...st.books].map((b,i)=>({book:b,w:46,x:27+(i%2)*2-(i%3),g:C().gb,rest:44})),...(st.tin.has('clipboard')?[{clip:1,w:42,x:29,g:by('clipboard').g,rest:41}]:[]),{tin:1,w:52,x:24,g:GTIN+5+T.reduce((a,t)=>a+(t.id!=='pencil'&&!t.at&&st.tin.has(t.id)?t.g:0),0),rest:47}];let sum=GBAG
  things.forEach((o,i)=>{const e=document.createElement('div');e.className=o.book?'bk':'tn';e.style.cssText=`position:absolute;left:${o.x}%;width:${o.w}%;top:${o.rest}%`;e.innerHTML=o.book?`<img src="${img('k_kraft')}" alt="">`:`<img src="${img(o.clip?'i_clipboard':'k_tin')}" alt="" style="width:100%;height:auto">`;into.append(e);sum+=o.g;const s=sum,at=i*.62
    tl.fromTo(e,{y:()=>-open.offsetHeight*1.1,rotation:i%2?9:-8},{y:()=>-open.offsetHeight*.3,rotation:i%2?3:-3,duration:.3,ease:'power1.in'},at).to(e,{y:0,rotation:0,duration:.26,ease:'power2.in'},at+.3)
      .add(()=>{if(!tl.reversed()){thud(o.g);gsap.fromTo(open,{y:16},{y:0,duration:.6,ease:spring})}},at+.54).to(w,{v:s,duration:.2,onUpdate:say},at+.46)})
  const f={i:0},fr=()=>{const k=Math.round(f.i);flap.style.visibility=k?'visible':'hidden';if(k)flap.src=flaps[k-1].src;[open.firstElementChild,$('.front',open),into].forEach(x=>x.style.visibility=k?'hidden':'visible');tag.style.visibility=k===8?'visible':'hidden'}
  tl.to(f,{i:8,duration:.7,ease:'power2.in',onUpdate:fr},things.length*.62+.15).to({}, {duration:.12})}
async function donePack(){if(st.packed)return;st.packed=1;thud(200);holdB.disabled=true;$('span',holdB).textContent='Packed';live('The bag is packed');gsap.fromTo(open,{scaleY:.95,scaleX:1.03},{scaleY:1,scaleX:1,duration:.8,ease:spring});$('#s5 .hint').textContent='Done. Lights out.';await wait(1.5);if(cur===5)go(6)}
const press=e=>{if(holdB.disabled)return;if(e.type==='pointerdown')holdB.setPointerCapture(e.pointerId);calm?tl.progress(1):tl.play()},rel=()=>{if(!st.packed)tl?.pause()}
holdB.onpointerdown=press;holdB.onpointerup=holdB.onpointercancel=rel;holdB.oncontextmenu=e=>e.preventDefault()
/* keyboard and switch users: one press plays it through */
holdB.onclick=e=>{if(e.detail===0&&!holdB.disabled)press(e)}

/* ---- 6 morning ---- */
$('.bell').onclick=async()=>{st.rung=true;mark();$('.bell').disabled=true;bell();gsap.fromTo('.bell',{rotation:-3},{rotation:3,duration:.05,repeat:22,yoyo:true,onComplete:()=>gsap.set('.bell',{rotation:0})})
  const s=$('#s6 .swing');await wait(1.1);const G=$('#s6 .giant'),g=$('b',G);$$('b',G)[1].remove();gsap.to(g,{yPercent:-160,duration:.35,ease:'power2.in',onComplete:()=>{G.classList.remove('two');G.classList.add('bye');g.textContent='Bye!';gsap.fromTo(g,{yPercent:-160},{yPercent:0,duration:.8,ease:'back.out(1.6)'})}})
  gsap.timeline().to(s,{y:-26,duration:.18,ease:'power2.out'}).to(s,{x:()=>innerWidth,duration:1.9,ease:'power1.in'},.2).to(s,{y:-58,rotation:5,duration:.19,repeat:9,yoyo:true,ease:'sine.inOut'},.2).set(s,{visibility:'hidden'})
  await wait(2.2);$('#h6').textContent=`Off you go, ${st.name}.`;$('#s6 .hint').textContent=st.tin.has('coin')?C().bye:'You will be asked about samosa money by lunch.';$('.bell').hidden=true;$('.after').hidden=false;gsap.from('.after',{y:40,opacity:0,duration:.6,ease:'back.out(1.4)'});$('#h6').focus({preventScroll:true})}
$('#again').onclick=()=>location.reload()

/* what to prepare before a scene appears, and what plays when it does */
const enter={1:()=>{$('img',own).src=img('i_pencil_'+st.col);frames(st.col);pencil()},
 2:()=>{st.tin.add('pencil');lay.get('pencil').src=img('tinp_'+st.col);lay.get('pencil').style.visibility='hidden';drawShelf()},3:drawBooks,4:drawLay,5:()=>{buildPack();$('#s5 .hint').textContent='Hold the button. Let go if you need a breath.'},
 6:()=>{$('#h6').textContent=`${st.name}'s bag is on the hook.`;$('#s6 .hint').textContent='Seven in the morning. Shoes on. Ring the bell when you are ready.'}}
const show={0:f=>sway($('#s0 .swing'),f?1.6:.8),1:()=>names(),2:()=>gsap.delayedCall(.35,()=>drop('pencil')),3:()=>gsap.from('.books li',{y:-innerHeight,rotation:()=>gsap.utils.random(-16,16),duration:.6,stagger:.09,ease:'bounce.out'}),
 4:()=>gsap.from('.lay li',{scale:1.5,opacity:0,duration:.4,stagger:.05,ease:'back.out(1.3)'}),6:()=>{sway($('#s6 .swing'),1.8)}}
gsap.set(['.tin','.own','#s5 .bag'],{translate:'none',xPercent:-50,yPercent:-50});names();tick();mark();document.fonts.load('40px Bagel').finally(()=>go(0,true))
