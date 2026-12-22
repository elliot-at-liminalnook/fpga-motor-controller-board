function legSet(caseId,law=10055,spring=28,L=0){
 return D.legs.find(r=>r.case===caseId&&r.id===law&&r.spring===spring&&r.L===L)
}
function overview(){
 main.innerHTML=`<article class="overview">
 <div class="pitch">
 <p class="eyebrow">Universal motor controller &nbsp; / &nbsp; Revision E</p>
 <h1>Start with the job at the joint.</h1>
 <p class="lead">A finger needs to feel first contact. A leg needs to absorb an impact. Give both the same control interface, then choose the power electronics and sensors for the job.</p>
 <div class="btnrow">${button('#fit','Check a motor')}${tool('control','See the controller')}</div>
 <div class="studymeta"><span>22 commercial motors</span><span>9 jobs</span><span>Offline simulation</span></div>
 </div>
 <div class="feature dark">
 <div class="between"><div><div class="eyebrow">Try a landing</div><h2>Same drive, faster drop</h2></div><div id="heroRate">1.2 m/s</div></div>
 <div class="herovis" id="heroPlot"></div>
 <div class="herofoot">
 ${toggles('heroChoice',{standard:'1.2 m/s',fast:'1.5 m/s'},'standard','Approach speed')}
 <a href="#trials/land" class="linkbutton">Inspect trials <span aria-hidden="true">→</span></a>
 </div>
 <p class="heroNote" id="heroNote" aria-live="polite"></p>
 </div></article>
 <div class="opening">
 <div><div class="kicker">01 &nbsp; Recommended direction</div><h3>Local control at each drive</h3>
 <p class="note">Keep fast control local. Use programmable logic to check motion and protect the event history. An independent circuit still needs the last word.</p>${tool('control','Compare architectures')}</div>
 <div><div class="kicker">02 &nbsp; Hardware decision</div><h3>The power stage stays on hold</h3>
 <p class="note">A moving motor can drive current after shutdown. In the sudden supply-loss model, 306 of 576 cases exceeded 72 A.</p>${tool('faults','Follow a fault')}</div>
 <div><div class="kicker">03 &nbsp; Estimated cost</div><h3>$269 drive, $1,204 installed</h3>
 <p class="note">Per axis in the earlier 24-axis, 10:1 joint budget. Excludes motor and mechanism. The later 12:1 design still needs pricing.</p>${tool('price','See where the money goes')}</div>
 </div>
 <div class="air">${section('One controller, very different jobs','Start with an interaction you care about. Each comparison uses recorded outcomes.')}</div>
 <div class="story">
 ${[
 ['finger','01','A delicate grasp','0.39 gf','A tiny offset broke the obstacle task even though the object was never touched in the open-air check.','finger'],
 ['wheel','02','A balancing wheel','128 / 128','A separate wheel sensor caught both built-in readings freezing. Losing all three together still escaped.','wheel'],
 ['arm','03','An arm near a wall','70 N','A fast collision can reach high force before a retreat helps. Try changing the response while a second reading arrives.','arm'],
 ['drive','04','A high-speed joint','4 reversals','A commanded push became a brake. The drive ran out of voltage and reported no error.','drive']
 ].map(([hash,num,title,metric,line,art])=>`<a class="storyitem" href="#trials/${hash}"><div class="between"><span class="kicker">Trial ${num}</span>${smallIcon(art)}</div><h3>${title}</h3><strong>${metric}</strong><p>${line}</p><span class="storyopen">Open trial ↗</span></a>`).join('')}
 </div>
 <div class="air grid2">
 <div class="panel"><div class="eyebrow">The primary product</div><h3>A controller you can use with your own mechanism</h3>
 <p class="note">The setup planner accepts an outside motor description. The drive needs a checked job, local measurements and a defined response to lost communication. It has no dependency on the sample finger, wheel or leg.</p>
 ${refs(['BUILDER','Setup guide'],['TRACE','29 design lessons'],['../..'+'/ARCHITECTURE.md','Architecture'])}</div>
 <div class="panel"><div class="eyebrow">What this study establishes</div><h3>A testable design direction</h3>
 <p class="note">The servo code, digital checks and models ran offline. Terminal power, overvoltage, timing, independent stopping and unpowered load support still need physical evidence. No board was designed for this revision.</p>
 ${refs(['FINDINGS','Owner summary'],['COMMERCIAL','Market comparison'],['../../reve/README.md','Reproduce'])}</div>
 </div>`;
 let state='standard';
 function stage(){
   const trial=legSet(state);
   const example=D.land.find(r=>r.device===13180&&r.id===10055&&r.spring===28&&r.L===0&&r.case===state);
   const ok=!example.impact;
   text('heroRate',f(trial.speed,1)+' m/s');
   paintWhenSized('heroPlot',holder=>{
     const width=Math.max(238,holder.clientWidth),mobile=width<395;
     const H=mobile?205:222,start=29,end=width-5,top=20,base=H-25;
     const x=v=>start+(end-start)*v/120, y=v=>base-(base-top)*v/420;
     const rows=D.leg[`13180_${state}_10055`].filter(r=>r[0]<=2400);
     const path=linePath(rows,r=>x(r[0]*.05),r=>y(r[4]));
     const high=rows.reduce((u,v)=>u[4]>v[4]?u:v);
     const mark=ok?'#abedc4':'#ff996e';
     holder.innerHTML=`<div class="between heroheaders"><span>Ground force · N</span><span>Assembly 13180</span></div>
      <svg role="img" aria-label="Ground force after release. ${f(example.ground)} newtons peak." viewBox="0 0 ${width} ${H}">
       <defs><linearGradient id="wash" x1="0" y1="0" x2="0" y2="1"><stop stop-color="${mark}" stop-opacity=".38"/><stop offset="1" stop-color="${mark}" stop-opacity=".01"/></linearGradient></defs>
       ${[0,100,200,300,400].map(v=>`<path d="M${start} ${y(v)}H${end}" stroke="#38605f"/><text x="${start-6}" y="${y(v)+4}" text-anchor="end">${v}</text>`).join('')}
       ${[0,30,60,90,120].map(v=>`<text x="${x(v)}" y="${H-4}" text-anchor="${v===120?'end':'middle'}">${v}${v===120?' ms':''}</text>`).join('')}
       <path d="${path}L${end} ${base}H${start}Z" fill="url(#wash)"/>
       <path d="M${start} ${y(327.54)}H${end}" stroke="#ffc398" stroke-dasharray="4 4"/>
       <text x="${end-3}" y="${y(327.54)-6}" text-anchor="end" style="fill:#ffcea6">328 N warning</text>
       <path d="${path}" fill="none" stroke="${mark}" stroke-linejoin="round" stroke-width="2.6"/>
       <circle cx="${x(high[0]*.05)}" cy="${y(high[4])}" r="4" stroke="${mark}" stroke-width="2" fill="#113435"/>
       <text x="${x(high[0]*.05)}" y="${Math.max(10,y(high[4])-13)}" text-anchor="middle" style="fill:${mark};font-weight:700">${f(example.ground)} N</text></svg>`
   });
   el('heroNote',`<b class="${ok?'positive':'amber'}">${trial.clear} of ${trial.n}</b> assemblies settled within the impact and electrical checks. ${ok?'Try the faster approach.':'The faster drop left too little room to slow down.'}`)
 }
 onToggle('heroChoice',k=>{state=k;stage()});stage()
}
function smallIcon(k){
 const stroke={
 finger:'M12 32V20c0-4 5-4 5 0V9c0-4 5-4 5 0v10V6c0-4 5-4 5 0v13V9c0-4 5-4 5 0v16l3-3c4-4 7 0 4 4l-8 10H18z M18 36v4h13v-4',
 wheel:'M8 26a14 14 0 1 1 28 0a14 14 0 1 1-28 0M18 26a4 4 0 1 0 8 0a4 4 0 1 0-8 0M22 22L13 5M4 40h36',
 arm:'M6 39h28M10 39v-6h18v6M18 33L7 16L23 5l13 10M18 33l4-5M11 16l12-7M32 12l-2 7 4 4M37 15l4 4-4 5M12 16a4 4 0 1 0-8 0a4 4 0 1 0 8 0',
 drive:'M15 6h14v4l5 3 4-2 4 9-4 3v5l3 2-6 8-4-2-4 2v4H16v-4l-4-3-4 2-5-8 4-3v-5l-4-3 6-8 4 2 3-2zM14 24a8 8 0 1 1 16 0a8 8 0 1 1-16 0'
 };
 return `<svg width="48" height="48" viewBox="0 0 46 46" aria-hidden="true"><path d="${stroke[k]}" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round" fill="none"/></svg>`
}
