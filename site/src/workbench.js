{
const $=i=>document.getElementById(i),names=['Top','Layer 2','Layer 3','Layer 4','Layer 5','Bottom'],V=$('view'),M=$('map');let P=[],z=1,x=0,y=0,pick=null
function put(){const W=V.clientWidth,H=V.clientHeight;x=Math.min(0,Math.max(W-W*z,x));y=Math.min(0,Math.max(H-H*z,y));M.style.transform=`translate(${x}px,${y}px) scale(${z})`;$('pin').style.transform=`scale(${1/z})`;V.classList.toggle('z',z>1);$('zo').disabled=z<=1;$('zi').disabled=z>=8}
function zoom(n,cx=V.clientWidth/2,cy=V.clientHeight/2){n=Math.min(8,Math.max(1,n));x=cx-(cx-x)*n/z;y=cy-(cy-y)*n/z;z=n;put()}
$('zi').onclick=()=>zoom(z*1.6);$('zo').onclick=()=>zoom(z/1.6);$('zr').onclick=()=>zoom(1)
let d=null;V.onpointerdown=e=>{if(z>1){d=[e.clientX-x,e.clientY-y];V.setPointerCapture(e.pointerId)}};V.onpointermove=e=>{if(d){x=e.clientX-d[0];y=e.clientY-d[1];put()}};V.onpointerup=V.onpointercancel=()=>d=null
document.querySelectorAll('[data-l]').forEach(b=>{if(b.tagName==='BUTTON')b.onclick=()=>{$('lay').src=`/img/layer-${b.dataset.l}.webp`;$('lay').alt=names[b.dataset.l]+' copper layer of the board';document.querySelectorAll('button[data-l]').forEach(o=>o.setAttribute('aria-pressed',o===b))}})
const el=(t,s)=>{const n=document.createElement(t);if(s!=null)n.textContent=s;return n}
function show(p,b){pick=p.ref;document.querySelectorAll('#list button').forEach(o=>o.setAttribute('aria-pressed',o===b));$('pin').hidden=false;$('pin').style.left=p.xy[0]/294*100+'%';$('pin').style.top=p.xy[1]/242*100+'%'
 z=3;x=V.clientWidth/2-p.xy[0]/294*V.clientWidth*z;y=V.clientHeight/2-p.xy[1]/242*V.clientHeight*z;put()
 const i=$('info');i.replaceChildren(el('h3',p.name.replace(' · ',': ')),el('p',p.note));const s=el('p',`${p.ref} · ${p.value}`);s.className='small';i.append(s)
 if(innerWidth<=860)V.scrollIntoView({block:'start',behavior:'instant'})}
function list(){const q=$('find').value.trim().toLowerCase().split(/\s+/).filter(Boolean),r=P.filter(p=>q.every(w=>p.s.includes(w)))
 $('cnt').textContent=r.length?`${r.length.toLocaleString()} ${r.length===1?'position':'positions'}${r.length>60?', showing the first 60':''}`:'No parts match. Try a simpler word, like “power” or “sensor”.'
 $('list').replaceChildren(...r.slice(0,60).map(p=>{const li=el('li'),b=el('button');b.append(el('b',p.ref),' '+p.name.replace(' · ',': '));b.setAttribute('aria-pressed',p.ref===pick);b.onclick=()=>show(p,b);li.append(b);return li}))}
$('find').oninput=list
fetch('/data/parts.json').then(r=>{if(!r.ok)throw 0;return r.json()}).then(j=>{P=j;for(const p of P)p.s=[p.ref,p.name,p.value,p.note].join(' ').toLowerCase();list()}).catch(()=>$('cnt').textContent='The parts didn’t load. Refresh the page to try again.')
addEventListener('resize',put);put()
}
