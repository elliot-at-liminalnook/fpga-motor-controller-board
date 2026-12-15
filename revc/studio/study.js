// A local replay of recorded states. Changing a selection loads another tested case.
const data=JSON.parse(get('recordings').textContent);
const sections={
    motion:{
        nav:'Lift',title:'Where should the controllers go?',
        intro:'This arm reaches 40 cm and carries four finger drives. Move the electronics from the shoulder to the motors and watch how the added weight changes the same lift and return.',
        name:'Two driven joints',
        scope:'Two emulated motor processors run the current loops every 50 microseconds. A modeled host corrects position every 0.5 ms. The 24 cm and 16 cm links have flexible gears. The 26.1 V source can absorb returned energy. Net energy covers both drives, including phase cables, over the entire motion. It excludes upstream wiring and cooling. The dashed height is the planned motion. Peak hand error includes horizontal and vertical displacement. The winding current follows the previous update.',
        refs:[['ROUTED-ARM','Moving mass and energy'],['FLEX-ARM','Mechanism'],['SHAFT-WORD','Position checks'],['ARM-WITNESS','Processor execution']],
        table:'routed-arm-results'
    },
    impact:{
        nav:'Contact',title:'How hard does the hand hit?',
        intro:'A barrier stops the rising hand. Its height is hidden from the controller. Compare a fast reach with a slower search, then delay the contact signal or make it read zero.',
        name:'Approach from below',
        scope:'The host checks force every 0.5 ms in 0.05 N steps up to 50 N. At 2 N it requests a 3 mm retreat from the last delivered joint readings. The wall resists 25 N per millimetre of compression, 100 N in the stiff case and 2.5 N in the soft case. Damping adds force as the hand moves in. The solid line shows the highest wall force during each saved 50 microsecond frame. The arm position is at the end of the frame. The force channel sees only the dashed sample. The optional backup checks 4 ms of encoder progress. These forces do not establish safe contact.',
        refs:[['APPROACH','40 contact trials'],['PROGRESS','96 backup trials'],['ROUTED-ARM','Arm configuration'],['CONTACT-STOP','Earlier rigid arm']],
        table:'approach-results'
    },
    joint:{
        nav:'Joint torque',title:'Can the joint follow a changing request?',
        intro:'The motor pushes against a test stand. The dashed line shows the requested change from a steady load, repeated 50 times a second. Compare a processor with a field-programmable gate array (FPGA).',
        scope:'Each plot aligns and averages four cycles of simulated load torque on the first motor. The two controllers switch at 60 kHz and update current at 20 kHz. A simulated outer task sends a new request every half millisecond. Torque at the stand comes from the mechanical model. Amplitude compares the size of the 50 Hz response with the request. Negative phase means the response is late. Mean offset shows how far the average torque misses the steady load. Scores use all four cycles before averaging. This fixture uses different gearing and voltage from the moving arm.',
        refs:[['SHORTLIST','Compare the finalists'],['DYNO','How the joint test works'],['EFFORT','Mechanical resonance'],['AUTHORITY','Limits on force feedback']],
        table:'shortlist-force'
    },
    permission:{
        nav:'Command check',title:'Why would a good move trigger a stop?',
        intro:'The arm changes its request twice per millisecond. The independent monitor expects a gradual change over that same time. Try the ordinary lift, then compare jumps of three and four steps.',
        scope:'This comparison uses the reported request, before the current in the motor changes. One reporting step represents about 6.10 mA at the shoulder and 3.05 mA at the elbow. The fitted ramp can start and end anywhere within ±9,830 steps and change by up to 2,400 steps in a millisecond. It shows what the existing torque monitor could accept in a single interval. It does not predict the time of shutdown.',
        refs:[['COMMAND-FIT','Decoder and limits'],['REACTION','The network delay'],['REQUEST-REPORT','Request format'],['ARM-WITNESS','Arm protection']],
        table:'command-fit-cases'
    },
    loss:{
        nav:'Power loss',title:'How far does the hand move after shutdown?',
        intro:'Both motors lose drive together. Each joint has two brakes on separate shafts. Follow the hand after the cut, then move the cutoff through the full stroke below.',
        name:'Two independent brake paths',
        scope:'The supply stays at 26.1 V and absorbs passive current after the drives switch off. Energy rejection needs a separate test. The arm here uses the earlier cable inventory. Each hand displacement is the greatest straight-line distance from its position at the cut. The plotted height is vertical only. A stationary brake shaft can leave a joint oscillating. No result establishes unpowered holding.',
        refs:[['ARM-LOSS','Electrical shutdown'],['CUT-SCAN','Timing comparison'],['REJECTION','Supply disconnection'],['LOAD-PATH','Shaft loads']],
        table:'arm-loss-results'
    },
    speed:{
        nav:'Forced motion',title:'Can a stopped drive still return power?',
        intro:'An external fixture forces a 12-to-1 shoulder to turn. Watch the current when the motor spins too fast for the available voltage. Negative input power flows back into the supply.',
        name:'Shoulder under external motion',
        scope:'The fixture imposes speed even when the motor resists. The estimate uses the requested current, 8.8 µH winding inductance and 84% of available voltage. Early stop latches after four consecutive updates exceed that range. Red marks a return of energy or speed above the estimate. The ideal supply accepts all returned power. The test omits battery impedance, mechanical support and hardware delays beyond the modeled interfaces.',
        refs:[['SPEED-LIMIT','All 161 trials'],['HOT-PATH','Hot switches'],['ISLAND','Disconnected supply']],
        table:'speed-limit-results'
    },
    layout:{
        nav:'Installed cost',title:'What does the whole installation cost?',
        intro:'These estimates cover 24 motor drives and their electrical installation. Pick a location to compare the wiring, the weight carried by one arm and the cost of separating power feeds.',
        scope:'The example uses eight motors of each of three sizes. Estimates include drive electronics, wiring, cooling and shared electrical equipment. They exclude the price of motors, mechanical brakes and backup gearing. Partial robot mass adds reference cells, host, actuators, sensors and brakes but leaves out structure, backup gears and parts of the battery. Steady demand uses 1,791 W of joint output. Prices are planning estimates.',
        refs:[['INSTALLED-CHOICE','Buy or build'],['ROUTED-ARM','Cable inventory'],['ROBOT-BILL','Costs and exclusions'],['FULL-OUTPUT','Current constraints'],['CONTAINMENT','Shared failures']],
        table:'routed-arm-inventory'
    }
};
let page,clip,points,times,scene,tracks=[],current=0,playing=false,request=0,origin=0;
let sweepPlot,cutMode='both',cutIndex=714,locationKey='region',factor=1;
function eventTime(r){
    if(page==='loss')return r.cut_ms;
    if(page==='impact')return r.contact<0?-1:frameTime(r.contact);
    if(page==='speed')return r.first_clip<0?-1:frameTime(r.first_clip);
    return r.H_stop<0?20:frameTime(r.H_stop);
}
function makeTracks(){
    const parent=get('tracks'),r=clip.result;
    erase(parent);tracks=[];
    const trace=(label,key)=>[label,points.map(typeof key==='string' ? p=>p[key] : key)];
    const chart=(unit,first,second=null,more={})=>{
        const options={event:eventTime(r),last:tracks.length===2,pick:seek,...more};
        tracks.push(new Track(parent,times,second?[first,second]:[first],unit,options));
    };
    if(page==='speed'){
        chart('rad/s',trace('Joint','speed'),trace('Estimate',p=>steadyLimit(r,p)),{stairs:[1]});
        chart('A',trace('Winding','i'),trace('Request','ask'),{stairs:[1]});
        chart('W',trace('Drive input','source'),null,{dp:0});
    }else{
        chart('mm',trace('Height','z'),trace(page==='impact'?'Target':'Plan',p=>p.planZ??p.goal),{stairs:page==='impact'?[1]:[]});
        if(page==='impact')
            chart('N',trace('Frame peak','force'),trace('Sensor','seen'),{stairs:[1]});
        else if(page==='loss')
            chart('J',trace('Brake work',p=>p.bh+p.be),null,{dp:3});
        else
            chart('W',trace('Drive input','power'),null,{dp:0});
        chart('A',trace('Shoulder','hi'),trace('Request','hq'),{stairs:[1]});
    }
}
function findings(){
    const r=clip.result;
    let title,reason,values;
    const recordFile=get('links').lastElementChild;
    recordFile.href='../../revc/evidence/'+(r.reason?'progress-results':sections[page].table)+'.csv';
    if(page==='motion'){
        const fixed=r.layout!=='local',fast=r.rise_ms===68;
        title=r.H_stop>=0?'The shoulder shuts off mid-lift':fast?'The position check has no spare margin':
            fixed?(r.layout==='region'?'The shorter motor leads reduce losses':'The cabinet adds cable resistance'):
            'The shoulder carries another 761 g';
        reason=r.H_stop>=0?'The heavier arm exceeded the allowed difference between motor and joint angles. The elbow kept turning. The hand ended well short of its horizontal target, so the full error is larger than the height error.':
            fast?'The motor and joint readings differ by exactly the 2,548-count allowance at their worst. More gear play can trigger a stop. This short move cannot establish a continuous rating.':
            fixed?'Both stationary arrangements move the same mass. Keeping the cards near the shoulder cuts the 279 ms cycle from 8.95 to 7.90 J. The controller on each motor uses 14.38 J.':
            'The layout saves about 150 g across the 24 drives, yet it shifts mass out onto the arm. The shoulder request reaches its limit for 25 ms. The faster trial trips the drive.';
        values=[['Energy per cycle',num(r.net_J,2)+' J'],['Peak hand error',num(r.tip_peak_mm,2)+' mm'],
            ['Moving mass',num(r.moving_kg,2)+' kg'],['Peak shoulder phase',num(r.H_peak_A,1)+' A']];
    }else if(page==='impact'){
        const missed=r.contact<0, dead=r.contact>=0 && r.latch<0;
        title=missed?'The shorter reach misses the barrier':dead?'The hand keeps pushing':
            r.reported_N>=50?'The sensor reaches its limit':r.H_stop>=0?'The shoulder trips after contact':
            'The contact signal changes the target';
        reason=missed?'The shorter move ends around 25.7 mm. Its low force at a 24 mm wall does not transfer to an unknown contact point.':
            dead?'The sensor reports zero while the simulated hand pushes against the wall. Both transmissions remain within their angle checks. A separate indication of a jam is needed.':
            r.reported_N>=50?'The sensor cannot show the full peak. Even when the signal triggers a retreat, speed and stored energy keep the hand moving.':
            clip.id==='sweep_24'?'Halving the simulation step changed peak force by less than 0.04 N but removed the shoulder trip. Keep this borderline event open.':
            'Across five hidden barriers the 0.12 m/s search peaked at 8.28 to 9.34 N. Stiffer contact, delay and a missing reading can increase the force sharply.';
        if(r.reason){
            if(!r.check_motion){
                title='The force sensor reads zero';
                reason='With no progress check the host keeps commanding motion. Compare the slow search using the same broken sensor with an encoder backup.';
            }else if(missed){
                title=r.latch<0?'The arm moves freely':'A false alarm interrupts free motion';
                reason='There is no obstacle in reach. The controller assumes an empty hand while the arm carries another 750 g. Any retreat here would be a false alarm.';
            }else{
                title=r.reason==='motion'?'The encoders notice lost progress':'The backup misses this contact';
                reason='With the force input stuck at zero the host checks how far the arm moved over 4 ms. A retreat requires progress at or below '+r.percent+'% of the plan while the requested motion is large enough. '+
                    (r.reason==='motion'?'The decision came '+num(r.lag_ms,2)+' ms after contact.':'This case did not meet both conditions.')+
                    (r.H_stop>=0?' The shoulder also shut down.':'');
            }
        }
        values=[['Peak force',num(r.force_N,2)+' N'],['Highest reading',num(r.reported_N,2)+' N'],
            r.reason?['Response delay',missed?'No contact':r.latch<0?'No alarm':num(r.lag_ms,2)+' ms']:
            ['Approach speed',missed?'Miss':num(r.arrival_m_s,3)+' m/s'],['Final 5 ms mean',num(r.late_N,2)+' N']];
    }else if(page==='loss'){
        const running=r.peak_after_ms>=r.window_ms-.05;
        title=running?'Motion continues at the end of the test':r.separated?'The backup must take the entire load':
            clip.id==='base_top'?'Even a stationary command can lose height':'The hand moves after both drives stop';
        reason=running?'The 120 ms observation ends while the arm is still moving. Use the recorded distance only as a lower bound for this model.':
            clip.id==='light_broken'?'Reducing the integration step gave 40.31, 38.55 and 40.37 mm. The powered starting state changed enough to fail the 1 mm comparison.':
            'The faster backup reduced peak hand travel in these lowering tests. With both main shafts separated it increased peak elbow movement in the timing scan. Check the whole arm before choosing a brake.';
        values=[['Hand displacement',num(r.hand_motion_mm,2)+' mm'],['Time after cut',num(r.peak_after_ms,2)+' ms'],
            ['Shoulder travel',num(r.H_motion_deg,2)+'°'],['Elbow travel',num(r.arm_motion_deg,2)+'°']];
    }else{
        title=r.amp!==0?'The slower joint retains voltage for torque':
            r.first_stop<0?'A zero request produces braking current':
            r.speed===30?'The motor generates with switching off':
            r.stale_frames?'An old supply reading increases current':'Early shutdown cuts the braking current';
        reason=r.amp!==0?'The short 60 A request stayed within the voltage available at this speed. It says little about continuous heat or a simultaneous demand at another joint.':
            r.speed===30?'Current can travel through the passive paths after shutdown. The supply still needs a way to absorb this energy.':
            r.at_step?'Dropping from 37.8 to 26.1 V at speed raises phase current before the drive can stop. The case with a 1 ms reporting delay reaches 49.00 A.':
            'The estimated limit is 19.78 rad/s at zero current. At 24 rad/s, the original control returns about 786 W at the end. The early stop ends that flow here.';
        values=[['Peak phase current',num(r.max_phase_A,2)+' A'],['Final mean input',num(r.last_source_W,1)+' W'],
            ['Final mean current',num(r.last_q_A,2)+' A'],[r.at_step?'Returned after drop':'Energy returned',num(r.return_J,2)+' J']];
    }
    say('point',title);say('reason',reason);
    get('figures').innerHTML=values.map(([label,value])=>`<div><dt>${label}</dt><dd>${value}</dd></div>`).join('');
}
function table(caption,headers,rows){
    return `<table><caption>${caption}</caption><thead><tr>${headers.map(v=>`<th scope="col">${v}</th>`).join('')}</tr></thead><tbody>${rows.map(row=>
        '<tr>'+row.map((v,i)=>i?`<td>${v}</td>`:`<th scope="row">${v}</th>`).join('')+'</tr>').join('')}</tbody></table>`;
}
function details(p){
    if(!get('trace-more').open)return;
    const pair=(label,rows)=>table(label,['Signal','Value'],rows);
    const en=flag=>flag?'Enabled':'Off';
    let html;
    if(page==='speed'){
        html=pair('External fixture',[
            ['Supply',num(p.volts,2)+' V'],['Speed',num(p.speed,2)+' rad/s'],
            ['Voltage-limited speed',num(steadyLimit(clip.result,p),2)+' rad/s'],['Drive at frame start',en(p.on)]])+
            pair('Electrical response',[
            ['Request',num(p.ask,2)+' A'],['Torque-producing current',num(p.i,2)+' A'],
            ['Highest phase magnitude',num(p.peak,2)+' A'],['Source input',num(p.source,2)+' W']]);
    }else{
        const angle=x=>num(x*180/Math.PI,3)+'°',a=x=>num(x,2)+' A';
        html=table('Joint signals',['Signal','Shoulder','Elbow'],[
            ['At frame start',en(p.onh),en(p.one)],['Joint angle',angle(p.h),angle(p.e)],
            ['Next request',a(p.hq),a(p.eq)],['Torque-producing current',a(p.hi),a(p.ei)],
            ['Peak phase',a(p.ph),a(p.pe)],['Brake work',num(p.bh,4)+' J',num(p.be,4)+' J']])+
            pair('Arm response',[
            ['Hand height',num(p.z,3)+' mm'],['Local target',num(p.goal,3)+' mm'],
            ...(p.planX===null?[]:[['Planned height',num(p.planZ,3)+' mm'],
            ['Path error',num(Math.hypot(p.planX-hand(p).u,p.planZ-p.z),3)+' mm']]),
            ['Wall peak in 50 µs',num(p.force,2)+' N'],['Sensor reading',num(p.seen,2)+' N'],
            ['Combined input',num(p.power,2)+' W'],['Time',stamp(p.ms)]]);
    }
    get('measure').innerHTML=html;
}

function paint(index){
    current=clamp(index,0,points.length-1);
    const p=points[current],r=clip.result;
    get('time').value=String(current);
    const time=stamp(p.ms);
    say('timestamp',time);
    get('time').setAttribute('aria-valuetext',time);
    get('prev').disabled=current===0;
    get('next').disabled=current===points.length-1;
    let status='Both drives on',warn=false;
    if(page==='speed'){
        if(!p.on){status='Drive off';warn=true;}
        else if(p.speed>steadyLimit(r,p)){status='Above estimate';warn=true;}
        else status='Drive on';
        drawSpeed(p);
    }else{
        if(!(p.onh && p.one)){
            warn=true;
            status=!p.onh && !p.one?'Both drives off':!p.onh?'Shoulder off':'Elbow off';
        }else if(page==='impact' && r.latch>=0 && p.ms>=frameTime(r.latch)-.0001)
            status='Retreat requested';
        else if(p.force>0){warn=true;status='Contact';}
        drawArm(p);
    }
    const stopFrame=page==='speed'?r.first_stop:r.H_stop;
    if(stopFrame>=0 && Math.abs(p.ms-frameTime(stopFrame))<.00001 &&
            (page==='speed'?p.on:p.onh)){
        status='Stop requested';warn=true;
    }
    say('state',status);
    get('state').classList.toggle('warn',warn);
    for(const tr of tracks)tr.render(current);
    details(p);
}
function pause(){
    playing=false;
    cancelAnimationFrame(request);
    say('play-label','Play');
    get('play').setAttribute('aria-label',current===points?.length-1?'Replay recording':'Play recording');
}
function seek(index){
    pause();paint(index);
    say('announcement',get('timestamp').textContent+' · '+get('state').textContent);
}
function tick(t){
    if(!playing)return;
    const ms=(t-origin)/30;
    paint(closest(times,ms));
    if(ms>=times.at(-1))pause();
    else request=requestAnimationFrame(tick);
}
function play(){
    if(playing){pause();return;}
    if(current===points.length-1)paint(0);
    origin=performance.now()-times[current]*30;
    playing=true;
    say('play-label','Pause');
    get('play').setAttribute('aria-label','Pause recording');
    request=requestAnimationFrame(tick);
}
function events(){
    const parent=get('moments'),r=clip.result;
    erase(parent);
    function jump(label,ms){
        if(!Number.isFinite(ms)||ms<0)return;
        const j=closest(times,ms);
        const b=button(parent,label,()=>seek(j));
        b.title='Jump to '+stamp(times[j]);
    }
    jump('Start',0);
    let initial;
    if(page==='motion'){
        jump('Lift starts',20);
        jump('Top target',20+r.rise_ms);
        if(r.H_stop>=0)jump('Stop command',frameTime(r.H_stop));
        initial=r.H_stop>=0?times.at(-1):20+r.rise_ms*.71;
    }else if(page==='impact'){
        if(r.contact>=0)jump('Contact',frameTime(r.contact));
        if(r.latch>=0)jump(r.reason==='motion'?'Motion alarm':'Detection',frameTime(r.latch));
        if(r.peak>=0)jump('Peak force',frameTime(r.peak));
        if(r.H_stop>=0)jump('Stop command',frameTime(r.H_stop));
        initial=r.peak>=0?frameTime(r.peak):times.at(-1);
    }else if(page==='loss'){
        jump('Power cut',r.cut_ms+.05);
        jump('Largest motion',r.cut_ms+r.peak_after_ms);
        initial=r.cut_ms+r.peak_after_ms;
    }else{
        if(r.at_step>0)jump('Supply drop',frameTime(r.at_step));
        if(r.first_clip>=0)jump('First clip',frameTime(r.first_clip));
        if(r.first_stop>=0)jump('Stop command',frameTime(r.first_stop));
        initial=times.at(-1);
    }
    if(page!=='loss'){
        const k=page==='speed'?r.first_stop:r.H_stop;
        if(k>=0){
            const off=points.find(p=>p.ms>=frameTime(k)-.00001 && !(page==='speed'?p.on:p.onh));
            if(off)jump('First off sample',off.ms);
        }
    }
    jump('End',times.at(-1));
    return closest(times,initial);
}
function loadClip(id){
    pause();
    clip=data.groups[page].find(e=>e.id===id)||data.groups[page][0];
    get('trial').value=clip.id;
    const keys=page==='speed'?data.speed:data.arm;
    points=clip.points.map(row=>Object.fromEntries(keys.map((key,j)=>[key,row[j]])));
    times=points.map(p=>p.ms);
    get('time').max=String(points.length-1);
    const tag={motion:clip.result.H_stop<0?'Lift starts':'Stop command',impact:'Contact',loss:'Power cut',speed:'First clip'}[page];
    const trigger=eventTime(clip.result);
    get('scene-labels').innerHTML=page==='speed'?badge('Estimated speed limit',true):
        badge('Hand height')+badge(page==='impact'?'Target':'Plan',true)+(page==='loss'?'<span><i class="key alt"></i>Pose at cut</span>':'');
    if(trigger>=0)get('scene-labels').innerHTML+=`<span class="accented">${tag} · ${stamp(trigger)}</span>`;
    get('trace-more').open=false;
    erase(get('measure'));
    const start=events();
    findings();makeTracks();scenery();seek(start);
}
const situations=[
    ['both','All brakes'],['late','11 ms delay'],['failed','Main brakes fail'],
    ['severed','Main shafts break'],['severed_late','Break + delay'],
    ['spare_failed','Backups fail'],['slow','Slow brakes']
];
function cutWindow(){return Number(get('cut-window').value);}
function cutReadings(){return (cutWindow()===300?data.extended:data.sweep)[cutMode];}
function updateCut(value){
    cutIndex=clamp(value,0,1067);
    get('cut').value=String(cutIndex);
    const stampText=stamp(12.05+.25*cutIndex);
    get('cut').setAttribute('aria-valuetext',stampText);
    say('cut-label','Cut at '+stampText);
    sweepPlot.render(cutIndex);
    const [a,b]=cutReadings().map(series=>series[cutIndex]);
    const worst=cutReadings().map(values=>Math.max(...values));
    const diff=Math.abs(Math.round(a*10000)-Math.round(b*10000))/10000;
    const effect=diff<.01?'The modeled difference is below 0.01 mm.':
        `The alternate backup shows ${num(diff,2)} mm ${a>b?'less':'more'} travel in this window.`;
    const [base,alt]=(cutWindow()===300?data.extendedEnd:data.atEnd)[cutMode].map(flags=>flags[cutIndex]==='1');
    const label=base&&alt?'Both designs reach':base?'The original reaches':'The alternate reaches';
    const warning=base||alt?label+' maximum recorded travel at the last sample. The hand could move farther. ':'';
    const extra=data.extended[cutMode].map((series,i)=>series[cutIndex]-data.sweep[cutMode][i][cutIndex]);
    const longer=Math.max(...extra)<.01?'':' At this cut, continuing to 300 ms adds '+num(extra[0],2)+' mm for the original and '+num(extra[1],2)+' mm for the alternate.';
    say('cut-note',warning+effect+longer+` Across all 1,068 cuts, the largest distances within ${cutWindow()} ms are ${num(worst[0],2)} mm for the original and ${num(worst[1],2)} mm for the alternate.`+
        (cutMode==='severed'?' The alternate increases peak elbow travel from 5.44° to 6.70°.':''));
}
function loadSweep(key){
    cutMode=key;
    mark(get('failures'),key);
    const parent=get('envelope');
    erase(parent);
    const [a,b]=cutReadings();
    const t=a.map((_,i)=>12.05+.25*i);
    get('cut').max=String(a.length-1);
    sweepPlot=new Track(parent,t,[['Original · 10 to 1',a],['Alternate · 20 to 1',b]],'mm',
        {last:true,dp:2,pick:updateCut});
    updateCut(cutIndex);
}
function selectWorst(){
    const [a,b]=cutReadings();
    const envelope=a.map((x,i)=>Math.max(x,b[i]));
    updateCut(envelope.indexOf(Math.max(...envelope)));
}
const slots=[
    ['central-mcu','Cabinet'],['region','Nearby'],['region-star','Separate feeds'],['local','On motors']
];
function topology(){
    const svg=get('topology');
    const {width:w,height:h}=svg.getBoundingClientRect();
    if(!w || !h)return;
    const nearby=locationKey.startsWith('region'),local=locationKey==='local';
    const star=locationKey==='region-star';
    const x=[.1*w,.5*w,.89*w];
    const size=w<360?11:13;
    let g='';
    for(const [i,label] of ['Cabinet','Shoulder','Elbow'].entries())
        g+=txt(x[i],17,label,'muted',size,'middle');
    // Split the common feed before either controller. Three motor
    // leads start only after their controller. Locations are schematic.
    const fork=x[1]-54;
    const common=local || (nearby && !star);
    if(common){
        g+=lineSvg(x[0],81.5,fork,81.5,'accent',2.5);
        g+=lineSvg(fork,59,fork,104,'accent',2.5);
        g+=circle(fork,81.5,3.5,'accent');
    }
    g+=rect(x[0]-14,41,28,81,'metal',5);
    if(nearby || local)g+=txt(x[0],85,'DC','deep',size,'middle');
    for(const [i,y] of [[1,59],[2,104]]){
        g+=circle(x[i],y,15,'steel')+circle(x[i],y,11,'surface');
        g+=txt(x[i],y+4,'M','deep',12,'middle');
        const cx=local?x[i]-35:nearby?x[1]-35:x[0];
        if(nearby || local)g+=lineSvg(common?fork:x[0]+14,y,cx-9,y,'accent',2.5);
        for(const offset of [-4,0,4])
            g+=lineSvg(cx+9,y+offset,x[i]-14,y+offset,'purple',offset===0?2:1.2);
        g+=rect(cx-9,y-12,18,24,'accent',3);
        g+=rect(cx-4,y-6,8,12,'on',1);
    }
    setSvg(svg,w,h,'Two representative motor connections with controllers '+slots.find(e=>e[0]===locationKey)[1],g);
}
function compare(){
    const hardware=data.hardware;
    const items=slots.map(([key,label])=>{
        const shortKey=key==='region-star'?'region':key;
        const record=data.groups.motion.find(v=>v.id===shortKey+'_normal').result;
        return {...hardware.find(k=>k.layout===key),label,net_J:record.net_J};
    });
    const r=items.find(v=>v.layout===locationKey);
    const explanation={
        'region':'Keep a card per motor near the shoulder. A shared feeder reduces cable mass, but a fault can disable more than one drive.',
        'region-star':'Separate feeders help contain a cable fault. A shared battery or gateway can still disable both supports.',
        'central-mcu':'Longer motor leads cost energy and weight. This arrangement has the most voltage margin in the cable stress test.',
        'local':'Short motor leads save total installed mass. They move more electronics onto this arm and increase the energy of the lift.'
    }[locationKey];
    const bars=(head,col,format)=>{
        const high=Math.max(...items.map(k=>k[col]));
        return `<section><h3>${head}</h3>${items.map(k=>`<div class="placement ${k===r?'selected':''}">
        <span class="place">${k.label}</span>
        <div class="bar"><div style="width:${100*k[col]/high}%"></div></div>
        <span class="num">${format(k[col])}</span></div>`).join('')}</section>`;
    };
    get('cost').innerHTML=`<div class="overview">
        <div><svg id="topology" role="img" class="diagram"></svg>
          <div class="series">${badge('Supply')}　<span class="secondary">≡ Motor leads</span>　▣ Drive　M Motor</div>
        </div><div><h2>${money(r.drive_USD)} for 24 drives</h2><p class="note">${explanation}</p>
          <div class="stack"><strong>${num(r.move_W/1000,3)} kW steady input</strong>
          <span>${num(r.subtotal_kg,2)} kg partial robot</span></div>
        </div></div>
        <div class="compare">
          ${bars('Electrical installation','drive_USD',money)}
          ${bars('Installed drive mass','drive_kg',v=>num(v,2)+' kg')}
          ${bars('Moving mass on one arm','moving_kg',v=>num(v,2)+' kg')}
          ${bars('Energy per lift and return','net_J',v=>num(v,2)+' J')}
        </div>
        <p class="method">The nearby and separate-feed options use the same motion recording. Changing the upstream wiring does not change the imposed 26.1 V at the drives.</p>`;
    topology();
    showPrice();
}
function connection(){
    const r=data.contacts.find(v=>v.layout===locationKey && v.contact_factor===factor);
    const margin=1.305-r.extreme_V;
    const extra=r.resized!=='fits'?'No wire selection in the search met the screen.':
        r.extra_g>0?`Restoring the stress margin adds about ${num(r.extra_g,0)} g and $${num(r.extra_USD,2)} of wire.`:
        'This case needs no extra wire for the stress margin.';
    const outcome=margin<0?'over':'under';
    get('wire-evidence').innerHTML=table('Worst supply drop',['Current assumption','Drop','Margin'],[
        ['Simultaneous maxima',num(r.extreme_V,4)+' V',delta(margin*1000,2)+' mV'],
        ['Limited branches',num(r.cap_V,4)+' V',delta((1.305-r.cap_V)*1000,2)+' mV']]);
    say('impact-text',`The simultaneous maximum is ${num(Math.abs(margin)*1000,2)} mV ${outcome} the assumed limit. ${extra} Limiting individual paths depends on independent enforcement. Measuring net battery current alone can hide power returning from other drives.`);
}
function layout(key){
    locationKey=key;mark(get('hardware'),key);
    compare();
    get('wiring').innerHTML=`<h2>How much resistance can the connectors add?</h2>
        <p class="blurb">The wiring study allocates 5% of 26.1 V to cable and contact loss. The stress case assumes every drive demands its maximum. The comparison caps each supply path at 142.5 A or its own demand, whichever is lower.</p>
        <div class="stack"><label for="connection">Terminal resistance</label><select id="connection"></select></div>
        <div id="wire-evidence"></div><p class="note" id="impact-text"></p>`;
    const selector=get('connection');
    for(const r of data.contacts.filter(v=>v.layout===key)){
        const d=100*(r.contact_factor-1);
        selector.add(new Option(d===0?'As estimated':delta(d,Math.abs(d-2.5)<.01?1:0)+'%',String(r.contact_factor)));
    }
    selector.value=String(factor);
    selector.onchange=()=>{factor=Number(selector.value);connection();};
    connection();
}

function route(key,id){
    pause();
    page=Object.hasOwn(sections,key)?key:'motion';
    const info=sections[page];
    mark(get('pages'),page);
    say('title',info.title);say('intro',info.intro);say('boundaries',info.scope);
    get('links').innerHTML=info.refs.map(([file,title])=>`<a href="index.html#${file.toLowerCase()}">${title}</a>`).join('')+
        `<a href="../../revc/evidence/${info.table}.csv">Recorded results</a>`;
    get('installation').hidden=page!=='layout';
    get('sweep').hidden=page!=='loss';
    get('replay').hidden=['layout','permission','joint'].includes(page);
    get('response').hidden=page!=='joint';
    get('permission').hidden=page!=='permission';
    if(page==='permission'){loadPermission(id);return;}
    if(page==='joint'){loadJoint(id);return;}
    if(page==='layout'){
        layout(slots.some(v=>v[0]===id)?id:locationKey);
        say('announcement',info.title);
        return;
    }
    if(page==='loss')loadSweep(cutMode);
    const selector=get('trial');
    erase(selector);
    say('viewname',info.name);
    for(const item of data.groups[page])selector.add(new Option(item.name,item.id));
    loadClip(id);
}
function go(key,id=''){
    route(key,id);
    const path=page+'/'+(page==='layout'?locationKey:page==='permission'?example.id:page==='joint'?joint.id:clip.id);
    history.replaceState(null,'','#'+path);
}
function resize(){
    if(page==='permission'){drawPermission(fitAt);return;}
    if(page==='joint'){jointPlots.forEach(p=>p.resize());return;}
    if(page==='layout'){topology();return;}
    scenery();
    for(const track of tracks)track.resize();
    if(page==='loss')sweepPlot.resize();
    paint(current);
}
function report(message){
    get('error').hidden=false;
    say('error','Could not display this case. '+String(message));
}
function start(){
    configureBudget();
    configurePermission();
    configureJoint();
    choose(get('pages'),Object.entries(sections).map(([k,v])=>[k,v.nav]),go);
    choose(get('hardware'),slots,id=>go('layout',id));
    choose(get('failures'),situations,loadSweep);
    get('trial').onchange=e=>go(page,e.target.value);
    get('cut').oninput=e=>updateCut(Number(e.target.value));
    get('cut-window').onchange=()=>loadSweep(cutMode);
    get('worst').onclick=selectWorst;
    get('play').onclick=play;
    get('time').oninput=e=>seek(Number(e.target.value));
    get('next').onclick=()=>seek(current+1);
    get('prev').onclick=()=>seek(current-1);
    get('trace-more').ontoggle=()=>{if(!get('replay').hidden)details(points[current]);};
    window.addEventListener('resize',resize);
    window.addEventListener('beforeprint',resize);
    window.addEventListener('afterprint',resize);
    matchMedia('(prefers-color-scheme: dark)').addEventListener('change',resize);
    document.addEventListener('visibilitychange',()=>{if(document.hidden)pause();});
    const fromUrl=()=>route(...location.hash.slice(1).split('/'));
    window.addEventListener('hashchange',fromUrl);
    fromUrl();
    say('identity','Simulation inputs '+data.revision+' · '+Object.values(data.groups).flat().length+' recordings');
}
window.addEventListener('error',e=>report(e.message));
try{start();}catch(error){report(error.message);}
