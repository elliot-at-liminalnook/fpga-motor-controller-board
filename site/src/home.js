{
const D=/*LIFT*/,A=/*ARM*/,M=/*MOTORS*/,R=/*ART*/,$=i=>document.getElementById(i),N=D.f.length,calm=matchMedia('(prefers-reduced-motion:reduce)')
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ease=x=>x*x*(3-2*x),part=(k,a,b)=>cl((k-a)/(b-a))
const at=(a,t)=>{const s=cl(t/5,0,N-1),i=Math.floor(s);return a[i]+(s-i)*((a[i+1]??a[i])-a[i])}

// One visual moves at a time. Scrolling to one adds it to the line; pressing a button goes first. Nothing loops.
let busy=null;const line=[]
function run(v){if(busy){const b=busy;busy=null;cancelAnimationFrame(b.raf);b.draw(1);b.end?.()}
 if(calm.matches){v.draw(1);v.end?.();return}busy=v;const t0=performance.now();const f=n=>{if(busy!==v)return;const k=cl((n-t0)/v.ms);v.draw(k);if(k<1)v.raf=requestAnimationFrame(f);else{busy=null;v.end?.();const w=line.shift();if(w)run(w)}};v.raf=requestAnimationFrame(f)}
function onsight(el,v,seen=.6){if(calm.matches)return;v.draw(0);const io=new IntersectionObserver(es=>{if(!es[0].isIntersecting)return;io.disconnect();if(v.used)return;busy?line.push(v):run(v)},{threshold:seen});io.observe(el)}
function again(name,v){const b=document.querySelector(`[data-replay=${name}]`);b.hidden=calm.matches;b.style.visibility='hidden';v.end=()=>{b.style.visibility=''};b.onclick=()=>{b.style.visibility='hidden';const i=line.indexOf(v);if(i>=0)line.splice(i,1);run(v)}}

// Rendered motors: 16 pictures cover one repeat of the rotor. The strip loads when the motor is nearly in view.
function spinner(el){const s={turn(deg){const m=R.motors[el.dataset.k],k=((deg/m.period)%1+1)%1;el.style.backgroundPosition=Math.floor(k*m.n)/(m.n-1)*100+'% 0'},
 async load(k=el.dataset.k){const m=R.motors[k],i=new Image();i.src=`/img/turn-${k}.webp`;s.want=k;try{await i.decode()}catch{return}if(s.want!==k)return;el.dataset.k=k;el.style.setProperty('--r',m.w/m.h);el.style.backgroundImage=`url(${i.src})`;el.style.backgroundSize=m.n*100+'% 100%';s.turn(0);el.firstElementChild.style.visibility='hidden'}}
 return s}
function near(el,f){const io=new IntersectionObserver(e=>{if(e[0].isIntersecting){io.disconnect();f()}},{rootMargin:'1200px'});io.observe(el)}

// Each part below runs only on the page that has its picture.
// 1. The hand closes, using the recorded finger gaps.
const shut=D.lg.findIndex((g,i)=>g<=0&&D.rg[i]<=0)*5,gx=R.cup.travel
const hand={ms:2600,draw(k){const t=k*shut;$('jl').style.transform=`translate(${-gx*Math.min(1,at(D.lg,t)/1087)}%,0)`;$('jr').style.transform=`translate(${gx*Math.min(1,at(D.rg,t)/273)}%,0)`}}
if($('hand')&&!calm.matches){hand.draw(0);Promise.all([...document.querySelectorAll('#hand img')].map(m=>m.decode().catch(()=>0))).then(()=>setTimeout(()=>onsight($('hand'),hand,.5),350))}

// 2. An idea becomes a movement.
if($('path')){
const li=[...document.querySelectorAll('#path li')]
const rotor=spinner($('rotor')),shutAt=k=>{const t=k*shut;return [1-Math.min(1,at(D.lg,t)/1087),1-Math.min(1,at(D.rg,t)/273)]}
const path={ms:6400,draw(k){const on=[part(k,0,.08),part(k,.2,.28),part(k,.4,.46),part(k,.52,.58)],go=[part(k,.08,.2),part(k,.28,.4),part(k,.46,.52)],[a,b]=shutAt(part(k,.58,.98)),g=R.cup.travel
 li.forEach((l,i)=>{l.style.setProperty('--on',on[i]);l.style.setProperty('--f',go[i]??0)})
 rotor.turn(a*1080);$('cup-left').style.transform=`translate(${-g*(1-a)}%,0)`;$('cup-right').style.transform=`translate(${g*(1-b)}%,0)`}}
if(!calm.matches)near($('path'),()=>rotor.load())
again('path',path);onsight($('path'),path,matchMedia('(max-width:860px)').matches?.35:.6);if(calm.matches)path.end()}

// 3. The recorded force line. e=0 shows the whole grip, e=1 is magnified 250 times.
if($('chart')){
let e=0
function chart(){const s=$('chart'),W=s.clientWidth,H=s.clientHeight,ph=W<700,B=14,T=30,q=(a,b)=>a*Math.pow(b/a,e)
 const hy=q(262,1.05),cy=459.4+(238-459.4)*((hy-1.05)/(262-1.05)),x1=ph?170:300,hx=q(2030,x1),cx=3735+(2010-3735)*((hx-x1)/(2030-x1))
 const X=x=>(x-cx+hx)/(2*hx)*W,Y=y=>T+(H-T-B)*(1-(y-cy+hy)/(2*hy)),step=[.5,1,2,5,10,20,50,100,200,500].find(k=>2*hy/k<=4.6),i0=Math.max(0,Math.floor((cx-hx*1.2)/5)),i1=Math.min(N,Math.ceil((cx+hx*1.2)/5)+1)
 let g='',d='',hi='';for(let y=Math.ceil((cy-hy)/step)*step;y<=cy+hy;y+=step){if(y<-.01)continue;const p=Y(y).toFixed(1);g+=`<line x1="0" x2="${W}" y1="${p}" y2="${p}" stroke="#14130e" stroke-opacity=".25"/><text x="${W}" y="${p-8}" text-anchor="end" font-size="15" fill="#14130e">${+y.toFixed(1)} g</text>`}
 for(let i=i0;i<i1;i++)d+=(d?'L':'M')+X(i*5).toFixed(1)+' '+Y(D.f[i]/1000).toFixed(1)
 for(let i=726;i<=775;i++)hi+=(hi?'L':'M')+X(i*5).toFixed(1)+' '+Y(D.f[i]/1000).toFixed(1)
 const on=part(e,.8,1),z=ph?.62:1
 s.setAttribute('viewBox',`0 0 ${W} ${H}`);s.innerHTML=g+`<path d="${d}" fill="none" stroke="#14130e" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/>`+(on?`<g opacity="${on}"><path d="${hi}" fill="none" stroke="#1238d6" stroke-width="9" stroke-linejoin="round"/><g transform="translate(${X(3738)} ${Y(459.95)-32*z-10}) rotate(90) scale(${z})" style="color:#1238d6"><use href="#clip" x="-30" y="-65" width="60" height="130"/></g></g>`:'')
 $('mag').textContent=Math.round(262/hy)+'×'}
$('still').hidden=true;$('zoom').hidden=false;$('chart').removeAttribute('hidden')
$('go').onclick=()=>{const to=e<.5?1:0,from=e;run({ms:to?3400:1500,draw(k){e=from+(to-from)*ease(k);chart()},end(){$('go').textContent=to?'Show the full grip':'Magnify 250×';$('cap').textContent=to?'Up by 1 gram, then back—about the weight of a single paper clip.':'The 1-gram step is in this trace, too small to see at full scale.'}})}
new ResizeObserver(chart).observe($('chart'))}

// 4. Two recorded bumps, before and after. Lengths are in drawing units; K matches the arm's scale times four.
if($('arm')){
const K=250/240*4,LB=355/7,n=A.before.arm.length,rad=Math.PI/180,Q=R.pose,ca=Math.cos(Q.az*rad),sa=Math.sin(Q.az*rad),cb=Math.cos(Q.el*rad),sb=Math.sin(Q.el*rad),[cx,cy]=Q.C
const scr=([x,y],d)=>[ca*(x-cx)+360+sa*d,sa*sb*(x-cx)+cb*(y-cy)+cy-ca*sb*d]
function solve(y){const dx=385,dy=y-372,L=Math.hypot(dx,dy),u=Math.atan2(dy,dx)-Math.acos((L*L+250*250-170*170)/(500*L)),e=[90+250*Math.cos(u),372+250*Math.sin(u)];return [u,e,Math.atan2(y-e[1],475-e[0])]}
// Turns a rendered layer about a joint, as seen by the camera that made the picture.
function turn(p0,p1,t,d){const c=Math.cos(t),s=Math.sin(t),h=sa*sb,k11=ca*c,k12=-ca*s,k21=h*c+cb*s,k22=cb*c-h*s,m12=k12/cb,m22=k22/cb,m11=(k11-m12*h)/ca,m21=(k21-m22*h)/ca,o=scr(p0,d),q=scr(p1,d);return `matrix(${m11} ${m21} ${m12} ${m22} ${q[0]-m11*o[0]-m12*o[1]} ${q[1]-m21*o[0]-m22*o[1]})`}
const [u0,e0,v0]=solve(Q.wy),oy=scr([475,62],-44)[1]
function pose(id,i,peak){const a=A[id],q=x=>$(id+'-'+x),y=352-a.arm[i]*K,f=252-a.tip[i]*K,[u,e,v]=solve(y),z=Math.min(1,(f-62)/127),set=(x,t)=>q(x).setAttribute('transform',t)
 set('up',turn([90,372],[90,372],u-u0,-9));set('fore',turn(e0,e,v-v0,-45));set('tool',`translate(0 ${(y-Q.wy)*cb})`);set('face',`translate(0 ${(f-Q.fy)*cb})`);set('obj',`translate(0 ${oy*(1-z)}) scale(1 ${z})`)
 const [,,w,h]=R.spring;q('spring').setAttribute('viewBox',`${cl(Math.round((50-(y-34-f-16))/4),0,9)*w} 0 ${w} ${h}`)
 const p=a.force[i]/4.44822*LB,m=peak/4.44822*LB;q('bar').setAttribute('y',395-p);q('bar').setAttribute('height',p);q('bar').setAttribute('rx',Math.min(8,p/2));q('peak').setAttribute('transform',`translate(0 ${395-m})`);q('peak').style.opacity=peak?1:0;q('num').textContent=(peak/4.44822).toFixed(1)+' lb'
 const off=a.off>=0&&i>=a.off;q('state').textContent=off?'Motors off':'Motors on';q('svg').classList.toggle('off',off)}
const arm={ms:A.ms*(n-1)*50,draw(k){const i=Math.round(k*(n-1));for(const id of ['before','after'])pose(id,i,Math.max(...A[id].force.slice(0,i+1)))}}
again('arm',arm);onsight(document.querySelector('.pair'),arm,.65);if(calm.matches)arm.end()}

// Five simulated motors: the motor turns while the measurements appear.
if($('mpick')){
const mb=[...$('mpick').children],cells=[...$('mtab').tBodies[0].rows];$('mpick').hidden=false
const show=i=>{const [name,pairs,pic,back,r,r0,l,l0,a,a0]=M[i],way=back?'Backward':'Forward';mb.forEach((b,j)=>b.setAttribute('aria-pressed',j===i));$('mpic').dataset.k=pic;$('mpic').firstElementChild.src=`/img/motor-${pic}.webp`;$('mpic').firstElementChild.style.visibility='';$('mpic').style.backgroundImage='none';$('mpic').style.setProperty('--r',R.motors[pic].w/R.motors[pic].h);$('mtab').caption.textContent=name
 ;[[r+' milliohms',r0],[l+' microhenries',l0],[pairs,pairs],[way,way],[a.toFixed(2)+' amps',a0+' requested']].forEach((v,j)=>v.forEach((x,k)=>cells[j].cells[k+1].textContent=x))}
const mspin=spinner($('mpic')),learn={ms:3000,draw(k){mspin.turn(ease(k)*540);cells.forEach((c,j)=>{c.cells[1].style.opacity=part(k,j*.18+.06,j*.18+.16)})}}
mb.forEach((b,i)=>b.onclick=()=>{learn.used=true;show(i);if(calm.matches)learn.draw(1);else mspin.load(M[i][2]).then(()=>run(learn))});onsight($('mtab'),learn,.6);if(!calm.matches)near($('mpic'),()=>{if(!learn.used)mspin.load()})}

// 5. Board layers
if($('stack')){
const im=[...document.querySelectorAll('#stack img')],box=$('stack').firstElementChild,spread=x=>{const k=x/100;box.style.transform=`translate(-50%,-50%) rotateX(${56*Math.min(1,k*3)}deg) rotateZ(${-38*Math.min(1,k*3)}deg)`;im.forEach((m,i)=>m.style.transform=`translateZ(${(2.5-i)*k*box.clientWidth*.15}px)`)}
const board={ms:1700,draw(k){if(this.used)return;$('pull').value=70*ease(k);spread(70*ease(k))}}
$('pull').oninput=ev=>{board.used=true;spread(+ev.target.value)};onsight($('stack'),board,.45);new ResizeObserver(()=>spread(+$('pull').value)).observe($('stack'))}

// Visitor's answer
if($('ask-form')){
const F=$('ask-form'),out=$('ok')
function text(){const f=new FormData(F),c=f.getAll('need'),L=[];if(c.length)L.push('What matters most: '+c.join(', '));for(const [k,l] of [['more','What I need that I can’t buy today'],['build','What I’d like to build'],['now','What I use now, and what I’d change'],['reply','My email']]){const v=(f.get(k)||'').trim();if(v)L.push(l+':\n'+v)}return L.join('\n\n')}
function need(){const t=text();if(!t){out.textContent='Choose an option or write a few words first.';$('more').focus()}return t}
F.onsubmit=async ev=>{ev.preventDefault();const t=need();if(!t)return;const b=$('send');if(b.disabled)return;b.disabled=true;out.textContent='Sending…'
 let r=0;try{r=(await fetch('/api/need',{method:'POST',headers:{accept:'application/json'},body:new FormData(F),signal:AbortSignal.timeout(20000)})).ok}catch{}
 b.disabled=false;$('copy').hidden=!!r;if(r){F.reset();out.textContent='Thank you—we received your message.'}
 else{const m=document.createElement('a');m.href='mailto:hello@getairunning.com?subject='+encodeURIComponent('What I need from a motor controller')+'&body='+encodeURIComponent(t);m.textContent='email it to us';out.replaceChildren('That didn’t send. Your answer is still here, so you can try again, copy it, or ',m,'.')}}
$('copy').onclick=async()=>{const t=need();if(!t)return;try{await navigator.clipboard.writeText(t);out.textContent='Copied. Send it to hello@getairunning.com.'}catch{out.textContent='Copying didn’t work in this browser. Please email hello@getairunning.com.'}}
}}
