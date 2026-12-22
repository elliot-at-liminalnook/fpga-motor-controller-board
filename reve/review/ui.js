const $=id=>document.getElementById(id);
const all=(selector,node=document)=>[...node.querySelectorAll(selector)];
const D=JSON.parse($('records').textContent);
$('records').remove();
const main=$('main'), nav=$('nav');
const escapeHTML=value=>String(value??'').replace(/[<>&"']/g,s=>({'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;',"'":'&#39;'}[s]));
const e=escapeHTML, f=(v,d=0)=>v==null||!Number.isFinite(+v)?'—':Number(v).toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
const money=(v,d=0)=>v==null?'—':'$'+f(v,d);
const fmt=(v,u,d=1)=>`${f(v,d)}<em>${e(u)}</em>`;
const cap=(v,min,max)=>Math.min(max,Math.max(min,v));
const maxOf=(a,k)=>Math.max(...a.map(r=>r[k])),minOf=(a,k)=>Math.min(...a.map(r=>r[k]));
const colors=['#007568','#c34b1d','#6356a8','#2669a0','#9a3536','#668638'];
const names={start:'Overview',fit:'Motor fit',trials:'Experiments',faults:'Protection',control:'Controller',network:'Network',price:'Cost',evidence:'Evidence'};
const value=id=>$(id).value;
const el=(id,x)=>{$(id).innerHTML=x};
const text=(id,x)=>{$(id).textContent=x};
const item=(object,key,defaultKey)=>Object.hasOwn(object,key)?key:defaultKey;
const pick=(id,label,objects,initial,extra='')=>`<label class="${extra}">${e(label)}<select id="${id}">${options(objects,initial)}</select></label>`;
function options(values,initial){
 return (Array.isArray(values)?values:Object.entries(values)).map(([k,v])=>`<option value="${e(k)}"${String(initial)===String(k)?' selected':''}>${e(v)}</option>`).join('')
}
const checkBox=(id,label,on=false)=>`<label class="switchline"><input id="${id}" type="checkbox"${on?' checked':''}><span>${e(label)}</span></label>`;
const compact=(k,v=0)=>v===0?k:`${k} · ${v}`;
const tag=(v,kind='')=>`<span class="tag ${kind}">${e(v)}</span>`;
const button=(href,label,style='btn')=>`<a class="${style}" href="${e(href)}">${e(label)} <span aria-hidden="true">→</span></a>`;
const box=(title,words,risk=false)=>`<div class="callout ${risk?'risk':''}"><b class="ico" aria-hidden="true">${risk?'!':'i'}</b><div><b>${e(title)}</b> ${words}</div></div>`;
const heading=(k,title,description)=>`<div class="subhead"><p class="eyebrow">${e(k)}</p><h1>${e(title)}</h1><p class="lead">${description}</p></div>`;
const section=(title,note='',right='')=>`<div class="sectionhead"><div><h2>${e(title)}</h2>${note?`<p class="note">${note}</p>`:''}</div>${right}</div>`;
function metrics(items){
 return `<div class="metrics" style="--n:${items.length}">${items.map(([k,v,s='',c=''])=>`<div class="measure"><span>${e(k)}</span><strong class="${c}">${v}</strong>${s?`<small>${s}</small>`:''}</div>`).join('')}</div>`
}
function doc(k,label,cls=''){
 const file=k.startsWith('../')?k:k.endsWith('.csv')||k.endsWith('.gz')||k.endsWith('.json')?`../../reve/evidence/${k}`:
  `${k}.md`;
 return `<a class="${cls}" href="${e(file)}">${e(label||k)}</a>`
}
function refs(...pairs){
 return `<div class="credits"><span class="kicker">Read the evidence</span>${pairs.map(([key,v])=>doc(key,v)).join('')}</div>`
}
function tabs(group,object,current){
 return `<div class="tabs">${Object.entries(object).map(([k,n])=>`<a href="#${group}/${k}" ${current===k?'aria-current="page" class="on"':''}>${e(n)}</a>`).join('')}</div>`
}
function toggles(id,values,current,title){
 return `<div id="${id}" class="toggle" role="group" aria-label="${e(title)}">${Object.entries(values).map(([k,n])=>`<button data-value="${e(k)}" aria-pressed="${k===String(current)}">${e(n)}</button>`).join('')}</div>`
}
function onToggle(id,fn){
 const holder=$(id);
 holder.addEventListener('click',ev=>{
   const el=ev.target.closest('button[data-value]');if(!el||!holder.contains(el))return;
   for(const button of all('button',holder))button.setAttribute('aria-pressed',String(el===button));
   fn(el.dataset.value)
 })
}
const table=(columns,lines,opts={})=>`<div class="hscroll ${opts.cls||''}" tabindex="0" role="region" aria-label="${e(opts.name||columns[0])}"><table><thead><tr>${columns.map(k=>`<th scope="col">${k}</th>`).join('')}</tr></thead><tbody>${lines.map((r,i)=>`<tr${opts.mark?.(r,i)?' class="focus"':''}>${r.map(x=>`<td>${x}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
const listen=(ids,fn)=>ids.split(' ').forEach(id=>$(id).addEventListener('input',fn));
const tool=(hash,title)=>button('#'+hash,title,'linkbutton');
const joinSL=labels=>labels.map(e).join(' · ');
let resizeTasks=[],lastWidth=0,resizeTimer=0;
const note=(message)=>`<p class="caption">${message}</p>`;
function paintWhenSized(id,paint){
 const old=$(id);
 if(!old)throw Error(id);
 const task=()=>{if($(id)===old)paint(old)};
 resizeTasks=resizeTasks.filter(r=>r.id!==id);
 resizeTasks.push({id,task});
 task();
}
function ticks(min,max,count=4){
 if(min===max){max+=.5;min-=.5}
 const rough=(max-min)/count;
 const power=10**Math.floor(Math.log10(Math.max(rough,1e-12)));
 const step=( [1,2,2.5,5,10].find(k=>k>=rough/power-1e-10)||10)*power;
 let lower=Math.floor(min/step+1e-9)*step,upper=Math.ceil(max/step-1e-9)*step;
 if(upper<=lower)upper=lower+step;
 const points=Array.from({length:1+Math.round((upper-lower)/step)},(_,i)=>lower+step*i);
 return {lower,upper,points,dp:Math.max(0,-Math.floor(Math.log10(step))+(Math.abs(step/power-2.5)<.01?1:0))}
}
const xy=(x,y)=>`${x.toFixed(2)},${y.toFixed(2)}`;
function linePath(rows,x,y){return rows.map((r,i)=>(i?'L':'M')+xy(x(r),y(r))).join('')}
function sampleAt(xs,time){
 if(!xs.length)throw Error('Missing time series');
 let i=0,j=xs.length-1;
 while(j-i>1){const k=(i+j)>>1; if(xs[k][0]<time)i=k;else j=k}
 return Math.abs(xs[i][0]-time)<=Math.abs(xs[j][0]-time)?i:j
}
function legend(series){
 return `<div class="key">${series.map((s,i)=>`<span><i style="--line:${s.color||colors[i]};${s.dashed?'border-top-style:dashed':''}"></i>${e(s.name)}</span>`).join('')}</div>`
}
// Positions in these plots refer to recorded samples. Never infer a new trajectory between devices.
function plot(id,series,opts={}){
 series=series.map((s,i)=>({...s,color:s.color||colors[i]}));
 let picked=opts.cursor;
 const start=opts.x0??Math.min(...series.map(s=>s.rows[0][0]));
 const end=opts.x1??Math.max(...series.map(s=>s.rows.at(-1)[0]));
 const sets=series.map(s=>s.rows.filter(r=>r[0]>=start&&r[0]<=end));
 const yValues=sets.flatMap(a=>a.map(r=>r[1])).concat((opts.guides||[]).map(a=>a.v));
 if(opts.zero!==false)yValues.push(0);
 const lo=Math.min(...yValues),hi=Math.max(...yValues);
 const ticksY=ticks(lo,hi,4);
 const steps=[...new Set(sets.flatMap(rows=>rows.map(r=>r[0])))].sort((a,b)=>a-b);
 if(!steps.length||!(start<end))throw Error(`Empty series ${id}`);
 if(!Number.isFinite(picked))picked=steps[Math.floor(steps.length*.55)];
 const xUnit=opts.xt||'ms',suffix=opts.unit||'';
 const options=opts.guides||[];
 paintWhenSized(id,holder=>{
   const width=Math.max(202,Math.floor(holder.getBoundingClientRect().width)),narrow=width<495;
   const h=opts.height??(narrow?210:248);
   const px=ticksY.points.map(v=>f(v,ticksY.dp)).reduce((v,t)=>Math.max(v,t.length),1);
   const left=Math.max(29,Math.min(width*.22,px*7+11)),bottom=h-29,right=width-13,top=14;
   const x=t=>left+(right-left)*(t-start)/(end-start);
   const y=v=>bottom-(bottom-top)*(v-ticksY.lower)/(ticksY.upper-ticksY.lower);
   const tickX=ticks(start,end,narrow?3:6);
   const grid=ticksY.points.map(v=>`<path d="M${left},${y(v)}H${right}" stroke="${Math.abs(v)<1e-7?'#abc2b9':'#e3ebe6'}"/><text x="${left-8}" y="${y(v)+4}" text-anchor="end">${f(v,ticksY.dp)}</text>`).join('');
   const axis=tickX.points.filter(t=>t>=start-1e-8 && t<=end+1e-8).map(t=>`<text x="${x(t)}" y="${h-7}" text-anchor="${x(t)>right-11?'end':'middle'}">${f(t,tickX.dp)}</text>`).join('');
   const curves=series.map((s,i)=>{
     const path=linePath(sets[i],r=>x(r[0]),r=>y(r[1]));
     const fill=s.wash&&path?`<path d="${path} L${xy(x(sets[i].at(-1)[0]),bottom)}H${x(sets[i][0][0])}Z" fill="${s.color}" opacity=".075"/>`:'';
     return fill+`<path d="${path}" stroke-linecap="round" stroke-linejoin="round" stroke="${s.color}" stroke-width="${s.stroke||2.3}" fill="none"${s.dashed?' stroke-dasharray="5 4"':''}/>`
   }).join('');
   const guides=options.map(u=>`<path d="M${left},${y(u.v)}H${right}" stroke="${u.color||'#ad442b'}" stroke-width="1.3" stroke-dasharray="4 4"/>`).join('');
   const flags=(opts.flags||[]).filter(q=>q.t>=start&&q.t<=end);
   const events=flags.map(u=>`<path d="M${x(u.t)},${top}V${bottom}" stroke="${u.color||'#a3670b'}" stroke-width="1.5" stroke-dasharray="4 3"/>`).join('');
   holder.innerHTML=`<div class="between plothead"><b>${e(opts.yTitle||suffix)}</b><span class="caption">${e(opts.xTitle||`Time in ${xUnit}`)}</span></div>
     ${legend(series)}
     <svg class="graph" role="img" aria-label="${e(opts.label||opts.yTitle||suffix)}. ${e(opts.summary||'Select a time with the slider to inspect recorded points.')}" viewBox="0 0 ${width} ${h}" style="height:${h}px">
     ${grid}${axis}${curves}${guides}${events}
     <path class="now" stroke="#18363c" stroke-width="1" opacity=".65" />
     ${series.map(s=>`<circle class="current" r="4.5" fill="${s.color}" stroke="white" stroke-width="1.6"/>`).join('')}</svg>
     <div class="trackbar"><output class="time"></output><input type="range" min="0" max="100000" step="1" aria-label="Inspect ${e(opts.yTitle||'recorded data')} by time"></div>
     <div class="readings"></div>
     ${options.length||flags.length?`<div class="captions">${[...options,...flags].map(u=>`<span>${e(u.desc)}</span>`).join('')}</div>`:''}`;
   const range=holder.querySelector('input'),svg=holder.querySelector('svg'),dots=all('.current',svg);
   const times=steps.map(t=>[t]);
   function at(i){
     picked=steps[i];
     range.value=Math.round(+range.max*(picked-start)/(end-start));
     const t=f(picked,opts.tx??2)+' '+xUnit;
     range.setAttribute('aria-valuetext',t);
     holder.querySelector('.time').textContent=t;
     holder.querySelector('.now').setAttribute('d',`M${x(picked)},${top}V${bottom}`);
     holder.querySelector('.readings').innerHTML=sets.map((rows,j)=>{
       const v=series[j],d=dots[j];
       const r=rows.length?rows[sampleAt(rows,picked)]:null;
       const present=r&&picked>=rows[0][0]&&picked<=rows.at(-1)[0];
       d.style.visibility=present?'visible':'hidden';
       if(present){d.setAttribute('cx',x(r[0]));d.setAttribute('cy',y(r[1]))}
       return `<span><i style="background:${v.color}"></i>${e(v.name)} <b>${present?`${f(r[1],opts.dp??2)} ${e(suffix)}`:'—'}</b></span>`
     }).join('');
     if(opts.move)opts.move(picked)
   }
   const choose=ev=>{
     const u=(ev.clientX-svg.getBoundingClientRect().left)*width/svg.getBoundingClientRect().width;
     at(sampleAt(times,start+cap((u-left)/(right-left),0,1)*(end-start)));
   };
   svg.onpointerdown=ev=>{choose(ev);if(ev.pointerId&&svg.setPointerCapture)svg.setPointerCapture(ev.pointerId)};
   svg.onpointermove=ev=>{if(ev.pointerType==='mouse'||ev.buttons===1)choose(ev)};
   range.oninput=()=>at(sampleAt(times,start+Number(range.value)/Number(range.max)*(end-start)));
   range.onkeydown=ev=>{
     const pos=sampleAt(times,picked);
     const key=ev.key;
     const dest={ArrowRight:pos+1,ArrowUp:pos+1,ArrowLeft:pos-1,ArrowDown:pos-1,Home:0,End:steps.length-1};
     if(!Object.hasOwn(dest,key))return;
     ev.preventDefault();at(cap(dest[key],0,steps.length-1))
   };
   at(sampleAt(times,picked));
 })
}
const series=(name,rows,field,scale=1,time=1,opts={})=>({name,rows:rows.map(r=>[r[0]*time,r[field]*scale]),...opts});
const trialTabs={land:'Landing',arm:'Arm contact',finger:'Fingertip',wheel:'Balance',time:'Acceleration',drive:'Speed limit'};
function showPage(){
 const [hash,sub]=location.hash.slice(1).split('/');
 if(hash==='main'&&main.children.length){main.focus();return}
 openSection(hash,sub)
}
function openSection(hash,sub){
 const key=item(names,hash,'start');
 document.body.dataset.ready='no';
 document.body.dataset.page=key;
 resizeTasks.length=0;
 document.title=`${names[key]} · Motor control / E`;
 nav.innerHTML=Object.entries(names).map(([u,s])=>`<a href="#${u}" ${key===u?'aria-current="page"':''}>${s}</a>`).join('');
 $('navChoice').innerHTML=options(names,key);
 const active=nav.querySelector('[aria-current]');
 nav.scrollLeft=active.offsetLeft-nav.offsetLeft-(nav.clientWidth-active.clientWidth)/2;
 main.innerHTML='';
 const route={start:overview,fit:planner,trials:experiments,faults:hazards,control:controller,network:network,price:prices,evidence:sources};
 route[key](sub);
 window.scrollTo(0,0);
 main.focus({preventScroll:true});
 document.body.dataset.ready='yes';
}
function startRevisionE(){
 lastWidth=document.documentElement.clientWidth;
 $('navChoice').onchange=()=>{location.hash=value('navChoice')};
 window.addEventListener('hashchange',showPage);
 window.addEventListener('resize',()=>{
    clearTimeout(resizeTimer);
    resizeTimer=setTimeout(()=>{
       const w=document.documentElement.clientWidth;
       if(w!==lastWidth){lastWidth=w;for (const t of resizeTasks)t.task()}
    },100);
 });
 showPage()
}
