const lab = JSON.parse(byId('recording').textContent);
const pairs = {
  g12_free: ['No load · 12 to 1', 'Both joints follow a mirrored move', 'Each motor accelerates, waits and returns. The higher reduction cuts electrical energy on this stroke, but the rotor adds more inertia at the joint.', 'g8_free'],
  g8_free: ['No load · 8 to 1', 'A smaller reduction demands more current', 'The 8-to-1 drive has less reflected inertia. It needs more motor current for the same output acceleration.', 'g12_free'],
  g12_gravity: ['Loaded · 12 to 1', 'Load uses part of the acceleration budget', 'The nominal 17.28 N·m load leaves less current for motion. The software request reaches its limit, and the output can rest away from the target.', 'g12_gravity_b1000'],
  g8_gravity: ['Loaded · 8 to 1', 'The 60 A request reaches its limit', 'The winding peak can exceed a current command. The original friction estimate leaves a position error after the return.', 'g8_gravity_b1000'],
  g12_gravity_b1000: ['Smoother hold · 12 to 1', 'A smoother correction brings the load closer to zero', 'The software gradually changes its friction estimate within a 1 milliradian band. This improves the loaded return on this mechanism.', 'g12_gravity'],
  g8_gravity_b1000: ['Smoother hold · 8 to 1', 'A smaller hold error on the original reduction', 'This uses the same smooth transition near standstill. Compare the last 10 ms with the original loaded command.', 'g8_gravity'],
  g8_low_eta_b0: ['Higher friction · Original', 'The drive assumes 90% efficiency but achieves 80%', 'Watch the position error after the return. The controller knows the load but misjudges the loss in the transmission.', 'g8_low_eta_b1000'],
  g8_low_eta_b1000: ['Higher friction · Smoother', 'Better position can hide more torque variation', 'The smoother law reduces the final position error here. The range of shaft torque grows from about 0.27 to 1.20 N·m in the last 10 ms.', 'g8_low_eta_b0'],
  g12_wall: ['Soft obstacle · 12 to 1', 'The load sensor changes the response to contact', 'Axis A encounters a compliant obstacle. The extra feedback reduces its command. Axis B moves freely on the same timeline.', 'g12_slow_wall'],
  g8_wall: ['Soft obstacle · 8 to 1', 'The drive pushes into the modeled obstacle', 'The instrument at the tip of A measures contact. Torque through the gear also accelerates the load, so the two readings differ.', 'g12_wall'],
  g12_slow_wall: ['Slow approach · 12 to 1', 'A slower approach lowers the contact peak', 'The move takes twice as long and uses lower position gains. The comparison changes both speed and tuning. It does not define a safe impact limit.', 'g12_wall'],
  g12_hard: ['Hard impact · 12 to 1', 'The load keeps moving after shutdown', 'A rigid obstacle overwhelms the contact sensor. The controller later detects an angle mismatch. The unsupported joint moves another 7.01° after drive permission disappears.', 'g8_hard'],
  g8_hard: ['Hard impact · 8 to 1', 'The force reading fails while the motor stays enabled', 'The sensor cannot report the full impact. The test disables its extra correction while the position task continues to push. A real contact task needs a defined fallback.', 'g12_hard'],
  g12_disturbance: ['Sudden load · With sensor', 'An unplanned load disturbs the hold', 'Axis A receives a 40 ms torque disturbance. The distal sensor provides an extra current correction. Compare the reaction without that feedback.', 'g12_disturbance_no_feedback'],
  g12_disturbance_no_feedback: ['Sudden load · Without correction', 'The position loop must notice displacement first', 'The load cell still records the disturbance, but the compensating term is zero. Watch how far the output travels.', 'g12_disturbance'],
  g12_play15: ['Gear play · 12 to 1', 'Small gear clearance trips the angle check', 'With 0.15° of total play the motors turn before their loads follow. Opening the angle tolerance could also conceal a broken shaft.', 'g8_play15'],
  g8_play15: ['Gear play · 8 to 1', 'The same clearance passes on the lower ratio', 'The motors and outputs move differently as the gear takes up play. Neither drive drops out on this stroke.', 'g12_play15'],
  g12_wrong: ['Wrong ratio · Full move', 'A large move exposes the wrong gear setting', 'Both physical reductions are 12 to 1. The controller tests agreement using 8 to 1. The error grows with travel until the check stops motion.', 'g12_tiny_wrong'],
  g12_tiny_wrong: ['Wrong ratio · Tiny move', 'The same setup mistake can escape a small test', 'A move of only about 0.23° never separates the two angle estimates enough to trip. Commissioning needs a separate check of the transmission.', 'g12_wrong'],
  g12_disconnect: ['Broken shaft · Axis A', 'A broken shaft separates the motor from its load', 'The motor accelerates while the output moves under gravity. The angle check eventually removes A’s drive. B has its own command and continues.', 'g12_power'],
  g12_power: ['Power permission lost · Both', 'Turning off the motors does not support the load', 'The fixture removes common permission while gravity acts on both joints. This test does not include an independent brake or a collapsing supply model.', 'g12_disconnect'],
  g12_lost_b1000: ['Lost commands · Axis A', 'One command expires while the other motor runs', 'At 90 ms the local task stops updating A. Its previous command expires 4.5 ms later. A falls under load while B remains controlled.', 'g12_power'],
  g12_hot: ['Warm windings · With noise', 'The same move costs more with hotter copper', 'Winding resistance rises by 40%. The fixture also adds current bias and noise. This combined case cannot isolate their separate effects.', 'g12_free'],
};
for (const [profile,label] of [['P','Small'],['arm','Arm'],['H','Heavy']]) {
  pairs[profile+'_free']=[label+' · Free move', label+' motor on the original motion fixture', 'This synthetic motor runs at its own reference voltage, acceleration and reduction. Compare a free move with an obstacle at the same settings.',profile+'_wall'];
  pairs[profile+'_wall']=[label+' · Obstacle', 'The '+label.toLowerCase()+' joint meets resistance', 'Only A has an obstacle. This earlier fixture closes the position loop without the distal contact correction. Its voltage and wiring differ from the later gearing trial.',profile+'_free'];
}
const supplyInfo = {
  passive:['Voltage cutoff alone','The returning energy raises the supply voltage','Both motors brake as the external source disconnects. The capacitor charges until the independent circuit withdraws permission. Current continues briefly through the windings.','pilot'],
  pilot:['Separate contact opens','The independent contact responds first','A modeled contact opens with the supply. Its own delay and the switch response set the interruption time. This arrangement cannot detect every cable fault.','passive'],
  shunt:['2 Ω braking resistor','A normal voltage can conceal the lost supply','The resistor absorbs braking energy. Voltage stays in range and both drives remain enabled after the source disconnects.','pilot'],
  weak:['5 Ω braking resistor','A higher resistance leaves less voltage margin','The resistor absorbs energy more slowly. The voltage still looks acceptable to the test circuit.','shunt'],
  absent:['No voltage cutoff','Without the cutoff the voltage exceeds 46 V','This deliberate defect removes the independent voltage veto and leaves no local energy sink. The line at 46 V is a study threshold.','passive'],
  drive:['Drawing power','Loss of the feed pulls the voltage down','The motors draw energy from the capacitors. A low-voltage cutoff removes drive before the end of the trace.','passive'],
  stopped_clock:['FPGA clock stops','The last digital status can be wrong','The logic freezes with both channels marked live. The separate watchdog still removes permission. Compare that decision with the winding current.','passive'],
  unreported_interruption:['Lost supply indication','The missing source goes unreported','The separate contact indication stays high and the braking resistor hides the loss of the feed. A motor command can outlive the connection.','pilot'],
  shunt_welded:['Braking switch stuck on','Unrequested current exposes the stuck switch','The resistor conducts without a command. An independent current check withdraws permission in this modeled case.','reserve'],
  reserve:['Limited braking time','The monitor stops after sustained resistor current','The separate monitor totals the time above its current threshold. It requires a functioning current measurement.','shunt'],
  zero_settled:['At speed · Zero command','Very little load can hide a disconnection','These motors have a longer speed lead-in. With little current, rail voltage alone gives limited evidence of a missing source.','braking_settled'],
  braking_settled:['At speed · Braking','Braking raises the rail after the longer lead-in','The motors have run for 20 ms before the feed opens. The voltage detector still has to wait for stored energy to build up.','passive'],
  driving_settled:['At speed · Drawing power','The capacitor must briefly supply both drives','The 20 ms lead-in changes the initial winding currents. Compare the loss of permission with the shorter trial.','drive']
};

let view, key, info, clip, rows, index, axis='a', zoom=false, magnify=true, display, lo, hi;
let animation=null, epoch=0;
const timeUnit=()=>view==='power'?'µs':'ms';
const at=()=>rows[index];
const reading=(label,a,b)=>'<div class="read"><span>'+label+'</span><span'+(b===undefined?' class="full"':'')+'>'+a+'</span>'+(b===undefined?'':'<span>'+b+'</span>')+'</div>';
const metric=(k,v)=>'<span>'+k+' <strong>'+v+'</strong></span>';
const choice=(id, options, value)=>{
  const el=byId(id);
  el.replaceChildren(...options.map(([k,label])=>new Option(label,k)));
  el.value=value;
  assert(el.selectedIndex>=0,'Missing choice for '+id);
};
function samples(data, scale) {
  const names=Object.keys(scale);
  return data.map(record=>{
    const r={};
    for(let j=0;j<names.length;j++) r[names[j]]=record[j]/scale[names[j]];
    if (view==='motion') {
      r.time=r.frame/20;
      const t=(r.time-12)/(1000*clip.case.T);
      const ease=u=>u<0?0:u>1?1:u*u*u*(10-15*u+6*u*u);
      const q=clip.score[0].stroke_rad*(ease(t)-ease(t-1-.025/clip.case.T));
      r.a_goal=q;r.b_goal=-q;
    } else r.time=r.us;
    return r;
  });
}

function motionSignals() {
  const col=k=>axis+'_'+k;
  const value=(k,f=1)=>r=>r[col(k)]*f;
  const motion=track('Joint position','°',[line('Output',value('output',180/Math.PI),'teal',3),line('Target',value('goal',180/Math.PI),'blue',3,true)]);
  const current=track('Torque-producing current','A',[line('Winding mean',col('iq'),'teal',3),line('Requested',col('command'),'blue',3,true,true)]);
  const moments=[line('Shaft',col('transmitted'),'teal',3)];
  if(axis==='a' && clip.case.task==='wall') moments.push(line('Contact','contact','gold',3));
  if(axis==='a' && clip.source!=='motion' && (clip.case.task==='wall'||clip.case.bump)) {
    moments.push(line('Sensor',r=>r.failed<0?r.measured:null,'blue',3,true,true));
  }
  const force=track('Torque','N·m',moments);
  const tracking=track('Position error','mrad',[line('Output − target',r=>1000*(r[col('output')]-r[col('goal')]),'teal',3)]);
  const s=byId('signals').value;
  if(s==='drive')return [[
      track('Controller current','A',[line('Request',col('command'),'blue',3,true,true),line('Accepted',col('accepted'),'teal',3,false,true)]),
      track('Current feedback','A',[line('Winding mean',col('iq'),'teal',3),line('Indicated',col('indicated'),'blue',3,true),line('Phase peak',col('phase'),'gold',3)]),
      track('High-side commands','%',['u','v','z'].map((k,i)=>line(['U','V','W'][i],value(k,1/18),['teal','blue','gold'][i],1,i===1,true)))
    ],'Each sample covers one 50 µs switching period. The phase peak is unsigned. Command duty counts logic outputs before driver delay.'];
  if(s==='response')return [[tracking,track('Joint speed','rad/s',[line('Output',col('w'),'teal',3)]),force],
    'One milliradian (mrad) is 0.057°. Shaft torque comes from gear deflection. A contact measurement can include a different load.'];
  if(s==='energy')return [[
      track('Bridge energy','J',[line('Net input',col('dc'),'teal',4),line('Returned',col('regen'),'gold',4,true)]),
      track('Phase current','A',[line('Absolute peak',col('phase'),'gold',3)]),current],
    'Net input already includes returns. Returned energy sums whole periods of net regeneration. A fixed simulated supply accepts that energy.'];
  return [[motion,current,force], 'The controller requests current every 0.5 ms. Each winding mean spans 50 µs. Shaft torque is calculated from the simulated gear, independently of the current reading.'];
}

function railSignals() {
  const both=(name,unit,a,b)=>track(name,unit,[line('A',a,'teal'),line('B',b,'blue',2,true)]);
  const voltage=track('Supply voltage','V',[line('Rail','V','teal',3),line('Detector','sense_V','blue',3,true)],clip.score.max_V>46?{limit:46}:{});
  const decisions=track('Permission','0 / 1',[line('Hardware','grant','teal',0,false,true),line('FPGA A',r=>r.live&1,'blue',0,true,true),line('Trip','veto','gold',0,true,true)],{bounds:[0,1]});
  const s=byId('signals').value;
  if(s==='winding')return [[both('Phase U','A','phase_A_U','phase_B_U'),both('Torque-producing current','A','q_A','q_B'),decisions],
    'Phase U is one winding. Torque-producing current combines all three in the rotating motor frame. The dashed vertical marker is the disconnection.'];
  if(s==='storage')return [[voltage,track('Current','A',[line('Feed','line_A'),line('Capacitor','bulk_A','blue',2,true)]),
      track('Energy','J',[line('Motor port','port_J','teal',3),line('Sink','dump_J','gold',3,true)])],
      'Energy accumulates from the start of the test, including the hidden lead-in. Negative feed current means energy flows back to the source.'];
  return [[voltage,decisions,both('Phase U','A','phase_A_U','phase_B_U')],
    'The feed opens at 0 µs. The hardware can withdraw permission even when the digital state freezes. The voltage and winding peaks at left use the full solver record.'];
}

function state(id, message, cls='') {
  const el=byId(id);
  el.className='state '+cls;
  el.textContent=message;
}
function showMotion(r) {
  const actual=clip.ratio;
  const factor=magnify?(clip.score[0].stroke_rad===0?1000:clip.score[0].stroke_rad<.01?100:10):1;
  for (const a of ['a','b']) {
    const out=angle(r[a+'_output']), motor=angle(r[a+'_motor'])*actual;
    const go=angle(r[a+'_goal']);
    byId('arm-'+a).setAttribute('transform','rotate('+(-out*factor)+')');
    byId('goal-'+a).setAttribute('transform','rotate('+(-go*factor)+')');
    byId('rotor-'+a).setAttribute('transform','rotate('+(-motor)+')');
    txt('out-'+a,fmt(out,3)+'°');
    const permitted=r.live&(a==='a'?1:2);
    state('run-'+a,permitted?'Drive enabled':'Drive off',permitted?'on':'bad');
  }
  byId('dial-key').innerHTML='<span>'+mark('teal')+'Output ×'+factor+'</span> <span>'+mark('blue',true)+'Target ×'+factor+'</span> <span>'+mark('gold')+'Rotor ×1</span>';
  let s=reading('Rotor angle',fmt(angle(r.a_motor)*actual,2)+'°',fmt(angle(r.b_motor)*actual,2)+'°')+
    reading('Output speed',fmt(r.a_w)+' rad/s',fmt(r.b_w)+' rad/s')+
    reading('Current target',fmt(r.a_command)+' A',fmt(r.b_command)+' A')+
    reading('Request limit',r.a_limited?'At limit':'Within',r.b_limited?'At limit':'Within')+
    reading('Shaft torque',fmt(r.a_transmitted)+' N·m',fmt(r.b_transmitted)+' N·m');
  if(clip.case.task==='wall') s+=reading('Contact on A',fmt(r.contact,3)+' N·m');
  if(clip.source!=='motion' && (clip.case.task==='wall' || clip.case.bump))
    s+=reading('Tip sensor A',r.failed>=0?'Signal unusable':fmt(r.measured,3)+' N·m');
  if (r.a_flags || r.b_flags) {
    const brief=f=>f&1?'Angle fault':f?'Fault '+f:'No flag';
    s+=reading('Recorded fault',brief(r.a_flags),brief(r.b_flags));
  }
  byId('readings').innerHTML=s;
}

function showSupply(r) {
  const broken=r.time>=0;
  byId('blade').setAttribute('d',broken?'M64 27L92 7':'M64 27H95');
  byId('blade').style.stroke=color(broken?'gold':'teal');
  byId('load').style.stroke=color(r.conductance_S>0?'gold':'line');
  byId('load').style.visibility=clip.score.dump===0?'hidden':'visible';
  byId('motor-icon').style.stroke=color(r.grant?'teal':'axis');
  state('feed',broken?'Feed open':'Feed connected',broken?'bad':'on');
  state('grant',r.grant?'Hardware allows drive':'Hardware stop',r.grant?'on':'bad');
  const present=r.live===3?'A and B':r.live===1?'A':r.live===2?'B':'Neither';
  byId('readings').innerHTML=reading('Rail voltage',fmt(r.V,3)+' V')+
    reading('Logic reports live',present)+reading('Switches on',r.gates.toString(2).replaceAll('0','').length+' of 12')+
    reading('Braking resistor',clip.score.dump===0?'Absent':fmt(r.V*r.conductance_S)+' A')+
    reading('Motor','Axis A','Axis B')+
    reading('Phase U',fmt(r.phase_A_U)+' A',fmt(r.phase_B_U)+' A');
}

function motionSummary() {
  const s=clip.score[axis==='a'?0:1];
  txt('detail-title','Axis '+axis.toUpperCase()+' over '+fmt(s.duration_ms,1)+' ms');
  let label='The windings peaked at '+fmt(s.winding_peak_A,3)+' A. The bridge took '+fmt(s.net_J,3)+' J net.';
  if(s.contact_peak_Nm>0) label+=' Peak contact was '+fmt(s.contact_peak_Nm,2)+' N·m.';
  if(s.off_ms!==null) label+=' Drive permission ended at '+fmt(s.off_ms,3)+' ms.';
  else if(s.settled_ms!==null) label+=' The return settled in '+fmt(s.settled_ms,2)+' ms.';
  else label+=' No drive shutdown in this window.';
  txt('detail',label);
}

function setupScene() {
  const motion=view==='motion', c=clip.case, s=clip.score;
  const [label,title,summary,other]=info;
  txt('title',title);txt('finding',summary);
  txt('other','Compare with '+(motion?pairs:supplyInfo)[other][0]+' →');
  byId('other').onclick=()=>loadTrial(other,at().time);
  byId('axes').hidden=!motion;
  byId('scale').hidden=!motion;
  if(motion) {
    txt('plant-title','Joint motion');
    const p=({H:'Heavy',arm:'Arm',P:'Small'})[c.profile];
    byId('facts').innerHTML=metric('Motor',p)+metric('Supply',fmt(clip.volts,1)+' V fixed')+
      metric('Reduction',clip.ratio+' to 1')+metric('Load',fmt(s[0].gravity_Nm)+' N·m')+
      metric('Stroke',fmt(angle(s[0].stroke_rad),2)+'°')+metric('Period','50 µs');
    makeDials();motionSummary();
    byId('method').innerHTML='<p>The outer needle follows the simulated output. The blue marker gives the planned angle. The inner amber mark turns with the motor at true scale. Positive rotation is counterclockwise. Use the switch to show all angles at true scale.</p>'+
      '<p>The time slider selects recorded samples. The arrow buttons move one saved sample. Select a point in any graph to inspect its neighbors. Zoom follows the time cursor. Lines join retained 50 µs frames, normally 0.5 ms apart, with extra points near transitions and extrema. Very short effects can be invisible. A sensor gap marks an invalid reading.</p>'+
      '<p>Current request is the local software output. Accepted current comes from FPGA state. Indicated current uses the captured phases and angle. Winding mean comes from the motor model. A current request can persist after the drive loses permission. Switch commands are distinct from conduction.</p>'+
      '<p>Motion time starts after fixture setup. Target angles use the scored stroke and its smooth reference curve. A powered hold is not independent support. See <a href="MOTION.md">motion</a>, <a href="GEARBOX.md">gearbox</a> and <a href="HOLD-POSITION.md">loaded position</a>.</p>'+
      '<p>Run <code>'+key+'</code> · <a href="../../revc/evidence/'+clip.source+'.json">manifest</a> · Raw SHA-256 <code>'+clip.digest+'</code></p>';
  } else {
    txt('plant-title','Supply path');
    byId('facts').innerHTML=metric('Supply',fmt(s.supply,1)+' V')+metric('Current request',fmt(s.A,0)+' A per motor')+
      metric('Reduction','8 to 1')+metric('Joint speed','12 rad/s imposed')+
      metric('Recorded spacing',fmt(s.sample/36,0)+' µs');
    makeCircuit();
    txt('detail-title','After the feed opens');
    txt('load-label',s.dump===0?'':'Sink');
    const end=s.grant?'Hardware permission remained active.':'Last switch off at '+fmt(s.last_us,2)+' µs.';
    txt('detail','Rail range '+fmt(s.min_V)+' to '+fmt(s.max_V)+' V. Winding peak '+fmt(s.peak_phase_A)+' A. '+end);
    byId('method').innerHTML='<p>The external source opens at zero microseconds (µs). Negative time shows the last quarter millisecond before opening. The motors follow an imposed speed. This is a separate simulation from the moving joints.</p>'+
      '<p>The switch count shows the sampled bridge state. Permission does not require a switch to be on at every instant. A latched trip and a change in the FPGA’s live indication are separate events. Samples are spaced '+fmt(s.sample/36,0)+' µs apart. Peak voltage and current use the finer calculation. Lines join recorded samples. The slider never invents intermediate measurements.</p>'+
      '<p>Run <code>'+key+'</code> · <a href="REJECTION.md">test conditions</a> · <a href="../../revc/evidence/reject-trace.csv">recorded waveforms</a> · <a href="../../revc/evidence/reject.csv">complete results</a>.</p>';
  }
}

function seek(t) {
  pause();
  selectSample(nearest(rows,t));
}
function jumpList(){
  const buttons=byId('jumps');
  buttons.replaceChildren();
  const add=(label,t)=>{
    const b=document.createElement('button');
    b.type='button';b.textContent=label;
    b.onclick=()=>seek(t);buttons.append(b);
  };
  add('Start',rows[0].time);
  if(view==='motion') {
    const p=clip.case,s=clip.score[axis==='a'?0:1];
    if(p.fault!=='ok'||p.bump) add(p.bump?'Load applied':'Fault injected',p.event/20+.05);
    if(s.hit_ms!==null) add('First contact',Math.ceil(20*s.hit_ms)/20);
    const peak=p.task==='wall'&&axis==='a'?'contact':axis+'_phase';
    add(peak==='contact'?'Contact peak':'Winding peak',rows.reduce((a,b)=>a[peak]>=b[peak]?a:b).time);
    if(s.off_ms!==null) add('Drive off',Math.floor(s.off_ms*20+1)/20);
    if(s.stroke_rad && 37+2000*p.T<s.duration_ms) add('Target back',37+2000*p.T);
  } else {
    add('Feed opens',0);
    if(!clip.score.grant) add('Permission lost',rows.find(r=>r.grant===0).time);
    const low=clip.score.A>0;
    add(low?'Lowest rail':'Highest rail',rows.filter(r=>r.us>=0).reduce((a,b)=>(low?a.V<=b.V:a.V>=b.V)?a:b).time);
  }
  add('End',rows.at(-1).time);
}

function draw(){
  if (!rows || byId('bench').hidden) return;
  lo=0; hi=rows.length-1;
  if(zoom){
    const w=(rows[hi].time-rows[0].time)*(view==='motion'?.09:.06);
    const start=Math.min(rows[hi].time-w,Math.max(rows[0].time,at().time-w/2));
    lo=nearest(rows,start);hi=nearest(rows,start+w);
  }
  const [specs, explanation]=view==='motion'?motionSignals():railSignals();
  txt('explain',explanation);
  display=drawSignals(byId('graphs'),specs,rows,lo,hi,timeUnit(),seek);
  selectSample(index);
}

function selectSample(i){
  index=Math.max(0,Math.min(rows.length-1,i));
  if (index<lo || index>hi) return draw();
  const r=at();
  const stamp=fmt(r.time,view==='motion'?2:3)+' '+timeUnit();
  byId('cursor').value=r.time;
  byId('cursor').setAttribute('aria-valuetext',stamp);
  byId('stamp').value=stamp;
  byId('prev').disabled=index===0;
  byId('next').disabled=index===rows.length-1;
  if(view==='motion')showMotion(r);else showSupply(r);
  display(r);
}

function loadTrial(name, time) {
  pause();
  key=name;clip=lab[view][key];
  info=(view==='motion'?pairs:supplyInfo)[key];
  byId('trial').value=key;
  assert(clip&&info,'Unknown trial');
  rows=samples(clip.data,lab.scales[view]);
  const focus=view==='power' ? (clip.score.grant ? 100 : clip.score.last_us+3) :
    (clip.score[0].off_ms!==null ? clip.score[0].off_ms+1 : clip.case.task==='wall' ? clip.score[0].hit_ms+4 : 44);
  index=nearest(rows,time??focus);
  byId('cursor').min=rows[0].time;
  byId('cursor').max=rows.at(-1).time;
  byId('cursor').step='any';
  setupScene();jumpList();draw();
}
function setAxis(value){
  axis=value;
  setPressed('a',axis==='a');setPressed('b',axis==='b');
  motionSummary();jumpList();draw();
}
function pause(){
  if(animation!==null) cancelAnimationFrame(animation);
  animation=null;txt('play','Play');
}
function play() {
  if(animation!==null) {pause();return;}
  if(index===rows.length-1)selectSample(0);
  const startTime=at().time;
  epoch=performance.now();txt('play','Pause');
  const span=rows.at(-1).time-rows[0].time;
  const duration=Number(byId('speed').value)*1000;
  function tick(now){
    const t=startTime+Math.max(0,now-epoch)*span/duration;
    const i=nearest(rows,t);
    if(i!==index) selectSample(i);
    if(index===rows.length-1) pause();
    else animation=requestAnimationFrame(tick);
  }
  animation=requestAnimationFrame(tick);
}
function setZoom(z) {
  zoom=z;setPressed('full',!z);setPressed('close',z);draw();
}

const labels={
  buy:'Purchased c1 and x1',region:'Regional processors',local:'Motor-mounted processors',
  'region-star':'Regional, separate power wires',line:'Regional on EtherCAT',pair:'Paired FPGA',
  central:'Central FPGA', 'buy-n1':'Purchased, n1 on arms', 'buy-near':'Regional purchased drives',
  'heavy-only':'Custom heavy drives', 'buy-small':'Purchased small drives', 'local-star':'Motor-mounted, separate wires'
};
const usd=(v,n=0)=>new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',minimumFractionDigits:n,maximumFractionDigits:n}).format(v);
const number=id=>Number(byId(id).value);
function option(container,id,label,values,handler) {
  const w=document.createElement('label');
  w.className='select';
  w.innerHTML=label+'<select id="'+id+'"></select>';
  byId(container).append(w);choice(id,values,values[0][0]);
  byId(id).onchange=handler;
}
const counts=[[24,'24 motors'],[48,'48 motors']];
function priceRows(){
  const n=number('units'), a=number('motors'), c=number('cells'), g=number('gear');
  return lab.installation.robots.filter(r=>r.axes===a&&r.robots===n&&r.cells===c&&r.gear===g);
}
function prices() {
  const records=priceRows();
  const buy=records.find(r=>r.name==='buy'), regional=records.find(r=>r.name==='region');
  const fixed=buy.installed_USD-buy.adapter_USD;
  return {buy,regional,fixed,original:buy.adapter_USD/buy.axes,tie:(regional.installed_USD-fixed)/buy.axes};
}
const adapter=byId('adapter');
let pricingMode='estimate';
function priceMode(mode) {
  pricingMode=mode;
  drawCost();
}
function drawCost() {
  const {buy,regional,fixed,original,tie}=prices();
  if(pricingMode!=='manual')adapter.value=pricingMode==='tie'?tie:original;
  const use=pricingMode==='tie'?tie:pricingMode==='estimate'?original:number('adapter');
  const commercial=fixed+use*buy.axes;
  const saving=commercial-regional.installed_USD;
  const label=Math.abs(saving)<.005?'The two options tie.':
    (saving<0?'Buying':'Building regionally')+' saves '+usd(Math.abs(saving))+' per robot.';
  byId('adapter-value').value=usd(use,2);
  const n=buy.robots;
  const count=n===1?'one robot':n+' robots';
  txt('price-scope','Per robot in a run of '+count+'. Prices exclude common sensors, brakes and development.');
  const records=priceRows().filter(r=>['region','local','line','region-star','pair','central','buy'].includes(r.name))
    .map(r=>({...r,cost:r.name==='buy'?commercial:r.installed_USD})).sort((a,b)=>a.cost-b.cost);
  const max=Math.max(...records.map(r=>r.name==='buy'?fixed+250*buy.axes:r.cost));
  byId('bars').innerHTML=records.map(r=>{
    const hue=r.name==='buy'?'gold':r.name==='region'?'teal':'axis';
    return '<div class="price"><div class="row spread"><span>'+labels[r.name]+'</span><span><b>'+usd(r.cost)+'</b> · '+
      fmt(r.installed_g/1000)+' kg</span></div><div class="bar" aria-hidden="true"><div style="width:'+(r.cost/max*100)+'%;background:'+color(hue)+'"></div></div></div>';
  }).join('');
  const text=saving>0.005?'At this volume, a custom design could absorb '+usd(saving*n)+' more engineering cost before losing its price advantage.':
    'There is no margin here for extra custom development on price alone.';
  byId('price-result').innerHTML='<h3>'+label+'</h3><p>The two systems tie at <b>'+usd(tie,2)+'</b> per purchased motor. The reference adapter costs '+usd(original,2)+'.</p><p>'+text+'</p>';
  txt('common','For this robot, common sensor and brake allowances add '+usd(buy.instrument_USD+buy.support_USD)+' and '+fmt((buy.instrument_g+buy.support_g)/1000)+' kg to every option. These parts have not been qualified.');
}
function drawLoss() {
  const n=number('loss-size'), name=byId('architecture').value, needed=byId('service').value;
  const data=lab.installation.groups.filter(r=>r.axes===n&&r.name===name&&r.needed===needed);
  assert(data.length===4,'Missing comparison');
  const noun=needed==='commands'?'command paths':'powered motors';
  byId('masks').innerHTML=data.map(r=>{
    const risk=r.single_masks_both;
    const dots=Array.from({length:r.unique_masks},(_,i)=>'<i'+(i<risk?' class="risk"':'')+'></i>').join('');
    const label=(r.sections===1?'One supply':'Two supplies')+' · '+(r.assignment==='neighbors'?'Neighbors':'Separated');
    return '<div class="mask"><div class="row spread"><span>'+label+'</span><b>'+risk+' of '+r.unique_masks+'</b></div>'+
      '<div class="dots" aria-hidden="true">'+dots+'</div><p class="small">Largest loss covers '+r.supply_or_local_max_axes+' '+noun+
      '. Two losses affect both partners in '+r.double_masks_both+' of '+r.double_masks+' distinct combinations.</p></div>';
  }).join('');
  txt('loss-note','Amber squares count sets that remove both members of at least one support pair. Separating power paths helps only when shared commands and support also permit it.');
  const model=name==='buy'?'buy':'region';
  const s=lab.installation.power.filter(r=>r.name===model&&r.axes===n&&r.window===9&&r.gear===12);
  assert(s.length===3, 'Missing supply cases');
  byId('supply-options').innerHTML='<h3>'+labels[model]+' · '+n+' motors</h3>'+s.map(r=>{
    const caption=({'pooled':'One shared source','one per section':'One demand on each','both in one section':'Both demands on one'})[r.urgent];
    return '<div class="price"><div class="row spread"><span>'+caption+'</span><b>'+fmt(r.available_phase_A)+' A each</b></div><div class="bar" aria-hidden="true"><div style="width:'+
    (r.available_phase_A/40*100)+'%;background:'+color(r.available_phase_A>=40?'teal':'gold')+'"></div></div>'+
    '<p class="small">'+fmt(r.urgent_per_section_A)+' A requested on a '+fmt(r.available_per_section_A)+' A section</p></div>';
  }).join('');
  const extra=s.find(r=>r.sections===2);
  byId('supply-cost').innerHTML='<h3>Splitting adds '+usd(extra.total_delta_USD)+' and '+fmt(extra.total_delta_g/1000)+' kg</h3>'+
      '<p>Includes wiring changes and another power path. Excludes any changes to the battery, host and structure.</p>'+
      (name===model?'':'<p>This power example uses the regional design. Only the failure counts use your selected design.</p>');
}
function controls() {
  option('price-choices','units','Production run',[[1,'1 robot'],[10,'10 robots'],[100,'100 robots']],drawCost);
  option('price-choices','motors','Robot size',counts,drawCost);
  option('price-choices','cells','Supply',[[8,'8 cells'],[10,'10 cells']],drawCost);
  option('price-choices','gear','Heavy joint',[[8,'8 to 1'],[12,'12 to 1']],drawCost);
  adapter.oninput=()=>priceMode('manual');
  byId('estimate').onclick=()=>priceMode('estimate');
  byId('tie').onclick=()=>priceMode('tie');
  option('loss-choices','architecture','Failure comparison',
    ['region','region-star','local','local-star','line','pair','central','buy','buy-n1','buy-near','heavy-only','buy-small'].map(k=>[k,labels[k]]),drawLoss);
  option('loss-choices','loss-size','Robot size',counts,drawLoss);
  option('loss-choices','service','Service lost',[['torque','Powered torque'],['commands','New commands']],drawLoss);
  byId('trial').onchange=e=>{setDefaultSignal(e.target.value); loadTrial(e.target.value);};
  byId('a').onclick=()=>setAxis('a'); byId('b').onclick=()=>setAxis('b');
  byId('signals').onchange=draw;
  byId('scale').onclick=()=>{magnify=!magnify;setPressed('scale',magnify);showMotion(at());};
  byId('cursor').oninput=e=>seek(Number(e.target.value));
  byId('play').onclick=play;
  byId('prev').onclick=()=>{pause();selectSample(index-1);};
  byId('next').onclick=()=>{pause();selectSample(index+1);};
  byId('speed').onchange=()=>{if(animation!==null){pause();play();}};
  byId('full').onclick=()=>setZoom(false);byId('close').onclick=()=>setZoom(true);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)pause();});
  document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>openView(b.dataset.view));
  let width=0;
  new ResizeObserver(entries=>{
    const next=entries[0].contentRect.width;
    if(next>0&&next!==width){width=next;draw();}
  }).observe(byId('graphs'));
}
function setDefaultSignal(name) {
  if(view==='motion')byId('signals').value=name.includes('disturbance')||name.includes('low_eta')?'response':'motion';
}
function openView(tab, name) {
  pause();view=tab;
  const isBench=tab==='motion'||tab==='power';
  for(const k of ['bench','cost','loss','scope'])byId(k==='bench'?k:k+'-panel').hidden=k!==(isBench?'bench':view);
  document.querySelectorAll('nav button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.view===view)));
  if(!isBench){
    if(view==='cost')drawCost();
    if(view==='loss')drawLoss();
    return;
  }
  zoom=false;setPressed('full',true);setPressed('close',false);
  axis='a';setPressed('a',true);setPressed('b',false);
  const motion=view==='motion';
  const cases=motion?pairs:supplyInfo;
  if(!Object.hasOwn(cases,name)) name=motion?'g12_free':'passive';
  txt('trial-label',motion?'Motion test':'Disconnect test');
  choice('trial',Object.entries(cases).map(([k,v])=>[k,v[0]]),name);
  const options=motion?[['motion','Motion & torque'],['drive','Electrical drive'],['response','Error & speed'],['energy','Energy']]:
    [['rail','Rail & permission'],['winding','Winding currents'],['storage','Stored energy']];
  choice('signals',options,options[0][0]);
  setDefaultSignal(name);loadTrial(name);
}

function route() {
  const [tab,key]=location.hash.slice(1).split('/');
  openView(['motion','power','cost','loss','scope'].includes(tab)?tab:'motion',key);
}
function fail(msg) {
  byId('error').hidden=false;
  txt('error','Replay unavailable. '+msg);
}
window.addEventListener('error',e=>fail(e.message));
try {
  assert(lab.version===1,'Unexpected dataset');
  for(const [k,cases] of Object.entries({motion:pairs,power:supplyInfo})){
    const equal=Object.keys(cases).sort().join(',')===Object.keys(lab[k]).sort().join(',');
    assert(equal,'Missing '+k+' test');
    for(const v of Object.values(cases))assert(Object.hasOwn(cases,v[3]),'Missing comparison');
  }
  txt('identity','Simulation inputs '+lab.revision.slice(0,7)+' · '+Object.keys(pairs).length+' motion tests · '+Object.keys(supplyInfo).length+' supply tests');
  controls();route();
  window.addEventListener('hashchange',route);
} catch(e) {fail(e.message);throw e;}
