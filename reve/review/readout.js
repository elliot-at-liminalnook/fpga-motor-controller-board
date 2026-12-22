const scoreText=(a,n)=>`${f(a)} / ${f(n)}`;
const sumField=(rows,k)=>rows.reduce((n,u)=>n+u[k],0);
const countIf=(rows,c)=>rows.filter(c).length;
function hazards(){
 const opts={expected:'25 mV background',pulse:'200 mV for 1 µs',common:'Sustained 200 mV',lag:'Same, slower sensor',twice:'Same, twice the noise',thin:'Same, 25% inductance'};
 const descriptions={
 expected:'The lighter electrical disturbance alone did not separate these designs.',
 pulse:'A disturbance can arrive at exactly the instant the detector needs to act. This pulse begins at the first threshold crossing.',
 common:'The interference keeps the detector reading low. An earlier cutoff buys time for the current to stop rising.',
 lag:'Extending the sensing delay from 150 ns to 500 ns lets current climb further before the command is removed.',
 twice:'Doubling the assumed noise increases the error allowance on the detector. Some faults now escape.',
 thin:'If the winding stores much less magnetic energy per ampere at high current, the current rises faster. Measure the loaded winding before trusting this result.'};
 main.innerHTML=`${heading('Protection  /  M8325s','The motor can push back after shutdown.','Three things have to work. Detect the fault, give the current somewhere to go and support the load. A good result at one step cannot guarantee the next.')}
 <div class="panel">
 ${section('01 · Detect a stuck drive command','12 motors × 2 torque settings × 2 directions × 2 supply levels × 6 stuck states')}
 <div class="inputs block">${pick('disturbance','Interference at the detector',opts,'common')}${pick('withdraw','Delay after comparison',[[246,'246 nanoseconds'],[196,'196 nanoseconds']],246)}</div>
 <div id="tripDetail" aria-live="polite"></div>
 <div class="space">${refs(['LEVER','Why the gear ratio matters'],['CREST','Sensor limits'],['earlier-summary.csv','Fault results'])}</div>
 </div>
 <div class="air">${section('02 · Follow the energy after cutoff','Replay the earlier detector with 246 ns withdrawal and sustained interference. Let the motor coast into an isolated 480 µF capacitor for 2 ms.')}</div>
 <div class="panel">${toggles('linkState',{normal:'Keep the starting voltage',lost:'Force a drop to 8 V'},'lost','Supply at cutoff')}
 <div id="coastAnswer" aria-live="polite"></div>
 ${refs(['WITHDRAWAL','Coasting model'],['SHOCK','Current at the switch'],['ISLAND','Isolation proposal'],['SAG','Supply collapse'])}</div>
 <div class="air">${section('03 · Keep a loaded leg supported','A brake selected for standing torque may meet a moving leg too late.')}</div>
 <div class="grid2 block">
 <div class="panel"><h3>From torque rating to a stable landing</h3>
 <div class="block">${[['Simulated interruptions',112],['Enough holding torque',73],['Shaft locked',20],['Settled at 400 ms',0]].map(([n,k],i)=>bar(n,k,112,colors[i%3],scoreText(k,112))).join('')}</div>
 ${note('Separate moving-leg brake study. A shaft that stops turning does not establish that the foot stayed down.')}
 ${refs(['HOLD','Seven brake sizes'],['AFTER','Delayed recovery'],['ARREST','Independent displacement'])}</div>
 <div class="panel"><h3>What would change the decision?</h3>
 <ol class="remarks"><li>Bound the real delay from excess current to both switches ceasing conduction, including electrical noise and a failed supply.</li><li>Prove that every credible open, short and loss of input has a viable path for energy. Include local capacitors.</li><li>Show how an independent support catches the actual moving mass. Require a deliberate reset and new permission before restart.</li></ol>
 ${tool('trials/land','Explore the moving leg')}</div>
 </div>
 <div class="air">${section('04 · Check a reflex without blocking it','A 2 ms permission lets the leg adapt between host messages. The local observer checks what the leg decided to do with that permission.')}</div>
 <div class="panel">
 <div class="inputs">${pick('permission','Compare simulated feedback',{pair:'Same permission, two healthy legs',freeze:'One frozen position signal',both:'Two frozen position signals'},'pair')}</div>
 <div id="compareGuard" class="block"></div><div id="whyGuard" aria-live="polite"></div>
 ${refs(['LAND-CHECK','How the second calculation works'],['STANDING','Command expiry'],['ARREST','Timed position check'])}
 </div>
 <div class="panel block"><h3>Can a separate strip see the joint move?</h3>
 <p class="note">Two beams watch alternating openings in a moving strip. This gives a second way to detect travel when both primary reports freeze. A quarter electrical turn is 4.5° of motor rotation here. Current may already be wrong by then.</p>
 <div class="inputs block">${pick('stripFault','Change the installation',{base:'Nominal assembly range',skew:'Misalign one beam by 190 µm',delay:'Delay both beams by 400 µs',silent:'Freeze this channel too'},'base')}</div>
 <div id="stripDetail" aria-live="polite"></div>
 ${refs(['RACK','How the optical test can fail'],['RACK-TEST','Selection rules'],['rack_fresh-summary.csv','Fresh results'],['VETO-TIME','Processor budget'])}</div>
 <div class="air">${section('05 · Catch the weight after the warning','See what a few milliseconds cost when a moving leg loses its motor. Each bar covers 32 fresh legs at five freeze times.')}</div>
 <div class="panel">
 <div class="inputs">${pick('engagement','Time until support engages',[[2,'2 ms'],[5,'5 ms'],[10,'10 ms'],[15,'15 ms'],[20,'20 ms'],[30,'30 ms']],5)}</div>
 <div id="timingCost" aria-live="polite"></div>
 ${refs(['RACK-STOP','Simulated support'],['RACK-BUDGET-TEST','How the target was chosen'],['rack_budget_fresh-summary.csv','Assembly corners'])}</div>`;
 vigilance();
 function display(){
   const k=value('disturbance'),pulse=k==='pulse',key=pulse?'expected':k;
   const supported=['expected','common'].includes(key);
   if(!supported)$('withdraw').value='246';
   $('withdraw').disabled=!supported;
   const groups=[240,250].map(n=>D.over.filter(r=>r.ns===+value('withdraw')&&r.case===key&&r.pair===n));
   el('tripDetail',`<div class="grid2 block">${groups.map((rows,i)=>{
     const label=i?'Earlier cutoff':'Previous cutoff';
     if(!rows.length)return `<div class="shadecard"><h3>${label}</h3><strong class="plain">Unrun</strong>${note('Only the revised detector was challenged under this condition.')}</div>`;
     const lost=sumField(rows,pulse?'pulse':'over'),n=sumField(rows,'n');
     return `<div class="shadecard"><div class="kicker">${label}</div><strong class="big ${lost?'negative':'positive'}">${scoreText(lost,n)}</strong><p class="note">crossed 72 A before shutdown</p>
      ${bar('Cases above the limit',lost,n,lost?colors[1]:colors[0],f(100*lost/n,1)+'%')}
      ${note(pulse?'The pulse test records counts. The continuous-error peak is a separate result.':`Highest simulated current ${f(maxOf(rows,'worst'),2)} A. Earliest possible trip ${f(rows[0].early,2)} A under the assumed errors.`)}</div>`
   }).join('')}</div><p class="note block">${descriptions[k]}</p>
   ${box('Test beyond the proposed speed.',`The model holds 24 rad/s. The proposed profile stops at 18 rad/s and 28.33 N·m. An earlier trip also leaves less room for normal operation. A stuck command can be removed. A welded switch needs another response.`,true)}`)
 }
 const replay=D.over.filter(u=>u.pair===250&&u.ns===246&&u.case==='common');
 function coast(k){
    const lost=k==='lost',n=sumField(replay,'n'),peak=maxOf(replay,lost?'collapse':'passive');
    el('coastAnswer',metrics([
      ['Maximum phase current',fmt(peak,'A',2),'Including the instant of cutoff',peak>72?'negative':'positive'],
      ['Over 72 A',lost?scoreText(sumField(replay,'loss'),n):(peak>72?'Unknown':scoreText(0,n)),'Simulated faults'],
      ['Margin to the limit',fmt(72-peak,'A',2),peak>72?'Current continued to climb':'For this discharge path only',peak>72?'negative':'positive']
    ])+box(lost?'The rotor becomes a generator.':'Return current charges the capacitor.',lost?'Even with every gate off, current can flow through the bridge. The 8 V step is an imposed fault. It does not model what absorbed the original stored energy.':`The isolated link reached ${f(maxOf(replay,'voltage'),3)} V. A limit on current alone says little about voltage overload.`,lost))
 }
 listen('disturbance withdraw',display);onToggle('linkState',coast);display();coast('lost')
}
function controller(){
 main.innerHTML=`${heading('Architecture  /  Local decisions','Keep each motor in charge of its next pulse.','The host coordinates the robot. A fast processor at each demanding motor runs feedback. Programmable logic can check timing and motion while recording what happened. Independent electrical protection must still work if both fail.')}
 <div class="pipeline">${[
    ['01','Robot computer','1 kHz proposal','Plan a motion. Allocate power. Send a timestamp and a short expiry.','network'],
    ['02','Local behavior','2 kHz','Interpret contact and apply the permitted response. Use only fresh observations.','trials/arm'],
    ['03','Current control','20 kHz','Turn a limited effort request into three phase voltages from the latest angle and currents.','trials/drive'],
    ['04','Switching stage','60 kHz','Apply short pulses to the motor. Check the actual current and return the observations.','faults']
 ].map(a=>`<a href="#${a[4]}"><span class="kicker">${a[0]} &nbsp;/&nbsp; ${a[2]}</span><h3>${a[1]}</h3><p>${a[3]}</p><span>Inspect ↗</span></a>`).join('')}</div>
 <div class="stripAlert"><b>Independent veto</b><span>Check power, enable, current and permission. Withhold switching as soon as permission is missing. Recovery requires a deliberate reset, a successful startup check and a new command.</span></div>
 ${note('Proposed heavy-drive rates. Fast feedback, a command deadline and an independent shutdown have different jobs. A brushed motor or a drive with its own internal controller needs a different output path.')}
 <div class="air">${section('Where the hardware earns its cost','Compare the same eight motors while changing the smallest available pulse adjustment. Both modes carry rounding errors into the next pulse.')}</div>
 <div class="grid2 block">
 <div class="panel"><h3>Large movements look similar</h3>
 <div class="block">${bar('4.17 ns pulse steps',1294,1344,colors[0],'1,294 / 1,344')}${bar('20.01 ns pulse steps',1286,1344,colors[2],'1,286 / 1,344')}</div>
 ${note('Torque tracking across the broader motion tests. The coarse timer resembles one constraint of a dedicated control chip.')}</div>
 <div class="panel"><h3>Quick changes expose the difference</h3>
 <div class="block">${bar('4.17 ns pulse steps',42,64,colors[0],'42 / 64')}${bar('20.01 ns pulse steps',20,64,colors[2],'20 / 64')}</div>
 ${note('Steps meeting the settling test. No real controller chip was run. The modeled timers both fall short on some motors.')}</div>
 </div>${refs(['CLOCK','Timing experiment'],['DISPATCH','First ARM implementation'],['PACKING','Deadline recovery'],['PREPARED','Current loop'])}
 <div class="air panel">
 ${section('Can a force sensor fit in the processor budget?','Try sending samples faster, changing the reference pulse or charging more time for each instruction. The schedule must pass every one of 34 timing cases.')}
 <div class="grid3 block">
 ${pick('ratePort','Incoming readings',{2:'2,000 / s',4:'4,000 / s',8:'8,000 / s'},8)}
 ${pick('syncPort','Clock marker before action',[[100,'100 µs'],[150,'150 µs']],150)}
 ${pick('levelPort','Cost of an instruction',{table:'Middle estimate',busy:'Busy processor'},'table')}</div>
 <div id="scheduleView" aria-live="polite" class="block"></div>
 ${note('One processor runs the motor on its own. Assisted service moves timing and status work off that core. A relay also validates the incoming data and forwards one fresh reading per control decision. Counts are tested configurations, not probabilities.')}
 ${refs(['OPTION','Instruction budgets'],['PORT','Sensor interface'],['PORT-HAND','Effect at the fingertip'],['option-summary.csv','Schedules'])}</div>
 <div class="air">${section('What programmable logic can add','A field-programmable gate array, or FPGA, can count, compare and save recent observations in parallel. It also needs spare space for changes and enough time for real signals to arrive.')}</div>
 <div class="panel block"><div class="between"><h3>Logic use on two proposed devices</h3>${toggles('logicAt',{split:'Base checks',observer:'Add wheel reader'},'observer','Logic to include')}</div>
 <div id="logicView" aria-live="polite"></div>
 <p class="note space">The base includes current checks, timing, a permission reader and a two-bank event recorder. A separate wheel reader can expose two frozen angle inputs. It still misses simultaneous signal loss.</p>
 ${refs(['OBSERVER','Combined checker'],['RENEWAL','Permission expiry'],['CAPTURE','Event recorder'],['RIM','Independent wheel reading'])}</div>
 <div class="air">${section('Choose the smallest useful sensor set','Add sensing where the mechanism hides the quantity you actually care about.')}</div>
 <div class="grid3 block">${[
 ['Motor','Phase current and rotor angle','Estimate turning effort using a calibrated motor constant. Mark the estimate suspect when saturation, temperature or a shared sensor fault can bias it.','fit'],
 ['Output','Position after the gearbox','The output can pause while the motor takes up slack. Measure after the gearbox when tracking at the joint matters. A turning motor alone cannot prove that a load is supported.','trials/time'],
 ['Object','Normal force and shear','A fingertip can squeeze without lifting. Add sensing in both directions when vertical support or slipping matters. Preserve sensor identity, time and uncertainty.','trials/finger']
 ].map(([n,h,c,k])=>`<div class="panel"><p class="kicker">${n}</p><h3>${h}</h3><p class="note">${c}</p>${tool(k,'Explore')}</div>`).join('')}</div>`;
 function schedule(){
   const rate=+value('ratePort'),marker=+value('syncPort');
   const a=D.schedule.filter(r=>r.marker===marker&&r.level===value('levelPort')&&r.khz===rate);
   const n=countIf(a,r=>r.all===34);
   el('scheduleView',`<div class="grid3">${['single','assist','relay'].map((s,i)=>{
     const rows=a.filter(r=>r.service===s),q=countIf(rows,r=>r.all===34);
     return `<div class="shadecard"><span class="kicker">${['One drive processor','Assisted service','Sensor relay'][i]}</span>
     <strong class="big ${q?'positive':'negative'}">${scoreText(q,rows.length)}</strong><p class="note">configurations fit</p><div class="space">${bar('Best schedule',maxOf(rows,'all'),34,colors[i],scoreText(maxOf(rows,'all'),34))}</div></div>`
   }).join('')}</div><div class="space">${box(n?'Timing estimate only.':'This workload runs out of time.',n?'Even the promising schedule can have just 63 processor clocks left at a switching deadline. Physical timing, shared memory traffic and the relay implementation are open.':'An overloaded processor cannot promise a timely response to contact. Check an earlier marker, a lighter schedule or dedicated hardware. Do not drop safety checks.',!n)}</div>`)
 }
 function logic(name){
   const wheel=name==='observer';
   el('logicView',`<div class="grid2 block">${['up5k','25k'].map((chip,i)=>{
     const a=D[name].filter(r=>r.chip===chip),s=a[0],pct=100*s.logic/s.logic_total;
     const count=countIf(a,r=>r.screen&&r.setup_proxy);
     return `<div class="shadecard">${bar(i?'ECP5 25K':'iCE40 UP5K',pct,100,pct>80?colors[1]:colors[0],f(pct,1)+'% used')}
     <p class="note space">${f(s.logic)} of ${f(s.logic_total)} logic cells · ${s.io} pins</p>
     <strong class="big space">${scoreText(count,a.length)}</strong><p class="note">routes within the planning limits</p>
     ${note(`Lowest estimated clock ${f(minOf(a,'achieved_MHz'),2)} MHz. ${countIf(a,r=>!r.setup_proxy)} failed external setup estimates.`)}</div>`
   }).join('')}</div>
   ${note('Screen for 29 MHz, at least 20% spare logic and an external timing allowance. Neither part has verified minimum-delay timing. The parts use different kinds of logic cells.')}
   <div class="space">${box(wheel?'Plan more space for the wheel.':'Keep the small part in the base comparison.',wheel?'The small part exceeds the space budget and misses one external timing estimate. The larger part clears this digital screen.':'Three successful simulated routes per part justify further work. Exact package pin assignments and physical timing remain open.',wheel)}</div>`)
 }
 listen('ratePort syncPort levelPort',schedule);schedule();onToggle('logicAt',logic);logic('observer')
}
const topLabels={star1000:'Gigabit Ethernet',star100:'100 Mbit/s Ethernet',fd2:'CAN FD · 1 / 2 Mbit/s',fd5:'CAN FD · 1 / 5 Mbit/s',fd5b:'CAN FD · 1 / 5 packed',cat1:'EtherCAT · 1 chain',cat2:'EtherCAT · 2 chains',cat3:'EtherCAT · 3 chains',pipe1:'EtherCAT · 1 with delayed log',pipe2:'EtherCAT · 2 with delayed log'};
function network(){
 main.innerHTML=`${heading('Coordination  /  24–48 axes','Give movement the first millisecond.','Send a command before its scheduled time. Return a measured state. Spend only the reserved time on diagnostics. If a live stream falls behind, the drive can still save the incident.')}
 <div class="panel">
 ${section('Choose a traffic budget','48 bytes for a command and 48 for status per axis. Budget 945 µs for checking commands and 1,000 µs for the cycle.')}
 <div class="grid4 block">
 ${pick('axisCount','Motors',[[24,'24 axes'],[48,'48 axes']],48)}
 ${pick('axisGroup','Motors per group',{1:'1 motor',2:'2 motors',4:'4 motors',8:'8 motors'},4)}
 ${pick('logRate','Diagnostic request',{off:'Off',small:'Compact · 48 B',half:'Full on half the group¹',raw:'Full · 88 B per motor',flood:'Full · 8× demand'},'raw')}
 ${pick('traffic','Conditions',{reserved:'Dedicated slots',occupied:'One blocking frame',loaded:'Slow + competing traffic'},'reserved')}</div>
 <div class="block" id="wirePlot" aria-live="polite"></div>
 ${note('¹ Half of each group, rounded up. Packed CAN FD combines management frames. Delayed EtherCAT logs arrive a cycle older. For CAN FD each group needs a separate host interface. The Ethernet proposal uses four independent motor receivers per group at the default size.')}
 ${refs(['REGIONS','Time budgets'],['regions-all.csv','All schedules'],['regions-unsupported.csv','Buffer exclusions'])}</div>
 <div class="air">${section('A shared clock can mislead every motor','Clock alignment and honest timestamps require separate checks.')}</div>
 <div class="grid2 block">
 <div class="panel"><h3>Timed switching</h3><p class="note">Two switches in the gigabit network. One million simulated periods per array. Maximum spread against a 5 µs target.</p>
 <div class="block">${D.clocks.filter(r=>r.test==='paced'&&r.event==='any_pwm').map((r,i)=>bar(`${r.axes} motors`,r.max_ps/1e6,5,colors[i?3:0],f(r.max_ps/1e6,3)+' µs')).join('')}</div>
 ${refs(['ARRAY','Clock replay'],['PACING','Drift correction'],['TEMPO','Timer adjustments'])}</div>
 <div class="panel"><h3>Corrupted time reference</h3><strong class="big negative space">46,488 / 48,096</strong>
 <p class="note">48-axis timestamps fell outside their claimed uncertainty when the clock source drifted maliciously. An independent check helped. Unequal delays between paths can still fool it.</p>
 ${refs(['DATES','Clock fault injections'],['STANDING','Command expiry'],['OPTION','Moving the reference'])}</div></div>
 <div class="air">${section('Recover a recording after a fault','Replay one 326 ms session from the full recorder study. The incident stays pinned while the second memory bank handles new observations.')}</div>
 <div class="panel block">
 <div class="grid3">${pick('recordRate','Local recording',[[30,'2 kHz · motion'],[1,'60 kHz · switching']],30)}
 ${pick('recordCause','Trigger',{0:'Manual event',1:'Bad feedback'},1)}
 ${pick('recordError','Network disruption',{clean:'None',lost:'Lost packet',replayed:'Old packet',swap:'Wrong source',damage:'Damaged data'},'damage')}</div>
 <div id="recordAnswer" aria-live="polite"></div>
 ${refs(['JOURNAL','Retrieval protocol'],['CAPTURE','Local logic'],['journal-runs.csv','20 sessions'],['../../reve/controller/journal.py','Host reader'])}</div>`;
 function redraw(){
   const a=D.wires.filter(r=>r.axes===+value('axisCount')&&r.g===+value('axisGroup')&&r.scenario===value('traffic')&&r.log===value('logRate'));
   const key='star1000',s=a.find(r=>r.topology===key);
   const verdict=u=>!u.motion?tag('Motion late','bad'):!u.fits?tag('Decline log','bad'):u.discarded?tag('Limit log'):tag('Fits','ok');
   const micro=t=>t?`<span class="${t>1000000?'negative':''}">${f(t/1000,2)}</span>`:'—';
   let html=table(['Connection','Interfaces','Checked µs','Status µs','Log µs','Declined¹','Cycle'],Object.entries(topLabels).map(([k,label])=>{
      const r=a.find(v=>v.topology===k);
      if(!r)return [label,'—','—','—','—','—',tag('No buffer','bad')];
      return [label,r.masters,`<span class="${r.accepted>945000?'negative':''}">${f(r.accepted/1000,2)}</span>`,micro(r.state),micro(r.complete),f(r.discarded),verdict(r)]
   }),{mark:(_,i)=>i===0});
   html+=note('¹ Diagnostic requests declined per cycle. A late log would be refused before transmission. A late motion row requires a different schedule. Missing EtherCAT cases exceed 4,096 bytes of buffer space.');
   const end=Math.max(s.accepted,s.state,s.complete);
   const cascade=D.wires.find(r=>r.axes===s.axes&&r.g===s.g&&r.scenario==='cascade'&&r.log===s.log&&r.topology===key);
   html+=`<div class="shadecard block">
    <div class="between"><h3>Gigabit arrivals · ${s.locations} groups</h3>${verdict(s)}</div>
    <div class="space">${['Command checked','State received','End of log'].map((label,i)=>{
      const t=[s.accepted,s.state,s.complete][i]/1000;
      return bar(label,t,Math.max(end/1000,1000),t>(i?1000:945)?colors[1]:colors[[0,3,2][i]],t?f(t,2)+' µs':'Off')
    }).join('')}</div>
    ${note(`Times share the same start and can overlap. ${s.scenario==='reserved'?`With a second switch the last arrival moves to ${f(Math.max(cascade.state,cascade.accepted,cascade.complete)/1000,2)} µs.`:''} These are scheduling estimates. There was no physical network test.`)}</div>`;
   el('wirePlot',html)
 }
 function log(){
   const r=D.records.find(u=>u.stride===+value('recordRate')&&u.fault===+value('recordCause')&&u.mode===value('recordError'));
   el('recordAnswer',metrics([
     ['Incident recovered',scoreText(r.length,200),'Saved samples in sequence',r.incomplete?'negative':'positive'],
     ['Saved time span',fmt((r.last_tick-r.first_tick)/60,'ms',2),'First sample to last'],
     ['Missed live offers',f(r.skipped),`${r.received} live records served`],
     ['Retrieval complete',fmt(r.complete_epoch,'cycles',0),'Cycle number in this replay']
   ])+box('The network can request evidence.',`The local memory holds up to 150 records through the event and 50 after. The host can pause streaming, mark an incident and ask again for a missing pair. The readout has no permission to clear a stop.`))
 }
 listen('axisCount axisGroup logRate traffic',redraw);redraw();listen('recordRate recordCause recordError',log);log()
}
const designs={
  small:'GaN · LMG1205',full:'GaN · LMG1210',reserve:'GaN · fifth capacitor',damped:'GaN · damping proposal',integrated:'Integrated LMG2100',
  silicon:'Silicon · DRV8353',interlock:'Silicon · UCC27282',spin:'Silicon · STSPIN32G4',fixed_engine:'Silicon · TMC4671',
  disc:'Custom index disk',optical:'Twin optical readers',economy:'Magnetic position option',
  arm_only:'Supervisor MCU instead of FPGA',large_fpga:'Larger FPGA',shared:'Two motors share logic',can:'CAN FD network',industrial:'EtherCAT network',
  kit_s1:'ODrive S1 + companion',kit_pro:'ODrive Pro + companion',kit_n1:'moteus-n1 + companion',kit_x1:'moteus-x1 + companion',kit_vesc:'VESC 6 MkVI + companion',
  rim:'Wheel · DRV8316C',rim_drive:'Wheel · LMG2100',rim_m4:'Wheel · G4 processor',
  fingers:'Finger · programmable logic',fingers_basic:'Finger · reduced electronics'
};
const variants={basis:'Base estimate',lower:'Lower allowances · $24/h',higher:'Higher allowances · $78/h',two_sides:'Two-sided assembly',one_built:'Allow one assembly',more_loss:'2% component loss',unpaid:'No paid labor',more_service:'10% annual drive service',no_fixture:'Remove assembly fixture fee',least:'Lowest available unit basket',direct:'Outside suppliers only',local:'Assembly library for board',no_up:'Remove UP5K',large:'Larger input transistor',no_ktt:'Remove input transistors'};
const channelText={assembly:'JLCPCB',distributor:'LCSC',dist:'DigiKey',factory:'Manufacturer'};
const jobsText={joint:'Loaded joint',wheel:'Balancing wheel',finger:'Tendon finger'};
const unroll=(keys,vs)=>Object.fromEntries(keys.map((k,i)=>[k,vs[i]]));
const budgets=D.costs.rows.map(values=>unroll(D.costs.fields,values));
const supplierIndex=new Map(D.parts.map(u=>[u.key,u]));
const offerLink=r=>`<a href="${e(r.url)}" target="_blank" rel="noopener noreferrer">${e(r.name)} ↗</a>`;
const ask=(id,label,placeholder)=>`<label>${e(label)}<input type="search" id="${id}" placeholder="${e(placeholder)}" autocomplete="off"></label>`;
const channelMatch=(row,q)=>!q||Object.values(row).join(' ').toLowerCase().includes(q.toLowerCase());
const sumLabels={assembled_drive:'Drive hardware',sensing:'Sensors',attachment:'Mount & cooling',connection:'Wiring',support:'Load support',integration:'Integration',common:'Shared power & network'};
function prices(sub){
 const initial=item(designs,sub,'small');
 main.innerHTML=`${heading('Cost  /  US dollars, December 2026','Price what the robot actually needs.','A controller for a loaded joint needs sensing, cooling, power handling and support outside the drive. Different applications need different equipment. These budgets include estimates and unresolved supply gaps.')}
 <div class="panel">
 <div class="grid3">
 ${pick('quantity','Motors',[1,2,8,24,48,100].map(n=>[n,`${n} motor${n===1?'':'s'}`]),24)}
 ${pick('hardware','Design to compare',designs,initial)}
 ${pick('scenario','Cost assumptions',variants,'basis')}</div>
 <div id="priceSummary" aria-live="polite"></div>
 ${refs(['PRICE','What is included'],['SOURCING','Assembly evidence'],['GATES','Alternative drivers'],['PAIRS','Shared power'])}
 </div>
 <div class="air">${section('Compare alternatives for the same job','The selected design is highlighted. Cost cannot establish equivalent protection, thermal or control performance.')}</div>
 <div id="alternatives" class="panel block"></div>
 <div class="air">${section('Inside the component estimate','Inspect the base assembly budget for this design and quantity. Alternative cost assumptions above do not alter these historical source records.')}</div>
 <div class="panel block"><div id="modules"></div><div class="inputs block">${ask('filterStock','Find a component','Example · gate or LMG1205')}${pick('inStock','Supply question',{all:'All named lines',hold:'Short or unknown quantity',consigned:'Outside assembly library'},'all')}</div>
 <div id="material" class="block"></div>
 ${note('Each row shows one line in the base estimate. Extra quantities include minimum orders and attrition. Click an ordering code for the public listing. An outside source does not establish that an assembler will accept the part.')}
 ${refs(['../../reve/reference/allowances.psv','Unpriced blocks'],['installed-offers.csv.gz','Base baskets'],['price_drivers-offers.csv.gz','Gate alternatives'],['damped_cost-offers.csv.gz','Damping'])}</div>
 <div class="air">${section('What can you buy instead?','Single-unit controller listings. Peak and sustained current depend on the seller’s conditions and may use different conventions. Cooling kits, sensors and system equipment cost extra.')}</div>
 <div class="panel block">${table(['Product','Input V','Free air A','Cooled A¹','Peak A','Drive USD','Seller conditions'],D.drives.map(r=>[e(r.product),`${r.min_V}–${r.ceiling_V}`,r.free_A??'—',r.managed_A??'—',r.peak_A??'—',money(r.USD1,2),e(r.conditions)]),{cls:'comments'})}
 ${note('¹ Seller figure with thermal management when specified. The VESC cooling condition is unknown. No cross-product equivalence was demonstrated.')}
 ${refs(['COMMERCIAL','Vendor sources'],['REDUCTION','Cooling an x1'],['../../reve/reference/drives.csv','Prices by quantity'])}</div>
 <div class="air">${section('Search the supply snapshot','Prices and quantities are observations or indexed listings. Stock is unreserved. Multiple sellers can draw on the same inventory.')}</div>
 <div class="panel block"><div class="inputs">${ask('offerQuery','Maker, listing or code','Example · C114408')}${pick('channel','Listing',{all:'All sources',...channelText},'assembly')}</div><div id="offerTable" class="block"></div>
 ${note('First tier gives order quantity and price per part in US dollars. Age indicates how the information was available at review. A page capture records the listing, without validating the product.')}
 ${refs(['offers.csv','118 initial listings'],['../../reve/reference/drivers.psv','7 more gate listings'],['../../reve/lab/damped_cost.py','Damping capacitor'],['SOURCING','Alias conflicts and shortages'])}</div>`;
 function chosen(){
    return budgets.find(r=>r.design===value('hardware')&&r.axes===+value('quantity')&&r.scenario===value('scenario'))
 }
 function stock(){
   const key=value('hardware')+'_'+value('quantity');
   const m=D.costs.modules[key];
   el('modules',table(['Module','Needed','Assembled','Bare boards','Named parts¹','Allowances','Service','Batch total²'],m.map(v=>[v.module,f(v.requested),f(v.built),f(v.bare),f(100*v.coverage,1)+'%',money(v.allowance),money(v.service),money(v.total,2)]))+
       note('¹ Fraction of fitted material dollars with named prices. ² Each module batch includes parts, allowances, bare boards, service, labor and delivery. A purchased drive is separate from its proposed companion module.'));
   const v=value('filterStock').trim(),status=value('inStock');
   const rows=D.costs.baskets[key].map(r=>unroll(D.costs.columns,r)).filter(r=>(status==='all'||(status==='hold'?r.status!=='listed':r.consign))&&
     (channelMatch(r,v)||channelMatch(supplierIndex.get(r.offer),v)));
   el('material',note(f(rows.length)+' lines in this view')+table(['Ordering code','Module','Use','Seller','Fit','Order','Stock¹','Status','Line USD'],rows.map(r=>{
      const part=supplierIndex.get(r.offer);
      return [offerLink(part),e(r.module),e(r.group),channelText[part.channel],f(r.fitted),f(r.order),f(r.on_hand),
              r.status==='listed'?tag('Listed'):tag(r.missing?`Short ${r.missing}`:'Unknown','bad'),money(r.billed,2)]
    }),{cls:'longlist'})+note('¹ Stock available in the snapshot after earlier allocations in this basket.'))
 }
 function browse(){
   const list=D.parts.filter(r=>(value('channel')==='all'||r.channel===value('channel'))&&channelMatch(r,value('offerQuery').trim()));
   el('offerTable',note(`${list.length} of ${D.parts.length} listings`)+table(['Ordering code','Maker','Source','First tier','Stock','Evidence','Listing age','Caution'],list.map(r=>[offerLink(r),e(r.maker),channelText[r.channel],e(r.tiers?.split(' ')[0]||'—'),r.stock<0?'—':f(r.stock),e(r.checked),e(r.age),e(r.warning||'—')]),{cls:'longlist comments'}))
 }
 function update(){
   const u=chosen(),others=budgets.filter(r=>r.axes===u.axes&&r.scenario===u.scenario&&r.task===u.task).sort((a,b)=>a.installed-b.installed);
   el('priceSummary',metrics([
     ['Drive per axis',money(u.assembled_drive,2),u.purchased_unit?`Includes ${money(u.purchased_unit,2)} vendor package`:`${u.spare_modules} unused drive modules`],
     ['Installed per axis',money(u.installed,2),'With shared support costs','positive'],
     ['System per axis',money(u.system,2),'Includes motor, host and tooling'],
     ['System total',money(u.system_total),`${u.axes} powered axes`]
   ])+`<div class="splitL"><div class="shadecard"><h3>Installed cost per motor</h3>
   <div class="block">${Object.entries(sumLabels).map(([k,title],i)=>bar(title,u[k],Math.max(...Object.keys(sumLabels).map(k=>u[k])),colors[i%colors.length],money(u[k],2))).join('')}</div>
   ${note(`Add ${money(u.mechanism,2)} for motor and mechanism, ${money(u.host,2)} for the host and ${money(u.tools,2)} for tools per axis.`)}</div>
   <div class="stack"><div>${tag(jobsText[u.task])} ${tag('Hold','bad')}<h3 class="space">What is still open?</h3>
   <p class="note">${e(u.open[0].toUpperCase()+u.open.slice(1))}. ${u.nonlibrary} outside assembly lines. ${u.short?`Short or excluded items · <b>${e(u.short)}</b>.`:'No named shortage in this estimate.'} ${u.unknown?`Unknown stock · <b>${e(u.unknown)}</b>.`:''}</p></div>
   <div><h3>Maintenance allowance</h3><p class="note">${money(u.repair_unit,2)} per replacement module. The service assumption adds ${money(u.expected_service,2)} per motor per year outside the initial total.</p></div>
   <div>${box('No purchase list is complete.','The estimate includes placeholder blocks. The final power circuit, support, sensors and manufacturing plan remain open.',true)}</div></div></div>`);
   el('alternatives',table(['Design','Drive / axis','Installed / axis','Change','Missing evidence'],others.map(r=>{
      const delta=r.installed-u.installed;
      return [`<button class="plink" data-pick="${e(r.design)}">${e(designs[r.design])}</button>`,money(r.assembled_drive,2),money(r.installed,2),(delta<0?'−':delta>0?'+':'')+money(Math.abs(delta),2),e(r.open)]
   }),{cls:'comments',mark:(_,i)=>others[i].design===u.design})+
     note('Select a row to change the comparison. Purchased controllers here include a proposed external companion for extra sensing, electrical protection and monitoring. Access to the actual power switches remains unproven.'));
   stock()
 }
 $('alternatives').addEventListener('click',event=>{const a=event.target.closest('[data-pick]');if(a){$('hardware').value=a.dataset.pick;update();$('hardware').focus()}});
 listen('hardware scenario quantity',update);listen('filterStock inStock',stock);listen('offerQuery channel',browse);update();browse()
}
function sources(sub){
 const last=D.needs.find(r=>r.id===sub)||D.needs[12];
 const routes=[
  ['HISTORY','A–D findings','What carried forward and where it broke'],
  ['EVALUATION','What counts','Frozen tasks and test rules'],
  ['FINDINGS','Design decisions','What to keep and what would reverse it'],
  ['VERIFICATION','Coverage','Tests, omissions and physical holds'],
  ['../../reve/README.md','Rebuild','Experiments and dependencies'],
  ['TOOLS','Sources and tools','Provenance and local verification']];
 main.innerHTML=`${heading('Evidence  /  From a physical need to a test','Follow a finding back to the experiment.','All charts here use archived simulation results or labeled calculations. The review needs no internet connection. Keep it next to the project files to follow local links.')}
 <div class="grid3">${routes.map(([slug,title,note])=>`<a class="shadecard routeCard" href="${slug.startsWith('../')?slug:slug+'.md'}"><h3>${title} ↗</h3><p>${note}</p></a>`).join('')}</div>
 <div class="air">${section('What the actuators taught us','Select one of 29 observations. Examine which sensor it needs, which decision stays local and how to challenge the approach.')}</div>
 <div class="panel block">${pick('needId','Design question',D.needs.map(r=>[r.id,r.id+' · '+r.topic]),last.id)}
 <div id="implication" class="block" aria-live="polite"></div>
 ${refs(['TRACE','All findings'],['../../reve/reference/needs.tsv','Evidence map'],['../../REQUIREMENTS.md','Requirements'])}</div>
 <div class="air">${section('Find an engineering note','Search the titles and opening summaries. Test plans preserve objectives and conditions. The outcome notes record what happened.')}</div>
 <div class="panel block">
 <div class="inputs">${ask('docSearch','Search by topic or file','Example · torque, wheel or grip')}${pick('docType','View',{all:'All Revision E notes',outcome:'Findings and context',plan:'Test plans'},'all')}</div>
 <div class="between block"><span class="note" id="docCount" aria-live="polite"></span><div class="row"><button id="previousDoc">Previous</button><button id="nextDoc">Next</button></div></div>
 <div id="docList" class="space"></div></div>
 <div class="air">${section('Look up a chart input','Direct links to the underlying tables and run records used to generate this review. Compressed tables use gzip.')}</div>
 <div class="panel block"><div class="inputs">${ask('inputSearch','File name','Example · earlier or builder')}${pick('inputType','Format',{table:'Data tables',json:'Run records'},'table')}</div><div id="chartSource" class="filelist space"></div>
 ${refs(['atlas.json','Review hashes'],['../../reve/lab/atlas.py','Data selection'])}</div>`;
 function lesson(){
  const u=D.needs.find(r=>r.id===value('needId'));
  el('implication',`<h3>${e(u.finding)}</h3><div class="grid3 block">${[['Direct evidence',u.direct],['At the drive',u.local],['Outside the drive',u.outside]].map(([k,v])=>`<div class="shadecard"><h4>${k}</h4><p class="note">${e(v)}</p></div>`).join('')}</div>
  <div class="space">${box('Try to break the design.',e(u.counterexample),true)}</div><p class="caption">Requirements · ${e(u.requirements)} &nbsp; / &nbsp; ${e(u.scope)}</p>`)
 }
 let page=0;
 function lookup(){
   const q=value('docSearch').toLowerCase().trim().split(/\s+/),mode=value('docType');
   const results=D.docs.filter(row=>(mode==='all'||(mode==='plan')===row[0].endsWith('-TEST'))&&q.every(word=>channelMatch(row,word)));
   const from=page*12,to=Math.min(from+12,results.length);
   el('docList',results.slice(from,to).map(([k,t,s])=>`<a href="${e(k)}.md" class="docItem"><span class="kicker">${e(k)}</span><div><h4>${e(t)}</h4><p>${e(s)}${s.length===195?'…':''}</p></div><span>↗</span></a>`).join(''));
   text('docCount',results.length?`${from+1}–${to} of ${results.length} notes`:'No matching notes');
   $('previousDoc').disabled=!page;$('nextDoc').disabled=to===results.length
 }
 function inputTable(){
   const rows=D.links.filter(k=>(value('inputType')==='json')===k.endsWith('.json')&&k.toLowerCase().includes(value('inputSearch').toLowerCase().trim()));
   el('chartSource',rows.map(k=>doc(k)).join('')||'No files found')
 }
 $('nextDoc').onclick=()=>{page++;lookup()};
 $('previousDoc').onclick=()=>{page--;lookup()};
 listen('docSearch docType',()=>{page=0;lookup()});listen('needId',lesson);listen('inputSearch inputType',inputTable);
 lesson();lookup();inputTable()
}
function vigilance(){
 function guard(){
   const k=value('permission'),pair=k==='pair',dual=k==='both';
   const a=D.guard[pair?'13368_normal':'13360_'+k],b=pair?D.guard['13384_normal']:a;
   const lines=pair?[series('Leg 13368',a,2,.001,.05),series('Leg 13384',b,2,.001,.05)]:
     [series('Actual compression',a,6,1000,.05,{wash:true}),series('Sensor',b,1,.001,.05,{dashed:true})];
   const i=a.findIndex(r=>r[4]||r[5]);
   const flags=pair?[]:[{t:15,desc:'Position frozen at 15 ms'}];
   if(i>=0)flags.push({t:a[i][0]*.05,desc:`Disagreement at ${f(a[i][0]*.05,2)} ms`});
   plot('compareGuard',lines,{yTitle:pair?'Current requested after rate limiting':'Compression',unit:pair?'A':'mm',x0:12,x1:40,
     cursor:pair?21.6:36.5,dp:3,flags});
   const noteText=pair?
    box('Both responses are legitimate.',`The current requests differ by ${f((b[432][2]-a[432][2])/1000,3)} A at 21.6 ms. Any single prediction using only the host messages must miss by at least half the difference on one leg. The local check uses the sensor history and stays within 1 mA across all 32 healthy landings.`):
    box(dual?'No disagreement detected.':'The rotating shaft gives it away.',(dual?
      'Both readings agree even as the leg keeps moving. All 32 legs exceeded travel.':
      'The compression reading stays still while the shaft turns. The additional comparison flags 32 of 32 cases.')+
      ' The simulated motion continues after any warning so we can see the consequences. The controller never sees the actual compression curve.',dual);
   el('whyGuard',noteText)
 }
 function rack(){
   const r=D.strip.find(row=>row.variant===value('stripFault'));
   const ok=!r.false&&!r.miss&&r.travel===r.stroke;
   el('stripDetail',metrics([
     ['Before a quarter turn',scoreText(r.covers,r.angle),'With 50 µs reserved to withdraw',r.miss?'negative':'positive'],
     ['Before 65 mm travel',scoreText(r.travel,r.stroke),'Only cases crossing that line',r.travel===r.stroke?'positive':'negative'],
     ['Premature alarms',scoreText(r.false,r.n),'Including healthy controls',r.false?'negative':'positive']
   ])+box(ok?'Early enough for this test.':'This installation misses the goal.',(r.miss?'An absent or premature warning earns no credit.':`Shortest remaining lead before a quarter turn was ${f(r.min_us)} µs.`)+` A single marker at 2 mm warned in time in ${r.vane} of ${r.angle} quarter-turn cases. A warning cannot support the weight of a falling leg.`,!ok))
 }
 function engagement(){
   const ms=+value('engagement'),r=D.support.find(x=>x.action==='wait'+ms);
   const test=D.support.filter(x=>x.ms===ms&&x.action.startsWith('corner'));
   const lower=test.length?Math.min(...test.map(x=>x.captured)):null;
   const prev=D.support.find(x=>x.action==='prior'+ms);
   const base=D.passive.find(x=>x.action==='bare');
   el('timingCost',metrics([
     ['Held and settled',scoreText(r.captured,r.n),'Including those with hard impacts',r.captured<r.n?'negative':'positive'],
     ['Also within impact limit',scoreText(r.clear,r.n),'Ground force at most 328 N, rounded'],
     ['Maximum support force',fmt(r.peak_support_N,'N',0),'Ideal support only'],
     ['Peak absorption rate',fmt(r.power_W,'W',0),'Short event, across these trials']
   ])+'<div class="block">'+D.support.filter(x=>x.action.startsWith('wait')).map(x=>
     bar(x.ms+' ms',x.captured,x.n,x.ms===ms?colors[1]:colors[0],scoreText(x.captured,x.n))).join('')+'</div>'+
     note('The model connects a spring and damper at the current position after power is removed. On a separate earlier set, removing drive alone used up the available travel in all '+base.n+' trials.')+
     (prev?box('Check part variation.',`At ${ms} ms the earlier design held ${prev.captured} of 160. The revised design held ${r.captured}, but only ${lower} at the weakest result across four tolerance combinations. No physical device has demonstrated this response.`,true):
       box('A design target only.','Choose 2 or 10 ms to include the previous design and changes in spring stiffness and damping.')))
 }
 listen('permission',guard);listen('stripFault',rack);listen('engagement',engagement);guard();rack();engagement()
}
