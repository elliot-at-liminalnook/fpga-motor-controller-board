const trialTitles={
 land:['Can the leg stop without hitting too hard?','Compare 64 assemblies with the same motor and gearbox. A clean landing must settle within 400 ms and avoid the impact, current, travel and supply warnings.'],
 arm:['A false alarm can move the arm','The hand reports contact. While a second sensor catches up, the local controller can change how much of the proposed current it accepts.'],
 finger:['A fraction of a gram can fool a finger','The sensor measures pressure after friction in the gears and tendon. Its zero can drift far enough to report contact in open air.'],
 wheel:['Two agreeing sensors can both be wrong','A balancing wheel needs to know its real motion. Compare the rotor signals with a second optical target fixed to the wheel.'],
 time:['Can the host give the motor more time?','Stretch a trajectory only when the motion plan allows a later arrival. The controller still tracks it locally.'],
 drive:['When a push becomes a brake','A larger gear multiplies torque and spins the motor faster. If the motor generates more voltage than the controller can oppose, it can push the wrong way.']
};
function experiments(sub){
 const which=item(trialTabs,sub,'land');
 const [title,desc]=trialTitles[which];
 main.innerHTML=`<p class="eyebrow">Recorded experiments</p>${tabs('trials',trialTabs,which)}
 <div class="subhead"><h1>${e(title)}</h1><p class="lead">${e(desc)}</p></div><div id="trial"></div>`;
 ({land:legTrial,arm:()=>armTrial(),finger:()=>handTrial(),wheel:()=>wheelTrial(),time:()=>motionTrial(),drive:()=>driveTrial()})[which]()
}
const bar=(name,v,max,color,label=f(v))=>`<div class="bar"><div class="between bar-label"><span>${e(name)}</span><strong>${e(label)}</strong></div><div class="indicator"><span style="width:${cap(v*100/max,0,100)}%;--c:${color}"></span></div></div>`;
function segmentTitle(number,title,note=''){
 return `<div class="eyebrow">${e(number)}</div><h3>${e(title)}</h3>${note?`<p class="note">${e(note)}</p>`:''}`
}
function graphPick(id,items,current){
 return `<div class="space">${toggles(id,items,current,'Plot measurement')}</div><div id="history" class="block"></div>`
}
function legTrial(){
 const choices={
   standard:['Retuned · 1.2 m/s','standard',10055,'The 22 rad/s response and a damping ratio of 1 reduced the worst final speed. The largest force was less than 4 N below the warning.'],
   prior:['Prior gains · 1.2 m/s','standard',229,'The original 32 rad/s law uses a damping ratio of 0.75. Four legs were still moving too fast in the final 40 ms.'],
   fast:['Retuned · 1.5 m/s','fast',10055,'Sixty landings crossed the impact warning. Four stopped early. Those groups overlap. Settling alone would count 60 as successful.'],
   lying:['Old feedback · 1.2 m/s','lying',10055,'Feedback was 2 ms old and labeled 0.5 ms. Motion still passed. Always check sensor time independently.']
 };
 el('trial',`<div class="panel">
 <div class="formrow">${pick('landCase','Response and descent',Object.entries(choices).map(([k,v])=>[k,v[0]]),'standard')}
 ${pick('landDevice','Example assembly', [13160,13180,13200,13223].map(k=>[k,`No. ${k}`]),13180,'narrow')}
 ${pick('landWindow','Time after release',{all:'Whole drop',first:'First 50 ms',last:'Last 40 ms'},'all','narrow')}</div>
 <div class="metricsWrap" id="landFacts" aria-live="polite"></div>
 <div class="splitL rigview"><div>
 <div class="between"><h3 id="runName">One recorded drop</h3>${tag('Simulation')}</div>
 ${graphPick('landField',{force:'Force',travel:'Compression',current:'Current',speed:'Body speed',voltage:'Supply'},'force')}
 <p class="caption space" id="graphNotes"></p></div>
 <div class="mechanism"><div class="kicker">Position at the cursor</div><div id="rigDrawing"></div><div class="caption">Vertical motion enlarged. The upper foot sits above the plate. Plate motion comes from the bottom mass in the model.</div></div>
 </div></div>
 <div class="block grid2"><div class="panel">
 ${segmentTitle('The full group','Every landing in this condition')}
 <div id="allLand"></div></div>
 <div class="panel">${segmentTitle('Control decision','Keep the configuration with the hardware')}
 <div id="landRead"></div>
 <p class="note">The 12:1 M8325s leg carries 8 kg over a sprung 50 g plate. It uses compression readings at 2,000 samples per second. Only the simulation knows the actual ground force. The controller can react to compression after contact.</p></div></div>
 <div class="panel block">${segmentTitle('Substitution','A change of shoes can invalidate a control profile')}
 ${table(['Matched condition','Settled','Clean','Max force','Final speed¹'],D.legs.map((r,i)=>[
  ['Previous gains','Revised gains','55% winding inductance','Previous moving foot','Faster descent','Incorrect time label'][i],
  `${r.good}/64`,`${r.clear}/64`,`${f(r.worst,1)} N`,r.stops?'Early stops':`${f(r.last_mm_s,1)} mm/s`]),{cls:'bigtable',mark:(_,i)=>i===1})}
 <p class="caption space">¹ Worst absolute body speed over the last 40 ms. The research limits are 30 mm/s and 327.54 N. Each row reuses the same 64 installation draws. The previous foot had a stiffer spring and less rebound damping. All landed within the position and speed limits on it, but 17 hit too hard.</p></div>
 ${refs(['RESPONSE','Gains and comparison'],['TOE','Three moving masses'],['TOUCHDOWN','Why timed retraction lost'],['FLIGHT','Motor and gear'],['leg_gain_fresh-scores.csv','All groups'])}`);
 let field='force',cursor=24;
 function update(){
   const [,k,law,note]=choices[value('landCase')],device=+value('landDevice');
   const seriesKey=`${device}_${k}_${law}`, raw=D.leg[seriesKey];
   const example=D.land.find(r=>r.device===device&&r.case===k&&r.id===law&&r.L===0&&r.spring===28);
   const group=D.land.filter(r=>r.case===k&&r.id===law&&r.L===0&&r.spring===28);
   const totals=legSet(k,law);
   el('landFacts',metrics([
     ['Clean landings',`${totals.clear}<em>/ ${totals.n}</em>`,'Across the group',totals.clear===64?'positive':'amber'],
     ['Largest impact',fmt(totals.worst,'N',1),`${totals.warnings} over warning`],
     ['Peak phase current',fmt(totals.phase,'A',1),'Switched motor model'],
     ['Leg travel',fmt(totals.stroke,'mm',1),'65 mm boundary']
   ]));
   el('landRead',`<p class="note">${e(note)}</p><div class="space">${box('One more check.', 'The assumed supply can take back energy. The study does not establish independent stopping or support if power fails.',true)}</div>`);
   el('runName',`Assembly ${device} <span class="measureTag">${tag(example.clear?'Clean':example.status!=='ok'?'Stop':example.impact?'Impact':'Residual motion',example.clear?'ok':'bad')}</span>`);
   const views={
     force:['Ground force · N','N',[series('Ground',raw,4,1,.05,{wash:true})],
       'Force on the ground is the largest value within each saved 50 µs decision interval.',
       [{v:327.54,desc:'Warning at four times nominal weight'}]],
     travel:['Compression · mm','mm',[series('Actual',raw,3,1000,.05),series('Sensor',raw,8,1000,.05,{dashed:true})],
       'The controller receives delayed, quantized readings. The target after settling is 20–30 mm.',[{v:25,desc:'25 mm target'}]],
     current:['Electrical current · A','A',[series('Requested',raw,5,1,.05,{dashed:true}),series('Torque axis',raw,6,1,.05),series('Phase peak',raw,7,1,.05)],
       'One field-oriented current request produces three switched winding currents. A phase peak can be larger than the request.',
       [{v:42.074,desc:'Possible independent trip at 42.07 A'}]],
     speed:['Downward body speed · m/s','m/s',[series('Body',raw,9,1,.05)],
       'The release speed is positive. Negative motion is rebound. The settling criterion applies over the last 40 ms only.',
       value('landWindow')==='last'?[{v:.03,desc:'±0.03 m/s settling band'},{v:-.03,desc:''}]:[]],
     voltage:['Terminal voltage · V','V',[series('Terminal',raw,10,1,.05)],
       'This source absorbs energy on braking. Supply collapse and finite brake capacity need separate tests.',[]]
   };
   const [title,u,data,label,guide]=views[field];
   const view=value('landWindow');
   const maxTime=raw.at(-1)[0]*.05;
   const start=view==='last'&&maxTime>360?360:0;
   const end=view==='first'?Math.min(50,maxTime):maxTime;
   if(cursor<start||cursor>end)cursor=start+.34*(end-start);
   plot('history',data,{yTitle:title,unit:u,x0:start,x1:end,cursor,zero:field!=='voltage',guides:guide,dp:['speed','voltage'].includes(field)?3:2,
     move:time=>{cursor=time;drawRig(raw[sampleAt(raw,time*20)])}});
   text('graphNotes',`${label} The chart uses saved points, spaced 0.05 ms at first and 0.5 ms after 35 ms. Scores use the full run.`);
   el('allLand',`<div class="dotmatrix">${group.map(r=>`<i class="${r.clear?'good':r.impact?'warn':'stop'}${device===r.device?' focus':''}" title="${r.device} · ${f(r.ground,1)} N · ${r.clear?'clean':r.status!=='ok'?'stopped':r.impact?'impact':'moving'}"></i>`).join('')}</div>
     <div class="key"><span><i style="--line:var(--sea)"></i>${totals.clear} clean</span><span><i style="--line:#d27242"></i>${totals.warnings} high impact</span><span><i style="--line:#696289"></i>${totals.n-totals.clear-totals.warnings} other misses</span></div>
     <p class="note space">One dot per assembly, in device order. The outline marks the example above. An early stop can also hit hard. We count it once, under high impact.</p>`)
 }
 onToggle('landField',k=>{field=k;update()});
 listen('landCase landDevice landWindow',update);update()
}
function drawRig(r){
 const body=46+1000*r[1]*.95;
 const foot=173+1000*(r[1]-r[3])*.95;
 const plate=219+1000*r[2]*.95,low=body+18,high=foot-6;
 const coils=(x,a,b,steps,w)=>Array.from({length:steps+1},(_,i)=>`${i?'L':'M'}${xy(x+(i&&i<steps?(i%2?-w:w):0),a+(b-a)*i/steps)}`).join('');
 const active=r[4]>1;
 el('rigDrawing',`<svg role="img" aria-label="Leg extends from the falling body to the foot and damped plate" viewBox="0 0 275 271">
 <defs><pattern id="floor" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0 V6" stroke="#97aba2" stroke-width="2"/></pattern></defs>
 <path d="M20 228H252V239H20Z" fill="url(#floor)"/>
 <path d="M20 228H252" stroke="#607d73" stroke-width="2"/>
 <path d="M84 ${low}V${high}" stroke="#a9bfb4" stroke-width="22"/><path d="M84 ${low}V${low+37}" stroke="#396e6c" stroke-width="30"/>
 <path d="M44 ${body+8}H127M38 ${foot}H133M38 ${plate}H132" stroke-linecap="round" stroke="#143e40" stroke-width="13"/>
 <path d="${coils(56,foot+6,plate-6,10,7)} ${coils(112,foot+6,plate-6,10,7)}" stroke="#008275" stroke-width="2" fill="none"/>
 <rect x="21" y="${body-22}" width="126" height="35" rx="6" fill="#143e40"/>
 <text x="85" y="${body}" text-anchor="middle" style="fill:white;font-size:14px">8 kg</text>
 <g stroke="#91a89e" stroke-dasharray="3 3"><path d="M104 ${(low+high)/2}H157 M130 ${foot}H157 M134 ${plate}H157"/></g>
 <text x="162" y="${(low+high)/2-4}">Compression</text><text x="162" y="${(low+high)/2+13}" style="font-weight:700;fill:#123b3c">${f(r[3]*1e3,1)} mm</text>
 <text x="162" y="${foot+4}">Foot</text><text x="162" y="${plate+4}">Spring plate</text>
 <path d="M84 251V232 M78 238L84 232 90 238" stroke="${active?'#ac451f':'#879d93'}" stroke-width="2" fill="none"/>
 <text x="97" y="256" style="font-weight:670;fill:${active?'#a33a14':'#516864'}">${active?`${f(r[4],1)} N`:'Airborne'}</text>
 </svg>`)
}
function armTrial(){
 const scenes={slow_36:'Slow approach',fast_24:'Fast approach',sweep_rigid:'Rigid barrier',air_shared_fake_2790_1:'False report in air',wall_both_blind_2790_1:'Both readings blind'};
 const modes={full:'Accept immediately',hold:'Hold previous',zero:'Request zero',half:'Half previous',taper:'Taper over 0.5 ms'};
 const compare={full:'Apply both proposed currents immediately.',half:'Use half the previously accepted values on both motors.',zero:'Request zero current during the wait.',hold:'Keep the previously accepted pair during the wait.',taper:'Reduce the previous currents in ten steps while checking for contact.'};
 const plots={force:'Force at hand',current:'Shoulder current',plan:'Current request',reading:'Sensor versus force'};
 el('trial',`<div class="splitL"><div class="panel"><div class="formrow">
 ${pick('armScene','Situation',scenes,'slow_36')}${pick('armPolicy','While waiting for evidence',modes,'taper')}</div>
 <div id="armFacts" aria-live="polite"></div>
 ${graphPick('armField',plots,'force')}
 <p class="caption space" id="armHint"></p>
 </div><div class="stack"><div class="panel dark">${segmentTitle('The decision window','Half a millisecond','The hand senses pressure. A separate elbow estimate checks torque and acceleration. If the readings disagree, the application has ten current updates before losing permission.')}
 <hr class="hr"><h4 id="armLaw"></h4><p class="note" id="armLawText"></p></div>
 <div class="panel">${segmentTitle('Try the counterexample','Switch to a false report','In free air, tapering cuts the immediate current peak. It also lets the arm do more positive work. In a real reach it can increase force.')}
 <button id="falseArm" class="space">Show the false report</button></div></div></div>
 <div class="panel block">${segmentTitle('Same motion, five response choices','Movement and current tell different stories')}
 <div id="armTable"></div>
 <p class="caption space">Peak phase current uses the first 3 ms from the event. Positive shaft work adds energy delivered by both motors in the first 0.5 ms, without subtracting energy absorbed. Peak force uses the full observation. The chart displays saved frames. Times are relative to initial evidence or the reference event in a blind run.</p></div>
 <div class="block">${box('A loss of permission still leaves a moving arm.','Two emulated processor programs computed motor commands. The mechanical model, analog sensors and switch timing are simulated. Independent support must cover the load after a cutoff.',true)}</div>
 ${refs(['REACTION','Response laws'],['PROVISIONAL','Work and motion'],['CONTACT','Compliance and reach'],['reaction-cases.csv','Event scores'])}`);
 let field='force';
 function render(){
   const scene=value('armScene'),choice=value('armPolicy');
   const set=D.armScores.filter(q=>q.case===scene);
   const a=set.find(r=>r.mode===choice);
   const waves=D.arm[`${scene}_${choice}`],immediate=D.arm[`${scene}_full`];
   text('armLaw',modes[choice]);text('armLawText',compare[choice]);
   el('armFacts',metrics([['Peak ground truth',fmt(a.peak_N,'N',2),'Physical model'],['Shoulder peak',fmt(a.event_H_A,'A',2),'First 3 ms'],['Positive work',fmt(a.positive_window_mJ,'mJ',3),'First 0.5 ms']]));
   const [k,label,unit,pos,desc]={
    force:[1,'Force at contact · N','N',.5,'The model knows the contact force independently of the filtered hand reading. A large force can develop before a reflex helps.'],
    current:[6,'Shoulder phase peak · A','A',.5,'Each sample measures the peak across the modeled winding phases.'],
    plan:[3,'Proposed shoulder current · A','A',.4,'These are proposals before the local safeguard. Applying a different current also changes the next proposal.'],
    reading:[1,'Force at the hand · N','N',.6,'One curve is modeled contact. The other is what the hand reports. In the blind and false-readout cases, those curves diverge.']
   }[field];
   const extra=field==='reading'?series('Hand reading',waves,2):series('Immediate',immediate,k);
   extra.dashed=true;
   const first=series(field==='reading'?'Contact':modes[choice],waves,k,1,1,{wash:true});
   const list=field==='reading'||choice!=='full'?[first,extra]:[first];
   const zoom=field==='current'||field==='plan'||scene.startsWith('air');
   plot('history',list,{unit,yTitle:label,x0:zoom?-1:Math.max(waves[0][0],-4),x1:zoom?3:Math.min(24,Math.max(waves.at(-1)[0],immediate.at(-1)[0])),flags:[{t:0,desc:'Reference event'},{t:.5,desc:'End of waiting window'}],cursor:pos});
   text('armHint',desc);
   const keys=Object.keys(modes);
   el('armTable',table(['Handling','Peak force','Peak phase','Current step','Positive work'],keys.map(k=>{
    const r=set.find(q=>q.mode===k);
    return [modes[k],f(r.peak_N,2)+' N',f(r.event_H_A,2)+' A',f(r.command_step_A,2)+' A',f(r.positive_window_mJ,3)+' mJ']
   }),{mark:(_,i)=>keys[i]===choice,cls:'bigtable'}))
 }
 $('falseArm').onclick=()=>{$('armScene').value='air_shared_fake_2790_1';$('armPolicy').value='taper';$('armField').querySelector('[data-value="current"]').click()};
 onToggle('armField',k=>{field=k;render()});listen('armScene armPolicy',render);render()
}
function handTrial(){
 const versions={far:'Amplified · 4 kHz',warm:'Same · +0.39 gf bias',cold:'Same · −0.39 gf bias',direct:'Direct · 4 kHz',fast:'Amplified · 8 kHz',direct8:'Direct · 8 kHz',near:'Amplified · short link',behind:'Amplified · delayed link',slow:'Amplified · 2 kHz',historic:'Historical model'};
 const tasks={1:'Touch at one gram-force',2:'Avoid crushing a fragile surface',3:'Adjust by one gram-force',4:'Maintain pressure',5:'Go from light to strong and back',8:'Find an obstacle or complete open travel',10:'Follow a 5 Hz command'};
 el('trial',`<div class="splitL">
 <div class="panel">${pick('padMode','Load-cell readout and offset',versions,'warm')}
 <div id="padPlot" aria-live="polite"></div>
 <p class="caption space">Each bar shows successes out of 96 simulated fingers. The same one failed commissioning in each condition. These are seven single-finger tasks from the ten-task benchmark. A gram-force (gf) is the weight of a gram, about 9.81 millinewtons.</p>
 </div>
 <div class="stack"><div class="panel dark">${segmentTitle('Why the zero matters','A false touch in open air','A sensor drift of +0.39 gf looks like 3.8 mN of pressure before contact. That consumes a large part of the 20 mN search signal. The task also requires completing empty travel.') }
 <div id="padChange"></div></div>
 <div class="panel">${segmentTitle('A simple fix has a limit','Verify that the finger is unloaded','Averaging 400 readings at a separately verified zero recovered 94 of 96 warm cases. Two were refused. When the offset appeared after calibration, all 24 fresh challenges still failed.')}</div></div></div>
 <div class="air">${section('Force control and slip recovery are different tasks','These two-finger histories come from a separate brushed-drive experiment. Changing the sensor above does not rerun these grasps.')}</div>
 <div class="panel"><div class="formrow">
 ${pick('gripPair','Recorded finger pair',[[38,'Pair 38'],[54,'Pair 54'],[61,'Pair 61']],54)}
 ${pick('gripMaterial','Contact model',{original:'Original contact',layer4:'Relaxing contact layer'},'layer4')}</div>
 <div class="splitL block"><div>${graphPick('gripField',{height:'Object height',pressure:'Grip force',speed:'Slip speed',current:'Motor draw'},'height')}</div>
 <div><div id="gripFacts"></div><p class="note">Even when pressure reaches its target, the object can keep moving. A normal-force sensor cannot independently measure the grip available along the surface.</p>
 <p class="note">Keep the motion and shear checks. The source current limit and brushed bridge still need separate work. These example traces cannot certify the motor or the driver.</p></div>
 </div></div>
 ${refs(['PORT-HAND','Sensor comparison'],['PORT','Expansion interface'],['GRIP','All ten tasks'],['BRUSH','Winding current'],['CHOP','Brushed protection'])}`);
 function sensor(){
   const k=value('padMode'),samples=D.pads.filter(r=>r.mode===k);
   const compare=samples.find(r=>r.task===8);
   el('padPlot',`<div class="space">${samples.map(r=>bar(tasks[r.task],r.wins,96,r.task===8&&r.wins<95?'#c34b1d':colors[0],r.wins+' / 96')).join('')}</div>`);
   el('padChange',`<div class="big space ${compare.wins===95?'positive':'amber'}">${compare.wins} / 96</div><p class="note">Obstacle tasks completed with this readout. The amplified 4 kHz reference completed 95.</p>`)
 }
 let field='height';
 function slips(){
   const trace=D.grip[`${value('gripPair')}_${value('gripMaterial')}`];
   const details={
    height:['Object height · mm','mm',[series('Object',trace,1,1,1,{wash:true})]],
    pressure:['Inward force on each side · N','N',[series('Actual left',trace,5),series('Actual right',trace,6),series('Left estimate',trace,11,1,1,{dashed:true}),series('Goal',trace,4,1,1,{dashed:true})]],
    speed:['Vertical speed · mm/s','mm/s',[series('Moving object',trace,2)]],
    current:['Winding current · A','A',[series('Frame current',trace,8),series('Frame peak',trace,7)]]
   };
   const [title,u,rows]=details[field];
   const flags=trace.find(r=>r[9]>0.);
   plot('history',rows,{yTitle:title,unit:u,cursor:flags?.[0]??0,flags:flags?[{t:flags[0],desc:'First saved alarm'}]:[],zero:field!=='height'});
   el('gripFacts',metrics([['Lost height',fmt(trace[0][1]-trace.at(-1)[1],'mm',2),'Over this trace'],['Peak draw',fmt(maxOf(trace,7),'A',3),'Across saved frames']]))
 }
 listen('padMode',sensor);onToggle('gripField',k=>{field=k;slips()});listen('gripPair gripMaterial',slips);sensor();slips()
}
function wheelTrial(){
 const cases={common:'Both motor readings freeze',lost:'All three readings freeze',timing:'Both freeze earlier',beyond:'Optical target misaligned',hot_motion:'Healthy motion with heat',locked:'Restrained wheel'};
 const copy={
   common:'The separate optical ring sees the wheel turning while both built-in readings stand still. Only the prefix through withdrawal belongs to the enabled controller.',
   lost:'All three observations can stand still while the wheel turns. Agreement does not prove motion was measured. The independent comparison misses this shared failure.',
   timing:'The freeze begins earlier in this run. The sensor checks travel in either direction and can withdraw permission before the drive pushes backwards.',
   beyond:'A large displacement of the optical pattern can trigger a false withdrawal with valid motor signals. The independent channel needs its own installation check.',
   hot_motion:'These readings still agree closely while the wheel moves. A single clean replay cannot bound false trips in deployment.',
   locked:'A wheel can draw current while stationary. Inferring a broken encoder from commanded movement alone can falsely stop a restrained wheel.'
 };
 el('trial',`<div class="splitL">
 <div class="panel">${pick('wheelCase','Assembly 8540 · observation challenge',cases,'common')}
 <div id="wheelFacts"></div>
 ${graphPick('wheelField',{angle:'Electrical error',turn:'Wheel position',moment:'Motor torque'},'angle')}
 <p class="caption space">The trace continues the unchanged drive to show what would have happened without the separate ring. A vertical marker shows when the added monitor would intervene. We do not predict the robot’s fall after withdrawal here.</p></div>
 <div class="stack"><div class="panel dark">${segmentTitle('Independent motion evidence','Watch a different part move')}
 <div id="wheelView"></div><p class="note" id="wheelRead"></p></div>
 <div>${box('Separate support remains necessary.','Withdrawing electrical permission can stop a bad command. It cannot hold a balancing robot upright after a power failure.',true)}</div></div></div>
 <div class="panel block">
 ${segmentTitle('Across the test group','Keep a separate motion sensor on balancing wheels')}
 ${table(['Situation','What the extra check did'],[
 ['Both motor readings froze','Caught 128/128 in 2.6–44.15 ms'],['Moving or restrained, working sensors','No false withdrawals in 104 trials'],['All readings froze together','Missed 16/16'],['Large installation error','16/16 false withdrawals']])}
 <p class="note space">The magnetic sector and 3,200-count encoder were the original pair. A proposed second target gives only 384 transitions per wheel turn. The value comes from what it observes independently. Raw angle resolution alone would miss that distinction.</p></div>
 ${refs(['RIM','Optical ring and logic'],['WHEEL-CLOSED','Original pair'],['MOVEMENT','Electrical estimate that failed'],['OBSERVER','Logic cost'],['BALANCE','Balance control'])}`);
 let field='angle';
 function update(){
   const key=value('wheelCase'),t=D.wheel.find(r=>r.title===key),rows=D.rim[key];
   const cut=t.warning&&t.live<t.ticks,ms=t.onset*.05;
   text('wheelRead',copy[key]);
   el('wheelFacts',metrics([['Initial fault',t.hold==='both'?fmt(ms,'ms',0):'—','After release'],['Monitor',cut?fmt(t.live*.05,'ms',2):'No stop',t.latency_ms==null?'See the trace':`${f(t.latency_ms,2)} ms from onset`,cut?'positive':'plain'],['Without it',fmt(t.peak_deg,'°',1),'Largest electrical error']]));
   const [u,unit,scale,slot]={
    angle:['Electrical angle error · degrees','°',1,1],
    turn:['Wheel rotation · degrees','°',180/Math.PI,2],
    moment:['Torque · N·m','N·m',1,3]
   }[field];
   const flags=[];
   if(t.hold==='both')flags.push({t:ms,desc:'Freeze begins'});
   if(cut)flags.push({t:t.live*.05,desc:'Separate veto'});
   const graph=series('Original drive',rows,slot,scale,.05,{color:cut?'#bb532c':colors[0]});
   const through=graph.rows.filter(r=>r[0]<t.live*.05);
   const traces=cut&&through.length>1?[{...graph,name:'Without veto',dashed:true},{name:'Before veto',rows:through,color:colors[0]}]:[graph];
   plot('history',traces,{unit,yTitle:u,cursor:t.hold==='both'?(t.angle_tick>0?t.angle_tick*.05:ms):rows[Math.floor(rows.length/2)][0]*.05,
    flags,guides:field==='angle'?[{v:90,desc:'90° electrical error'}]:[],
    move:time=>{
      const r=rows[sampleAt(rows,time*20)],v=r[1],rub=e(f(v,1)+'°');
      el('wheelView',`<svg viewBox="0 0 280 186" role="img" aria-label="Electrical error ${rub}">
        <g transform="translate(140 91)" fill="none">
          <circle r="64" stroke="#73978c" stroke-width="1"/>
          <circle r="74" stroke="#5a837c" stroke-width="5" stroke-dasharray="1.5 6.249"/>
          <path d="M-80 0H80" stroke="#80a59d" stroke-dasharray="4 4"/>
          <path d="M0 -62A62 62 0 0 1 62 0" stroke="#b4eecd" opacity=".38" stroke-width="9"/>
          <path d="M62 0A62 62 0 0 1 0 62" stroke="#f4945d" opacity=".5" stroke-width="9"/>
          <path d="M0 0V-50" stroke="#85b6a7" stroke-width="2" />
          <path d="M0 0V-57" stroke="${v>90?'#ff9d6a':'#b4eecd'}" stroke-width="4" transform="rotate(${v})" stroke-linecap="round"/>
          <circle r="7" fill="#f6f5e9"/></g><g style="fill:white">
        <text x="229" y="95" style="fill:#f7c7a4">90°</text>
        <text x="16" y="95" style="fill:white;font-weight:700;font-size:17px">${rub}</text></g>
      </svg>`)
    }})
 }
 onToggle('wheelField',k=>{field=k;update()});listen('wheelCase',update);update()
}
function motionTrial(){
 el('trial',`<div class="splitL"><div class="panel">
 ${pick('motionPolicy','One D50 motor · assembly 12410, load setting 1',{original:'Original time',slow:'Fixed 25% extension',adapt:'Plan from the identified load'},'adapt')}
 <div id="motionFacts"></div>
 ${graphPick('motionField',{goal:'Position',speed:'Speed',torque:'Torque',amps:'Current',error:'Error'},'amps')}
 <p class="caption space">This is one saved motion, including its 100 ms final hold. The average of the group includes moves on three different motors and two inertia settings.</p>
 </div><div class="stack">
 <div class="panel dark">${segmentTitle('The setup advantage','Learn the load before moving fast','The controller estimates how hard it is to accelerate each assembly. The planner asks for more time where the motion would leave too little room for corrections.')}<div id="motionOutcome"></div></div>
 <div>${box('Timing is part of the job.','The planner may propose a later arrival. Only the host can accept it. A balanced gait can fail even if one joint follows its slower command perfectly.',true)}</div>
 </div></div>
 <div class="panel block">${segmentTitle('48 matched moves per policy','A fixed slowdown saves heat but misses the final position more often')}
 ${table(['Planning rule','Mean motion','Clipped','Still moving¹','Late plan','Winding heat'],D.durations.map(r=>[
   ({original:'Original',slow:'Fixed extension',adapt:'Load-aware'})[r.policy],`${f(r.average_time,1)} ms`,r.clipped,r.unsettled,r.missed,f(r.energy,3)+' J'
 ]),{cls:'bigtable'})}
 <p class="caption space">¹ Outside the rest criterion. Heat is the modeled winding loss including hold. With increased sticking friction, 21 of 24 load-aware motions missed the rest check. Calibration can age.</p></div>
 ${refs(['SPIN','Identification in motion'],['MIRROR','Gravity and scale'],['RETIME','Timing comparison'],['retimed-summary.csv','Including stress cases'])}`);
 let field='amps';
 function update(){
  const choice=value('motionPolicy'),raw=D.shaft[choice],t=D.durations.find(r=>r.policy===choice);
  el('motionFacts',metrics([['Mean duration',fmt(t.average_time,'ms',1),'48 moves'],['Current clipping',`${t.clipped}<em>/ 48</em>`,'Any command limited'],['Mean winding heat',fmt(t.energy,'J',3),'Including final hold']]));
  el('motionOutcome',`<div class="space"><span class="big ${t.missed?'amber':'positive'}">${48-t.missed} / 48</span><p class="note">plans within the original time budget. ${t.unsettled} motions missed the rest criterion.</p></div>`);
  const [title,u,data]={
   goal:['Shaft position · degrees','°',[series('Target',raw,1,180/Math.PI,1,{dashed:true,stroke:3}),series('Actual',raw,2,180/Math.PI,1,{stroke:1.8})]],
   speed:['Shaft speed · rad/s','rad/s',[series('Actual',raw,3)]],
   torque:['Modeled motor torque · N·m','N·m',[series('Motor',raw,6)]],
   amps:['Torque-producing current · A','A',[series('Command',raw,4,1,1,{dashed:true}),series('Actual',raw,5)]],
   error:['Difference from target · degrees','°',[{name:'Actual − target',rows:raw.map(r=>[r[0],(r[2]-r[1])*180/Math.PI])}]]
  }[field];
  plot('history',data,{yTitle:title,unit:u,flags:[{t:800,desc:'Original arrival time'}],cursor:190,dp:3})
 }
 onToggle('motionField',k=>{field=k;update()});listen('motionPolicy',update);update()
}
function driveTrial(){
 const options={'12726_15':'15:1 · assembly 12726 · reversed','12732_15':'15:1 · assembly 12732 · reversed','12720_15':'15:1 · assembly 12720','12720_12':'12:1 · assembly 12720'};
 el('trial',`<div class="panel"><div class="formrow">
 ${pick('driveID','M8325s at +24 rad/s joint speed',options,'12726_15')}
 ${pick('loadL','Loaded inductance',[['0.55','55% of catalog'],['1','Catalog value']],.55,'narrow')}
 ${pick('powerZoom','Time window',{push:'Push interval',all:'Complete cycle'},'push','narrow')}</div>
 <div id="driveFacts" aria-live="polite"></div>
 <div class="splitL"><div>
 ${graphPick('driveField',{current:'Torque current',torque:'Geared effort',voltage:'Input rail',peak:'Peak phase'},'current')}
 <p class="caption space">The push lasts 20 ms. Statistics use the final 15 ms at 20 kHz. The plot retains one sample in five. These are deliberately replayed demands, including motions the speed check would refuse.</p></div>
 <div class="panel soft"><div class="kicker">Force direction</div><div id="vroom"></div><div id="roomText"></div></div></div></div>
 <div class="block grid2"><div class="panel">${segmentTitle('The cause','The motor acts as a generator','The faster the rotor spins, the more voltage it produces. The drive uses part of its supply to oppose this voltage before it can produce positive winding current. When it runs out, even a healthy command can have the opposite effect.')}
 <p class="note">A 15:1 gear at 24 rad/s turns the rotor at 360 rad/s. The simulated assembly at 12:1 has a different requested torque. Compare both gear choices on assembly 12720 to keep the motor draw paired.</p></div>
 <div class="panel">${segmentTitle('The protection trade','A speed check can refuse useful work too','At 15:1 and ±24 rad/s the conservative setup check refused all 64 trials. It caught four reversals and excluded 43 successful replays. The remaining 17 already failed the push checks.')}
 <p class="note">External motion can still drive a joint past its planned speed. A software refusal and an independent power path protect against different failures.</p>${tool('faults','Inspect the current cutoff')}</div></div>
 ${refs(['LEVER','Torque and fault trade'],['OVERRUN','Speed limits'],['SAG','Supply loss'],['confinement-summary.csv','All speed groups'])}`);
 let field='current';
 function refresh(){
   const name=value('driveID'),frac=value('loadL'),rows=D.power[`${name}_${frac}`];
   const found=D.motion.find(v=>`${v.device}_${v.gear}`===name&&v.fraction===+frac);
   const reverse=found.q<0;
   el('driveFacts',metrics([
    ['Requested',fmt(found.call,'A',2),'Torque axis'],
    ['Actual mean',fmt(found.q,'A',2),reverse?'Opposes request':'In requested direction',reverse?'negative':'positive'],
    ['Geared estimate',fmt(found.mean,'N·m',2),'90% conversion assumed'],
    ['Voltage limited',`${found.clipped}<em>/ ${found.samples}</em>`,'Decisions in 15 ms',found.clipped?'amber':'positive']
   ]));
   const [title,u,lines]={
    current:['Torque axis · A','A',[series('Request',rows,1,1,.05,{dashed:true}),series('Measured',rows,2,1,.05),series('Physical model',rows,3,1,.05,{stroke:1.7})]],
    torque:['Torque proxy at joint · N·m','N·m',[series('Geared estimate',rows,4,1,.05),{name:'Nominal goal',rows:rows.map(r=>[r[0]*.05,found.goal*r[1]/found.call]),dashed:true}]],
    voltage:['Local link · V','V',[series('Link voltage',rows,5,1,.05)]],
    peak:['Peak winding current · A','A',[series('Phase peak',rows,7,1,.05)]]
   }[field];
   plot('history',lines,{unit:u,yTitle:title,cursor:106,flags:[{t:100,desc:'Start of scoring'},{t:115,desc:'End of scoring'}],
       ...(value('powerZoom')==='push'?{x0:92,x1:119}:{}),zero:field!=='voltage'});
   const margin=found.act_vq-found.truth_emf_q;
   el('vroom',`<span class="big ${reverse?'negative':'positive'}">${margin>0?'+':''}${fmt(margin,'V',2)}</span><p class="note">Applied voltage minus motor-generated voltage along the torque axis</p>
    <div class="block">${bar('Available',found.act_vq,25,colors[0],f(found.act_vq,2)+' V')}${bar('Generated',found.truth_emf_q,25,colors[1],f(found.truth_emf_q,2)+' V')}</div>`);
   el('roomText',`<hr class="hr">${tag(found.floor?'Motion would be refused':'Within speed screen',found.floor?'bad':'ok')}<p class="note space">The mapped limit at a 40.4 V floor is ${f(found.floor_rad_s/found.gear,2)} rad/s at this joint. The simulated drive reported no fault even in the reversed trials.</p>`)
 }
 onToggle('driveField',k=>{field=k;refresh()});listen('driveID loadL powerZoom',refresh);refresh()
}
