// Mirror the standalone planner's nominal motoring calculation. Test all catalog examples against Python.
function estimate(m,d){
 if(!m.phase||!m.Nm_A)return {};
 const w=d.rad_s*d.ratio,I=d.Nm/(m.Nm_A*d.ratio*d.efficiency);
 const r={peak_phase_A:I,shaft_rpm:w*30/Math.PI,joint_W:d.Nm*d.rad_s,shaft_W:w*m.Nm_A*I};
 if(m.pairs)r.electrical_Hz=m.pairs*w/(2*Math.PI);
 if(m.R_mohm!=null){
   const R=m.R_mohm/1000;
   r.winding_W=1.5*R*I*I;
   if(m.pairs&&m.L_uH!=null)r.ideal_dc_V=Math.sqrt(3)*Math.hypot(R*I+2*w*m.Nm_A/3,m.L_uH*1e-6*m.pairs*w*I)
 }
 return r
}
const motorNames=Object.entries(D.motors).map(([key,r])=>[key,`${r.raw.maker} · ${r.raw.model} (${key})`]);
const jobNames=Object.entries(D.tasks).map(([k,t])=>[k,t.name]);
const dutyFields=[['Nm','Joint torque · N·m',.00001,1e5],['rad_s','Speed · rad/s',0,1e5],['ratio','Gear ratio · motor turns per output turn',.01,1e4],['efficiency','Efficiency · fraction',.001,1],['bus_V','Available supply · V',.01,1e4]];
const pointNames={leg:'High joint torque',hold:'Stationary hold',speed:'Faster motion',sag:'Weak supply',wheel:'Wheel',arm:'Geared arm',direct:'Direct drive',own:'Custom comparison'};
const extraSignals={zero:'Independent confirmation of zero load',veto:'Independent electrical stop and manual restart check',clock:'Checked time, age and error bounds',support:'Separate support after a shutdown'};
const activity={land:'land',carry:'finger',touch:'finger',balance:'wheel',track:'time',speed:'drive',spring:'arm',moment:'arm',effort:'drive'};
function planner(sub){
 const requested=sub==='custom'?'custom':item(D.motors,sub,'M83');
 el('main',`${heading('Read-only planner','What would my motor need?','Choose a motor and a job. See the required measurements first. Then change the gear ratio, torque or supply to find obvious electrical conflicts.')}
 <div class="panel">
 <div class="formrow">${pick('motor','Motor or custom entry',[['custom','Enter my own motor…'],...motorNames],requested)}
 ${pick('job','Requested behavior',jobNames,requested==='BW'?'balance':requested.startsWith('N20')?'touch':'land','narrow')}
 </div>
 ${motorForm()}
 <div id="motorSummary" aria-live="polite" class="space"></div>
 </div>
 <div class="block splitL">
 <div class="panel">
 ${segmentTitle('01 · Required observations','What can the drive actually sense?','Check the signals you have. “Independent” means a different failure path. Reading the same sensor twice does not count.')}
 <div class="space" id="needs"></div>
 <div id="missing" class="space" aria-live="polite"></div>
 </div>
 <div class="panel dark" id="division"></div>
 </div>
 <div class="air" id="estimateBlock">
 ${section('How hard must the motor work?','A calculation for steady forward motion. It cannot approve a motor, power stage, supply or cooling system. Changing the job above does not change this separate operating point.')}
 <div class="split">
 <div class="panel controlset">
 ${pick('example','Load example',pointNames,'leg')}
 <div class="inputs">${dutyFields.map(([key,n,min,max])=>`<label ${key==='ratio'?'style="grid-column:1/-1"':''}>${n}<input id="compare_${key}" type="number" inputmode="decimal" min="${min}" max="${max}" required step="any"></label>`).join('')}</div>
 <p class="caption">The ratio describes motor turns per turn of the joint. For 12:1 enter 12. For 90% enter 0.90.</p>
 </div>
 <div id="nominal" class="panel" aria-live="polite"></div></div></div>
 <div class="air grid2">
 <div class="panel"><div id="intake"></div>${refs(['INTAKE','Motor tests'],['QUIET','False stillness'],['MIRROR','Mechanical identification'])}</div>
 <div class="panel">${segmentTitle('Bring your own motor','Try the standalone planner','It reads catalog information or your own description without connecting to a device. Run from the project directory.')}
 <pre class="space" id="recipe"></pre><p class="note space">The sample format keeps phase and terminal ratings separate. Incomplete specifications remain visible. The planner cannot infer insulation, cooling, physical motion limits or a safe test current.</p>
 ${refs(['BUILDER','Motor guide'],['../../reve/examples/unfamiliar.json','Example input'],['../../reve/reference/motors.psv','Full catalog'])}</div></div>
 <div class="panel block"><details><summary>Compare the 22 catalog entries</summary><div id="allMotors"></div></details></div>
 ${refs(['MOTORS','Sources and boundaries'],['MOTOR-SCREEN','Electrical screening'],['builder-points.csv','154 points'],['builder-jobs.csv','198 job checks'])}`);
 const preset=()=>{
   const a=D.points.find(t=>t.case===value('example')&&t.key==='M83');
   if(a)for(const [k]of dutyFields)$('compare_'+k).value=a[k];
   compute();
 };
 function compute(){
   const custom=value('motor')==='custom',model=custom?customMotor():D.motors[value('motor')].model,d={};
   if(!model){el('nominal',box('Review the motor inputs.','No demand calculation is available until every supplied value is valid.',true));return}
   const valid=dutyFields.every(([key])=>{
     const control=$('compare_'+key);
     d[key]=control.valueAsNumber;
     return control.validity.valid&&Number.isFinite(d[key])
   });
   if(!valid){
     el('nominal',box('Review the input fields.','Use finite values, positive torque and supply, nonnegative speed, 0.01–10,000 motor turns per output turn and an efficiency from 0.001 to 1.',true));return
   }
   if(custom)text('myCommand',`python3 -Bm reve.controller.review --custom motor.json --task ${value('job')} --point ${dutyFields.map(([k])=>String(d[k])).join(' ')} --json`);
   const z=estimate(model,d);
   if(!z.peak_phase_A){
     el('nominal',`${segmentTitle('Calculation withheld','The current convention is incomplete','This estimate needs an unambiguous torque constant and a peak phase current convention. A stall rating, RMS current or motor speed constant on its own does not meet that test.')}
     <p class="note">This comparison uses ${custom?'no confirmed torque conversion':e(D.motors[value('motor')].raw.terminals||'unresolved')+' data'}. Use the job and interface checks above.</p>${refs(['MOTORS','Source conventions'],['MAGNETICS','Measured counterexamples'])}`);return
   }
   const warnings=[];
   if(!model.peak_3s_A)warnings.push('There is no verified three-second phase rating to compare with the calculated current.');
   if(model.peak_3s_A&&z.peak_phase_A>model.peak_3s_A)warnings.push('The calculated current is above the listed three-second peak.');
   if(z.ideal_dc_V>d.bus_V)warnings.push('Even ideal switching cannot supply this motion at the selected voltage.');
   if(z.shaft_rpm>model.rated_rpm&&model.rated_rpm)warnings.push('This exceeds the rated speed point. Check the independent speed limit.');
   if(!z.ideal_dc_V)warnings.push('Missing winding information prevents a voltage comparison.');
   el('nominal',`<div class="between"><h3>Ideal motor demand</h3>${tag(warnings.length?'Conflict or gap':'Calculation only',warnings.length?'bad':'')}</div>
    ${metrics([['Phase peak',fmt(z.peak_phase_A,'A',2),'For requested effort'],['Shaft speed',fmt(z.shaft_rpm,'rpm',0),'At the motor'],['Voltage floor',fmt(z.ideal_dc_V,'V',2),'Ideal bridge']])}
    ${z.ideal_dc_V?`<div id="demandPlot"></div>`:''}
    <div class="space">${box(warnings.length?'Review this load.':'No obvious conflict in these terms.',warnings.length?warnings.join(' '):'This calculation omits sag, switching limits, heat rise and gearbox strength. Keep the operating point unapproved.',warnings.length>0)}</div>
    <div class="space">${table(['Power or frequency','Required'],[
     ['Mechanical output',f(z.joint_W,2)+' W'],['Mechanical at shaft',f(z.shaft_W,2)+' W'],
     ['Modeled copper heat at listed resistance',z.winding_W==null?'Unknown':f(z.winding_W,2)+' W'],
     ['Electrical rotation',z.electrical_Hz==null?'Unknown':f(z.electrical_Hz,1)+' Hz']
    ])}</div>
    <details><summary>What the estimate leaves out</summary>
    <p class="note">Peak current is torque divided by the gear ratio, assumed efficiency and torque per ampere. Phase heating uses 1.5 times resistance times squared current. The voltage floor combines the motor’s generated voltage with resistance and inductance. The trace changes only the gear ratio.</p>
    <p class="note">The simplified model ignores magnetic saturation, gearbox reversal, friction, voltage reserve, field weakening, driver loss, short pulses and cooling. A real zero-speed hold can heat one phase more than the others. The three-second peak does not authorize a hold.</p>
    </details>`);
   if(z.ideal_dc_V){
     const low=Math.max(.01,d.ratio*.35),high=Math.min(10000,d.ratio*1.7);
     const points=[...new Set([...Array.from({length:81},(_,i)=>low+(high-low)*i/80),d.ratio])].sort((x,y)=>x-y);
     const rows=points.map(ratio=>[ratio,estimate(model,{...d,ratio}).ideal_dc_V]);
     plot('demandPlot',[{name:'Voltage required',rows,wash:true}],{unit:'V',xt:'×',xTitle:'Gear ratio',yTitle:'Voltage by gear ratio',cursor:d.ratio,height:161,guides:[{v:d.bus_V,desc:`${f(d.bus_V,2)} V available`}]})
   }
 }
 function load(){
   const key=value('motor'),job=value('job'),custom=key==='custom',drive=value('kind');
   $('personal').hidden=!custom;
   const v=custom?{port:D.personal[drive].port}:D.motors[key],raw=v.raw;
   const info=custom?{...D.personal[drive].jobs[job],issues:[]}:D.jobs.find(r=>r.key===key&&r.task===job),task=D.tasks[job];
   const roles=[...info.requires,...(info.requires.includes('normal')?['zero']:[]),'veto','clock',...(task.supported_load?['support']:[])];
   el('motorSummary',custom?`<div class="between rule"><h2>Unverified motor</h2>${tag(v.port)}</div>`:`<div class="between rule"><h2>${e(v.name)}</h2><div class="tags">${tag(v.port)}${tag(v.scope,'warn')}</div></div>
    <p class="note space">${e(D.ports[v.model.drive])} ${e(v.model.note)}</p>
    <details class="space"><summary>Inspect the supplier data and conventions</summary>
    ${table(['Catalog field','Source value'],[
     ['Supply',raw.volts||'Unspecified'],['Torque constant',raw.Nm_A?raw.Nm_A+' N·m/A':'Unspecified'],
     ['Resistance',raw.R_mohm?raw.R_mohm+' mΩ':'Unknown'],['Inductance',raw.L_uH?raw.L_uH+' µH':'Unknown'],
     ['Where it applies',raw.terminals],['Pole pairs',raw.pairs||'Unknown'],['Current convention',raw.amps||'Unknown'],
     ['Continuous / cooled / peak or stall, A',[raw.cont_A,raw.fan_A,raw.peak_A].map(x=>x||'—').join(' / ')],
     ['Temperature information',raw.thermal],['Speed',raw.speed],['Sensors',raw.feedback],['Mass',raw.mass_g?raw.mass_g+' g':'Unknown']
    ].map(r=>r.map(e)))}
    <p class="note">${doc('MOTORS','Check the original source list')} before using any quoted number. This is an indexed engineering catalog.</p></details>`);
   const labels={...D.sensors,...extraSignals};
   el('needs',`<div class="choices" id="signals">${roles.map(k=>checkBox('sense_'+k,labels[k],k==='shaft')).join('')}</div>
   <div class="btnrow"><button id="allInputs">Compare with all present</button><button id="removeInputs">Clear signals</button></div>`);
   function missing(){
     const empty=roles.filter(k=>!$('sense_'+k).checked);
     const n=empty.length;
     const gaps=info.issues;
     el('missing',`${box(n?`${n} requirements left to check.`:'All proposed inputs selected.',n?`Start with ${e(labels[empty[0]].toLowerCase())}.`:'Verify mounting, signal age, polarity and independence. A selected input is a proposal, never a commissioning result.',!!n)}
      ${gaps.length?`<ul class="space note">${gaps.map(s=>`<li>${e(s)}</li>`).join('')}</ul>`:''}`)
   }
   for(const elm of all('input',$('signals')))elm.onchange=missing;
   const fill=on=>{for(const x of all('input',$('signals')))x.checked=on;missing()};
   $('allInputs').onclick=()=>fill(true);$('removeInputs').onclick=()=>fill(false);missing();
   el('division',`<div class="kicker">02 · Job contract</div><h3 class="space">${e(task.physical)}</h3>
    ${[['Local controller',info.local],['Robot computer',task.host],['If the link goes quiet',D.losses[info.loss]]].map(([k,s])=>`<hr class="hr"><h4>${k}</h4><p class="note">${e(s)}</p>`).join('')}
    <div class="space">${tool('trials/'+activity[job],'See an example')}</div>${refs([task.evidence,'Job evidence'],['TRACE','Design rationale'])}`);
   el('intake',`${segmentTitle('Commissioning','What setup can infer',v.plain?
      `In ${v.plain} ordinary simulated setups of this motor, ${v.drafts} produced candidate calibration records. In ${v.paired} deliberately shared faults, ${v.wrong} incorrect records passed the same comparison.`:
      'This model did not go through the combined motor identification test. It has no commissioning result.')}
     <p class="note">The study estimates winding resistance, inductance, magnetic direction and torque scale under controlled assumptions. A shared timing or polarity error can fool repeated tests. Use an independent physical reference before relying on a result.</p>
     <p class="note">One motor moved 2.84° during an invalid stillness test. A sample immediately before a pulse does not guarantee the shaft will stay still.</p>`);
   text('recipe',custom?`python3 -Bm reve.controller.review --custom motor.json --task ${job}`:`python3 -Bm reve.controller.review --motor ${key} --task ${job}\n\npython3 -Bm reve.controller.review --custom reve/examples/unfamiliar.json --task ${job} --json`);
   el('allMotors',table(['Motor','Interface','Has scale¹','Setup drafts','Switched cases²'],Object.entries(D.motors).map(([z,u])=>[
    `<button data-motor="${e(z)}">${e(u.name)}</button>`,e(u.port),u.candidate_scale?'Yes':'No',
    u.plain?`${u.drafts}/${u.plain}`:'—',u.motion?`${u.met}/${u.motion}`:'—'
   ]),{cls:'bigtable',mark:(_,i)=>Object.keys(D.motors)[i]===key})+note('¹ Enough information for the phase calculation. ² Cases meeting the timing-resolution motion screen. A dash means no compatible test. These results cover separate tasks.'));
   for(const x of all('[data-motor]',$('allMotors')))x.onclick=()=>{$('motor').value=x.dataset.motor;load();$('motor').focus();window.scrollTo(0,0)};
   compute()
 }
 listen('motor job kind',load);
 listen('motorLabel agreePhase '+customFields.map(([k])=>'own_'+k).join(' '),compute);$('example').oninput=preset;
 for(const [k]of dutyFields)$('compare_'+k).oninput=()=>{$('example').value='own';compute()};
 preset();load()
}
const customFields=[
 ['pairs','Magnet pairs',1,1000,1],
 ['Nm_A','Torque per peak phase amp · N·m/A',1e-8,1e4,'any'],
 ['R_mohm','Phase resistance · mΩ',1e-6,1e9,'any'],
 ['L_uH','Phase inductance · µH',1e-6,1e9,'any'],
 ['peak_3s_A','Three-second phase peak · A',1e-6,1e5,'any'],
 ['rated_rpm','Rated shaft speed · rpm',1e-6,1e7,'any']
];
function motorForm(){
 return `<div id="personal" class="personal space" hidden>
 <div class="inputs">
 <label>My motor’s name<input type="text" id="motorLabel" maxlength="100" autocomplete="off" placeholder="Unidentified motor"></label>
 ${pick('kind','Output type',{three:'Three-phase synchronous',brushed:'Brushed DC',stepper:'Bipolar stepper',network:'Servo with built-in drive'},'three')}
 </div>
 <div id="customWind" class="space">
 ${checkBox('agreePhase','I have per-phase data and the torque constant uses peak phase current.')}
 <p class="note">Leave this unchecked for line-to-line readings, root mean square (RMS) current or unknown conventions. Keep missing values blank. Enter a three-second rating only if the manufacturer specifies that duration.</p>
 <div class="inputs space">${customFields.map(([k,label,min,max,step])=>
    `<label>${label}<input type="number" id="own_${k}" placeholder="Unknown" min="${min}" max="${max}" step="${step}" inputmode="decimal"></label>`).join('')}
 </div></div>
 <div id="myResult" class="space" aria-live="polite"></div>
 <details class="space"><summary>Use these inputs with the offline planner</summary>
 <p class="note">Save the first block as <b>motor.json</b>. Run the second from the project folder. It includes the separate load example when valid. The signal checklist is for discussion and does not carry over. This page sends no data. Changing pages clears your entries.</p>
 <pre id="myJson"></pre><pre id="myCommand"></pre></details>
 </div>`
}
function customMotor(){
 const drive=value('kind'),phase=drive==='three'&&$('agreePhase').checked;
 const m={name:value('motorLabel').trim()||'Unidentified motor',drive,phase};
 const problems=[];
 if(m.name.length>100||/[\p{C}\p{Zl}\p{Zp}]|[^\S ]/u.test(m.name))problems.push('Use a short printable name.');
 $('customWind').hidden=drive!=='three';
 for(const [key,label,min,max] of customFields){
    const input=$('own_'+key);
    input.disabled=drive!=='three'||(!phase&&!['pairs','rated_rpm'].includes(key));
    if(input.disabled)continue;
    if(input.validity.badInput || !input.validity.valid)problems.push(`${label} must be ${key==='pairs'?'a whole number ':''}between ${min} and ${max}.`);
    else if(input.value!=='')m[key]=input.valueAsNumber;
 }
 const warnings=D.personal[drive].jobs[value('job')].warnings;
 const gaps=Object.entries(warnings).filter(([k])=>!(k==='winding'&&m.Nm_A&&m.R_mohm&&m.L_uH&&m.pairs)&&!(k==='rating'&&m.peak_3s_A)).map(([,s])=>e(s));
 el('myResult',problems.length?box('Check these fields.',problems.map(e).join(' '),true):
   note('User input only. '+e(D.ports[drive]))+(gaps.length?`<ul class="note">${gaps.map(x=>`<li>${x}</li>`).join('')}</ul>`:''));
 text('myJson',problems.length?'Review the highlighted inputs first.':JSON.stringify(m,null,2));
 text('myCommand',problems.length?'':`python3 -Bm reve.controller.review --custom motor.json --task ${value('job')} --json`);
 return problems.length?null:m
}
