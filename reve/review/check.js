// Injected only into a disposable copy, in the existing closure after first render.
const qa={errors:[],pages:[],links:new Set(),views:0,graphs:0,points:0};
let here='overview';
function insist(x,what){
 if(!x&&qa.errors.length<30)qa.errors.push(here+' :: '+what)
}
window.addEventListener('error',ev=>insist(false,'window '+ev.message+' @'+ev.lineno));
function reviewView(checkLinks=false){
 const text=main.textContent;
 insist(!/\b(undefined|Infinity|NaN|null)\b|\[object Object\]/.test(text),'undefined text '+text.match(/.{0,18}\b(undefined|Infinity|NaN|null)\b.{0,35}/)?.[0]);
 insist(main.querySelectorAll('h1').length===1,'page heading');
 insist(document.body.dataset.ready==='yes','incomplete');
 const maxW=document.documentElement.clientWidth;
 if(document.documentElement.scrollWidth>maxW+1&&!qa.errors.some(x=>x.startsWith(here.split(' ')[0]+' :: width'))){
   const leaks=all('main *').filter(node=>!node.closest('.hscroll')&&node.getBoundingClientRect().right>maxW+1);
   qa.errors.push(here.split(' ')[0]+' :: width '+maxW+' '+leaks.slice(0,6).map(n=>n.tagName+'#'+n.id+'.'+n.className+' '+Math.round(n.getBoundingClientRect().right)))
 }
 const ids=all('[id]').map(x=>x.id);
 insist(ids.length===new Set(ids).size,'duplicate id '+ids.filter((x,i)=>i!==ids.indexOf(x)));
 for(const a of all('svg.graph')){
  insist(!/Infinity|NaN|undefined/.test(a.innerHTML),'invalid plot');
  insist(a.querySelectorAll('path[d^=M]').length>1,'empty graph');qa.graphs++
 }
 if(checkLinks){
  for(const a of all('a[href]')){
    const q=a.getAttribute('href');
    if(q.startsWith('#')){
     const [page,sub]=q.slice(1).split('/');
     insist(page==='main'||Object.hasOwn(names,page),'bad anchor '+q);
     if(page==='trials'&&sub)insist(Object.hasOwn(trialTabs,sub),'bad trial '+q)
    }else if(!q.startsWith('https://'))qa.links.add(q)
  }
  for(const u of all('input,select',main)){
    insist(u.getAttribute('aria-label')||u.labels.length,'unlabeled '+u.id)
  }
 }
 qa.views++
}
function setControl(id,v,see=false){
 const u=$(id);insist(u,'missing control '+id);
 u.value=v;
 insist(u.value===String(v),'no option for '+id+' / '+v);
 u.dispatchEvent(new Event('input',{bubbles:true}));
 if(see)reviewView()
}
function overEach(id,action=()=>reviewView()){
 const original=value(id);
 for(const opt of [...$(id).options]){
   const prev=here;here=prev+' '+id+'='+opt.value;
   setControl(id,opt.value);action();here=prev
 }
 setControl(id,original)
}
function slide(){
 for(const u of all('input[type=range]',main)){
   for(const v of [0,100000,45000]){
     u.value=v;u.dispatchEvent(new Event('input'));
     insist(u.getAttribute('aria-valuetext')&&!u.getAttribute('aria-valuetext').includes('NaN'),'bad sampler '+v)
   }
   u.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowLeft'}))
 }
}
function press(selector){
 for(const b of all(selector,main)){
  const prev=here;
  here+=' '+b.parentNode.id+'/'+b.dataset.value;
  b.click();slide();reviewView(true);here=prev
 }
}
function visit(key,sub){
 here=key+(sub?'/'+sub:'');
 openSection(key,sub);
 insist(value('navChoice')===key,'bad navigation');qa.pages.push(here);
 reviewView(true);slide()
}
try{
 visit('start');press('[data-value]');
 for(const k of Object.keys(trialTabs)){
  visit('trials',k);
  const sels=all('select',main);
  for(const u of sels)overEach(u.id,()=>{slide();reviewView(true)});
  if(k==='arm'){
   $('falseArm').click();
   insist(value('armScene')==='air_shared_fake_2790_1','false arm');
   overEach('armScene',()=>press('#armField button'))
  }else if(k==='drive'){
   overEach('driveID',()=>overEach('loadL',()=>press('#driveField button')))
  }else if(k==='land'){
   overEach('landCase',()=>overEach('landDevice',()=>{reviewView(true);slide()}));
   overEach('landWindow',()=>press('#landField button'))
  }else if(k==='finger')overEach('gripPair',()=>overEach('gripMaterial',()=>press('#gripField button')));
  else if(k==='wheel')overEach('wheelCase',()=>press('#wheelField button'));
  else press('[data-value]')
 }
 visit('fit');
 for(const p of D.points){
   const r=estimate(D.motors[p.key].model,p);
   for(const k of ['peak_phase_A','shaft_rpm','electrical_Hz','joint_W','shaft_W','winding_W','ideal_dc_V']){
      insist(p[k]==null?r[k]==null:Math.abs(p[k]-r[k])<=.00000051,'manual calculator '+p.key+'/'+p.case+'/'+k)
   }
   qa.points++
 }
 insist(qa.points===154,'point count');
 overEach('motor',()=>{reviewView(true);$('allInputs').click();insist($('missing').textContent.includes('All proposed'),'complete signals');$('removeInputs').click();insist($('missing').textContent.includes('left'),'missing signals')});
 overEach('job',()=>reviewView(true));
 overEach('example');setControl('compare_ratio','0');insist($('nominal').textContent.includes('Review the input'),'invalid ratio');
 visit('faults');
 insist($('coastAnswer').textContent.includes('306 / 576'),'lost supply');
 insist($('whyGuard').textContent.includes('18.176 A'),'paired legs');
 overEach('permission');setControl('permission','both');insist($('whyGuard').textContent.includes('No disagreement'),'joint loss');
 overEach('stripFault');setControl('stripFault','silent');insist($('stripDetail').textContent.includes('misses the goal'),'third loss');
 overEach('engagement');setControl('engagement','10');insist($('timingCost').textContent.includes('only 111'),'tolerance corner');
 overEach('disturbance');overEach('withdraw');press('[data-value]');
 visit('control');overEach('ratePort',()=>overEach('levelPort',()=>overEach('syncPort')));press('[data-value]');
 visit('network');overEach('axisCount',()=>overEach('axisGroup',()=>overEach('logRate',()=>overEach('traffic'))));
 overEach('recordRate',()=>overEach('recordCause',()=>overEach('recordError')));
 visit('price');insist($('priceSummary').textContent.includes('$1,203.89'),'base basket');
 insist(budgets.length===2430,'costs');
 for(const r of budgets)insist(Object.hasOwn(designs,r.design)&&Object.hasOwn(variants,r.scenario)&&r.gate==='hold','unknown budget');
 overEach('hardware');overEach('scenario');overEach('quantity');overEach('inStock');overEach('channel');
 setControl('offerQuery','C114408');insist($('offerTable').textContent.includes('STM32H743ZIT6'),'order code');
 setControl('filterStock','zzzz');insist(!$('material').querySelector('tbody tr'),'empty stock');
 visit('evidence');
 overEach('needId');overEach('inputType',()=>reviewView(true));
 while(!$('nextDoc').disabled){$('nextDoc').click();reviewView(true);insist(qa.views<1000,'endless index');if(qa.views>=1000)break}
 $('previousDoc').click();setControl('docSearch','estimated impossible doc 1234567');
 insist($('docCount').textContent==='No matching notes','empty notes');
 setControl('docSearch','wheel');insist($('docList').querySelector('a'),'query');
 for(const [k]of D.docs)qa.links.add(k+'.md')
}catch(error){
 insist(false,String(error)+'\n'+error.stack)
}
qa.links=Array.from(qa.links).sort();
qa.width=window.innerWidth;qa.content=document.documentElement.clientWidth;
parent.document.getElementById('outcome').textContent=JSON.stringify(qa)
