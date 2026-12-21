const el=id=>document.getElementById(id), data=JSON.parse(el('evidence').textContent)
const val=id=>el(id).value, num=id=>Number(val(id)), set=(id,x)=>{el(id).innerHTML=x}
const pct=x=>x==null?'N/A':(100*x).toFixed(1)+'%', money=x=>'$'+x.toFixed(2)
const integer=n=>n.toLocaleString('en-US')
const cols=['#006a67','#bb421e','#5146a2','#344351']
const labels={early:'1 ms recovery',chosen:'Search winner',balanced:'Moderate backing',rounded:'Rounded geometry',pivot:'Captive pivot',rack:'Rack',remote:'Remote cable',default:'Original wide cassette',reference:'$805 reference',C:'Revision C',initial:'Before correction',service:'Reassembled',worn:'Worn and retuned',stale:'Worn with old tuning',refit:'Refitted moderate backing',newfit:'Moderate backing after refit'}
function options(id,names){set(id,Object.entries(names).map(([k,v])=>`<option value="${k}">${v}</option>`).join(''))}
function select(id,list){options(id,Object.fromEntries(list.map(k=>[k,labels[k]])))}
function stat(n,t,style=''){return `<div><strong class="${style}">${n}</strong><small>${t}</small></div>`}
function bar(key,inner,x,marker=null,warn=false){
 return `<div class="row"><div class="line"><b>${key}</b><span>${inner}</span></div><div class="track"><i class="${warn?'warn':''}" style="width:${Math.max(0,Math.min(100,x*100))}%"></i>${marker===null?'':`<em style="left:${100*marker}%"></em>`}</div></div>`
}
const box=(x,y,w,h,c,r=0)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${c}"/>`
const text=(x,y,v,anchor='middle')=>`<text x="${x}" y="${y}" text-anchor="${anchor}">${v}</text>`
const rule=(x,y,X,Y,c='#cddad9')=>`<line x1="${x}" y1="${y}" x2="${X}" y2="${Y}" stroke="${c}" />`
function distribution(){
 const k=data.grid[num('stiff')],r=data.depth[k+' '+val('inspection')],n=num('size')
 const a=r.initial,b=r.final
 set('factor',k+' × 7,185 N/m')
 const q=data.hist[k], px=z=>26+z/30000*560
 let chart=box(px(3400),29,px(18500)-px(3400),119,'#e3f3ed')+text(px(10950),21,'Stiffness check passes')
 const top=Math.max(...q)
 for(let i=0;i<q.length;i++){
   let h=q[i]/top*108
   chart+=box(px(i*500),148-h,8.5,h,(i+.5)*500<3400||(i+.5)*500>18500?cols[1]:cols[0])
 }
 chart+=rule(26,149,586,149)
 for(let z of [0,3400,10000,18500,25000,30000])chart+=text(px(z),167,integer(z)+(z===30000?'+':''))
 chart+=text(306,193,'Observed backing stiffness · N/m')
 set('pad',chart)
 set('counts',stat(integer(a.starts),'Attempts')+stat(integer(b.miss),'Bad units accepted',b.miss?'bad':'good')+stat(integer(b.false_hold),'Good units held'))
 set('dist',bar('First assembly',pct(a.good/a.starts),a.good/a.starts,.95,a.good/a.starts<.95)+bar('With one correction',pct(b.good/b.starts),b.good/b.starts,.995,b.good/b.starts<.995))
 let bins=b['needs'+n], total=b.systems, complete=bins[0]
 set('yield',`<div style="margin:14px 0">${stat(pct(complete/total),'Fully ready after one correction')}</div>`)
 let values=bins.slice(0,5).concat(bins.slice(5).reduce((x,y)=>x+y,0))
 set('hist',values.map((v,i)=>{
    const h=100*v/Math.max(...values),x=7+55*i
    return box(x,125-h,43,h,i===0?cols[0]:cols[1],3)+text(x+21,117-h,v)+text(x+21,144,i===5?'5+':i)
 }).join('')+text(170,167,'Fingers still needing work'))
 set('lot',`${complete} of ${total} simulated systems had all ${n} fingers ready. Assuming independent failures gives ${pct((b.good/b.starts)**n)}. The bars count systems.`)
 set('buildCost',`<b>${money(r.cost)} per accepted finger</b> starting ${r.inventory} for eight on a 24-axis robot. Provisioning for a 99% independent fill chance costs ${money(r.stocked)}.`)
}
const tasks=['Gentle touch','Fragile object','±1 gf step','Hold pressure','Build strength','Lift','Rescue slip','Unexpected contact','Place and release','Track at 5 Hz']
function comparison(){
 const k=val('panel'),name=val('arm'),q=data.panels[k][name],s=q.extended,service=k==='service'
 const mode=val('outcome'),target=service?.95:.9
 const supported=s.support&&s.mean!==null&&!s.empty
 let html='',detail='<table><thead><tr><th>Task</th><th>Baseline</th><th>Wins</th><th>Same wins</th><th>Lost</th><th>Gained</th></tr></thead><tbody>'
 tasks.forEach((title,i)=>{
   const t=q.tasks[i+1]
   const x={match:s.matches[i],raw:t.done,loss:t.refused,trips:t.trips,travel:t.excursion}[mode]
   const n=mode==='match'?s.denominators[i]:t.attempts
   const f=n?x/n:0
   html+=bar((i+1)+' · '+title,integer(x)+' / '+integer(n)+' · '+pct(n?f:null),f,mode==='match'?.75:null,mode==='match'?f<.75:mode!=='raw')
   detail+=`<tr><td>${title}</td><td>${t.baseline}</td><td>${t.done}</td><td>${t.matched}</td><td>${t.lost}</td><td>${t.gained}</td></tr>`
 })
 set('details',detail+'</tbody></table>');set('jobs',html)
 const baseline=service?(name==='newfit'?'moderate backing before refit':'original winner after correction'):'$805 precision reference'
 set('legend',mode==='match'?`Compared with the ${baseline}. Markers show the 75% family floor. Task 7 uses the independent supplementary panel.`:'All attempts on the ordinary panel. Refused tasks stay in the denominator. Failures may have several causes.')
 const ok=service?s.service_rule:s.passes_statistical_rule
 set('verdict',`<p class="caption">Mean retention</p>${stat(pct(s.mean),supported?'95% interval '+pct(s.lower)+' to '+pct(s.upper):'Insufficient reference successes',ok?'good':'bad')}<p style="margin:10px 0"><b>${name==='reference'?'Reference compared with itself':ok?'Statistical rule met':supported?'Below the target':'Unresolved'}</b></p><p class="note">Target ${pct(target)} for both the mean and the lower bound. Each family needs at least 24 baseline wins. Resampling keeps each 24-axis system together.</p>`)
 const t=q.tasks[7]
 set('seventh',`<div class="seq">${stat(t.moved,'Moved')+stat(t.actual,'Caught moving')+stat(t.trips,'Trips')}</div><p>${t.passive} held without a qualifying alarm. ${t.refused} could not start. ${t.matched} of ${t.baseline} baseline wins repeated on the ordinary panel.</p>`)
}
function experiment(){
 const ids=Object.keys(data.panels[val('panel')])
 select('arm',ids);comparison()
}
function initialize(){
 const s=data.panels.fresh.balanced.extended,q=data.production.balanced_typical
 set('intro',data.intro)
 set('head',stat(money(q.cost),'Legacy installation estimate per finger')+stat(pct(q.final.good/q.final.starts),'Correct clearances after one repair')+stat(pct(s.mean),'Mean ten-task retention · fresh panel',s.passes_statistical_rule?'good':'bad'))
 select('actor',data.designs)
 options('condition',{new:'New orientation',released:'After a heavy squeeze',turned:'Turn after releasing',remount:'Remounted sensor',pad:'13% heavier pad',warm:'10 °C warmer',leads:'Cable bending',shear:'Side force',flat:'All readings in one plane',touched:'Touched during calibration'})
 options('offer',data.offers)
 options('gesture',{usual:'Normal turn',opposite:'Turn the other way',slow:'Slow turn',slide:'Translate without rotating',diagonal:'Arbitrary turn axis',faster:'Faster turn',vibration:'Flexible support',skew:'Late sensor',changed:'Heavier tip',shake:'Stray touch'})
 options('camera',{rectified:'Raised marks, corrected perspective',unrectified:'Raised marks, uncorrected',flat:'Marks near the scale',cradle:'Phone in a cradle',small:'Lower resolution',blur:'Defocus',small_blur:'Low resolution and defocus',copy:'Photocopied scale',lens:'Lens distortion',wrong_plane:'One raised edge',wrong_view:'Raised edge and tilted phone'})
}

const series={
 grip:[['command','Request'],['peak','Both pads, peak'],['estimated','Estimate L'],['left','Actual L']],
 load:[['shear','Actual'],['reading','Measured']],
 height:[['height','Object height']],
 travel:[['travel','Mechanism travel']]
}
let timer=0
function stop(){clearInterval(timer);timer=0;set('play','Play')}
function play(){
 if(timer){stop();return}
 if(num('time')>=599)el('time').value=-50
 set('play','Pause')
 timer=setInterval(()=>{el('time').value=num('time')+4;replay();if(num('time')>=599)stop()},25)
}
function replay(){
 const r=data.traces[val('actor')][num('case')],m=r.metric,h=r.samples
 const t=num('time'),j=t+50,key=val('signal'),list=series[key]
 set('stamp',t+' ms');el('play').disabled=!h
 set('badge','Page '+r.page+' · object '+r.pair+' · '+r.mass_g.toFixed(0)+' g')
 if(!h){
  stop()
  for(let id of ['trace','lines','readouts','sketch'])set(id,'')
  set('story','The station held at least one finger. No grasp trace exists. This counts as a lost job.')
  return
 }
 const bounds={grip:[0,Math.max(8,Math.ceil(Math.max(...h.peak))),7.5],load:[Math.floor(Math.min(0,...h.reading,...h.shear)),Math.ceil(Math.max(...h.reading,...h.shear)),null],height:[0,22,18],travel:[0,Math.max(9,Math.ceil(Math.max(...h.travel))),8]}
 let [lo,hi,threshold]=bounds[key],px=i=>47+592*i/649,py=f=>235-210*(f-lo)/(hi-lo)
 let svg=box(px(50),25,px(649)-px(50),210,'#f5f7f5')
 for(let i=0;i<=4;i++){
    let v=lo+(hi-lo)*i/4
    svg+=rule(47,py(v),640,py(v))+text(40,py(v)+5,Number(v.toFixed(2)),'end')
 }
 for(let x of [-50,0,100,200,300,400,500,599]){
    svg+=text(px(x+50),256,x)+rule(px(x+50),25,px(x+50),235,x===0?'#3c4e58':'#e2e9e6')
 }
 svg+=text(346,275,'Time after friction change · ms')
 if(threshold!==null)svg+=rule(47,py(threshold),640,py(threshold),'#b65a06')+text(638,16,'Limit '+threshold+(key==='grip'?' N':' mm'),'end')
 let legend=''
 list.forEach(([field,label],k)=>{
    legend+=`<span style="color:${cols[k]};margin-right:12px;font-size:13px">${k===0?'┄':'━'} ${label}</span>`
    const points=h[field].map((v,i)=>px(i).toFixed(1)+','+py(v).toFixed(2)).join(' ')
    svg+=`<polyline points="${points}" stroke="${cols[k]}" stroke-width="1.9" fill="none" ${k===0&&list.length>1?'stroke-dasharray="5 4"':''}/>`
 })
 svg+=rule(px(j),20,px(j),235,'#172934')
 list.forEach(([field],k)=>{svg+=`<circle cx="${px(j)}" cy="${py(h[field][j])}" r="4" fill="${cols[k]}" stroke="white"/>`})
 set('lines',legend);set('trace',svg)
 set('readouts',stat(h.command[j].toFixed(2)+' N','Requested')+stat(h.estimated[j].toFixed(2)+' N','Estimated L')+stat(h.left[j].toFixed(2)+' N','Actual L'))
 const bottom=154-4.9*h.height[j],dist=6+Math.max(0,7-h.left[j])*1.5
 const pad=(x,f)=>box(x,23,30,65,'#c1dcd6',6)+box(x+3,78,24,7,cols[0],3)+text(x+15,14,f)
 let draw=box(36,154,245,4,'#29414c',1)+box(114,bottom-48,96,48,'#f4ca88',6)+text(162,bottom-20,h.height[j].toFixed(1)+' mm')+pad(84-dist,'L')+pad(210+dist,'R')
 draw+=text(162,175,h.trip[j]?'Trip':h.alarm[j]?'Alarm active':'No alarm yet')
 set('sketch',draw)
 const reason=m.refused?'Refused':m.success?'Caught and held':m.trip?'Protection tripped':m.false?'False alarm':!m.detected?'No timely alarm':m.peak_N>7.5?'Over 7.5 N':m.travel_mm>8?'Beyond travel':m.slide_mm>2?'Over 2 mm sliding':m.held_min_mm<18?'Object fell too far':!m.recovered?'Still moving':'Control failed'
 set('story',`<h3 class="${m.success?'good':'bad'}">${reason}</h3><p>Peak ${m.peak_N.toFixed(2)} N · slide ${m.slide_mm.toFixed(2)} mm · ${m.alarm_ms==null?'no alarm':'alarm at '+m.alarm_ms.toFixed(1)+' ms'}</p><p class="note">An equal pinch would need ${r.static.toFixed(2)} N per side to stay put and ${r.kinetic.toFixed(2)} N to balance weight while sliding. The outcome uses the whole trace.</p>`)
}
function motion(){
 const q=data.gravity[val('condition')]
 set('motion',Object.entries({none:'Fixed zero',nominal:'Assume 5 g',pairs:'Fit one axis',fitted:'Fit three axes',direction:'Also model release'}).map(([k,label])=>{
   let r=q[k],amount=r.ok/12000
   return bar(label,integer(r.ok)+' · '+pct(amount),amount)
 }).join('')+`<p class="note">${integer(12000-q.fitted.valid)} rejected fits in the three-axis case. A refusal counts as unsuccessful.</p>`)
 let m=num('mass'),l=num('offset'),err=m*(l/1000)*.42*(Math.PI/.29)**2/9.80665
 set('grams',m+' g');set('mm',l+' mm')
 set('lever',stat(err.toFixed(2)+' gf','Peak uncompensated force equivalent',err>.5?'bad':'good')+bar('Half-gram error budget',Math.round(err/.5*100)+'% used',err/3,.5/3,err>.5)+`<p>For this movement, stay within ${(500*9.80665/(m*.42*(Math.PI/.29)**2)).toFixed(1)} mm to keep this error below 0.5 gf, or account for rotation.</p>`)
}
function dollars(){
 const x=data.prices[val('offer')],b=x.budget,w=x.outcomes,manual=b.pay===0
 el('pay').disabled=manual
 let h=manual?0:num('pay'),e=num('extra')
 set('payVal',money(h));set('extraVal',e+' min')
 const labor=(manual?0:x.parts.labor*h/b.pay)+e*h*w.starts/(60*b.lot)
 const total=x.labor_free+labor
 set('price',stat(money(total),'Per accepted finger · '+(total<150?'below':'at or above')+' $150',total<150?'good':'bad')+Object.entries(data.categories).map(([k,v])=>{
    let amount=k==='labor'?labor:(x.parts[k]||0)
    return amount?bar(v,money(amount),amount/total):''
 }).join(''))
 set('share',`<h3>${w.starts} starts for ${b.lot} fingers</h3>
 <p>Shared by ${b.active} powered axes. The station serves ${b.life} fingers.</p>
 <p>${(x.minutes+e).toFixed(1)} minutes per start before shared setup and installation. ${manual?'Your time is unpaid.':'Includes attendance during part of the automatic checks.'}</p>
 <p>${money(x.allowances)} in engineering allowances. ${money(x.annual)} annual service sensitivity at the scenario’s original wages.</p>
 <p>Independent chance of filling the order from stock is ${pct(w.with_stock)}. One bad reference can affect every start.</p>`)
}
function station(){
 const fault=val('wiring'),r=data.registration[val('gesture')][fault],anchor=val('anchor')
 const swapped=fault==='both'||fault==='reversed',bad=fault!=='correct'||anchor!=='anchored'
 const map=fault==='both'?[3,2,1,0]:fault==='middle'?[0,2,1,3]:[0,1,2,3]
 const x=k=>57+k*102, loaded=anchor==='anchored'?0:3
 let svg=text(210,15,'Physical order')+box(22,65,376,10,'#bbd4ce')
 map.forEach((s,k)=>{
   const c=s===k?cols[0]:cols[1]
   svg+=box(x(k)-24,26,48,62,k===loaded?'#ffe4c1':'#e1f2ec',7)
    +text(x(k),49,String.fromCharCode(65+k))+text(x(k),73,k===loaded?'100 g':'')
    +`<path d="M ${x(k)} 89 C ${x(k)} 114 ${x(s)} 122 ${x(s)} 146" fill="none" stroke="${c}" stroke-width="2.5"/>`
    +text(x(k),165,'Input '+(k+1))
 })
 svg+=text(210,195,'End sensors read '+(swapped?'right / left':fault==='duplicate'?'left / left':'left / right'))
 set('route',svg)
 set('identity',[['Compare ends',r.before],['Check all four positions',r.identified],['Also check the weight',r[anchor]]].map(([k,v])=>bar(k,integer(v)+' / 1,200',v/1200,null,bad)).join(''))
 set('lesson',bad?(r[anchor]?'<b class="bad">'+integer(r[anchor])+' false clearances.</b> An apparently consistent system can be wrong.':'No faulty setups cleared in this simulation. The check can also hold good assemblies if the movement tells it too little.'):'Correct wiring. '+integer(1200-r[anchor])+' held for further inspection.')
 const o=data.camera[val('camera')]
 set('precision',bar('6 mm stroke',o.sd_um[0].toFixed(1)+' µm',o.sd_um[0]/150,32/150,o.sd_um[0]>32)+bar('Pad height',o.sd_um[2].toFixed(1)+' µm',o.sd_um[2]/550,50/550,o.sd_um[2]>50)+`<p>${integer(o.final.good)} good builds out of 12,000. ${o.final.miss} faulty builds cleared.</p>`)
 const q=data.repairs['default_'+val('serviceEnv')][val('servicePart')]
 set('repair',[['After service',q.first],['With one more correction',q.repair]].map(([k,x])=>{const v=x.hands['48'];return bar(k,v.pass_all+' / '+v.total,v.pass_all/v.total)}).join(''))
}
function update(){distribution();comparison();replay();motion();station();dollars()}
initialize();experiment();update()
for(let id of ['stiff','inspection','size'])el(id).oninput=distribution
el('panel').oninput=experiment
for(let id of ['arm','outcome'])el(id).oninput=comparison
for(let id of ['time','case','actor','signal'])el(id).oninput=()=>{stop();replay()}
el('play').onclick=play
for(let id of ['mass','offset','condition'])el(id).oninput=motion
for(let id of ['gesture','wiring','anchor','camera','serviceEnv','servicePart'])el(id).oninput=station
for(let id of ['offer','pay','extra'])el(id).oninput=dollars
document.body.dataset.ready='yes'
