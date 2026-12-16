// The selectors choose a precomputed counterfactual, never a rescaled trace.
const starters = {
  level:"level_search",lift:"lift54_50_40", cycle:"cycle", rapid:"firm13_trimmed", probe:"raw259", wave:"arm_clamp_-1_1"
};
const liftConditions=[
  ["50_40","4 N · μ 0.50"],["50_45","4.5 N · μ 0.50"],["55_40","4 N · μ 0.55"],["50_50","5 N · μ 0.50"]
];
const deviceOptions=[["54","54"],["4","4"]];
const chips=[["arm","ARM program"],["fpga","FPGA logic"]];
const waveModes=[
  ["clamp","Revision C · locked"],["direct","8:1 finger + pad sensor"],
  ["light","Lighter moving tip"],["learning","Learn repeated motion"],["calibrated","Learn + recalibrate"]
];
const carriageModes=[
  ["locked","Fixed fingers"],["stationary","Unstable position hold"],["search","Active balance · marked"],
  ["live","Track texture"],["blind_flow","Frozen tracking"],["copper","Track + wound motor"]
];
const carriageText={
  locked:"After a guide releases the object, both fingers stay the same height. The weight pulls harder against one face.",
  stationary:"Extra force compensation and an accumulating position correction excite a rocking motion even with the slide target at zero.",
  search:"Two markings on the object reveal its tilt. A small motor moves the fingers in opposite directions.",
  live:"Use a light scan for starting tilt, then two surface trackers. This adds guide friction, coarser travel counts and one frame of delay.",
  blind_flow:"Freeze both optical positions while fresh messages and slide counts continue. The monitor misses this fault.",
  copper:"Keep the tracking errors, delay and friction. Substitute a model of a lower-cost wound motor."
};
const probeModes=[
  ["raw259","9 · Coarse position alone"],["fused259","9 · Original approach"],["original_interval9","9 · Allow half a count"],
  ["same_time9","9 · Smooth approach"],["interval9","9 · Both changes"],
  ["fused251","1 · Original arm stop"],["same_time1","1 · Smooth approach"],
  ["same_time0","0 · Normal visit"],["blank0","0 · Bad pressure word"],
  ["zero0","0 · Check the pressure word"],["both_unchecked0","0 · Both sensors zero"],
  ["both0","0 · Also check a strain gauge"],["sign0","0 · Both signs reversed"],
  ["scale0","0 · Both gains halved"],["checked_scale0","0 · Check abrupt gain loss"],
  ["checked_one0","0 · Lose one channel"],["checked_early0","0 · Frozen before touch"],
  ["checked_already_half0","0 · Half gain before touch"],["checked_fading0","0 · Slow gain loss"],
  ["checked_joint0","0 · Two drifting readings"],
  ["travel_fading0","0 · Compare spring travel"],["travel_paired0","0 · Hide whole counts"],
  ["coil_paired0","0 · Add electrical motion check"],["excess0","0 · Extra terminal voltage"]
];
const probeText={
  raw259:"One arm rocks between two encoder readings. The tip spends more than half the final hold in the air.",
  fused259:"The servo switches between adjacent joint readings. Inspect the final hold against the sensor estimate.",
  original_interval9:"Keep the joint angle estimate still while it remains consistent with each measured count.",
  same_time9:"Smooth acceleration over 80 ms instead of 20 ms. The reach still lasts 290 ms.",
  interval9:"Combine the longer acceleration ramp with half-count position bounds while the arm holds still.",
  fused251:"This arm vetoes the original sharp motion. It never reaches the block.",
  same_time1:"Keep the same stop rules and distribute acceleration over more of the reach.",
  same_time0:"A 19 mm compliant suspension carries the tiny probe tip. Try changing what the sensors report.",
  blank0:"After combining both optical signals, substitute zero at the controller input. Use the older approach.",
  zero0:"Substitute zero after combining both signals. A second reader compares them with separate copies.",
  both_unchecked0:"Set both optical channels to zero while they continue to publish samples. Disable the extra checks.",
  both0:"Both channels report zero. Compare against the slower independent strain gauge.",
  sign0:"Reverse both readings before they branch. The duplicate reader sees the same wrong sign.",
  scale0:"Both sensors suddenly read half. The gauge check has a dead band larger than the requested touch.",
  checked_scale0:"Add a veto on implausible changes in force, repeated numbers and a moving estimate of the surface.",
  checked_one0:"Keep publishing new samples but take one optical channel to zero.",
  checked_early0:"Both optical readings freeze at zero while the tip is still in the air.",
  checked_already_half0:"Change the gain before force builds. The first estimate of the surface may already be wrong.",
  checked_fading0:"Reduce the sensitivity of both force readings over 20 ms. Watch how the carriage moves.",
  checked_joint0:"Hide lost force sensitivity with a coordinated error in the position reading. This is a constructed fault.",
  travel_fading0:"Compare what the gauge says against how far the spring has moved. Both pressure readers lose half their sensitivity.",
  travel_paired0:"Mask the slow gain loss by losing whole travel counts. The travel check misses the rising pressure.",
  coil_paired0:"The same two errors occur. This time a second observer estimates carriage motion from voltage and current.",
  excess0:"Add 5 V at the coil after the controller issues its command. A separate cutoff must contain the fault."
};
function control(id,title,entries,value,on,wide=false) {
  const label=document.createElement("label");
  label.textContent=title;
  if(wide)label.className="wide";
  const el=document.createElement("select");
  el.id=id;
  label.append(el);
  $("selection").append(label);
  select(id,entries,value,on);
}

function controls() {
  const o=packet.origin;
  const previous=document.activeElement?.id;
  $("selection").replaceChildren();
  if(group==="lift"){
    const [version,friction,grip]=packet.name.split("_");
    const condition=friction+"_"+grip;
    const choose=(device,setting)=>{
      const name=device+"_"+setting;
      choosePacket((o.logic && packets.has("rtl"+name)?"rtl":"lift")+name);
    };
    control("device","Case",deviceOptions,o.device,v=>choose(v,condition));
    control("condition","Grip & friction",liftConditions,condition,v=>choose(o.device,v));
    if(packets.has("rtl"+o.device+"_"+condition)){
      control("engine","Current control",chips,o.logic?"fpga":"arm",v=>
        choosePacket((v==="fpga"?"rtl":"lift")+o.device+"_"+condition));
    }
  }else if(group==="level"){
    control("carriage","Case 34 · 360 g · 4.5 N",carriageModes,o.setting,v=>choosePacket("level_"+v),true);
  }else if(group==="rapid"){
    const choice=packet.name.split("_")[0].replace(/[0-9]/g,"");
    control("load","Grip", [["light","1 gf"],["firm","4 N"],["strong","10.5 N"]],choice,
      v=>choosePacket(v+o.device+"_"+o.setting));
    control("material","Contact",[[13,"10 N/mm · 13"],[3,"2 N/mm · 3"]],o.device,
      v=>choosePacket(choice+v+"_"+o.setting));
    control("drive","Drive",[["main","Main only"],["tracking","Add trim coil"],["trimmed","Model driver errors"]],o.setting,
      v=>choosePacket(choice+o.device+"_"+v));
  }else if(group==="wave"){
    const cpu=o.logic?"fpga":"arm";
    const set=(chip,stage)=>choosePacket(chip+"_"+stage+"_"+(stage==="clamp"?-1:o.display||6)+"_1");
    control("waveMode","Mechanism & feedback",waveModes,o.setting,v=>set(cpu,v));
    control("engine","Current control",chips,cpu,v=>set(v,o.setting));
  }else if(group==="probe"){
    control("probeMode","Arm & test",probeModes,packet.name,v=>choosePacket(v),true);
  }
  $("selection").hidden=!$("selection").children.length;
  if(previous && $(previous)?.parentElement?.parentElement===$("selection"))$(previous).focus({preventScroll:true});
}

function forceView(view) {
  prefs.view[group]=view;
  const pair=!!data.other;
  const causal=view==="change";
  let want=causal?data.change:data.requested;
  let truth=causal?paired(data.caused,data.caused_right):pair?paired(data.delivered,data.other):data.delivered;
  let indicated=causal?paired(data.observed,data.observed_right):pair?paired(data.sensed,data.read_right):data.sensed;
  let decimals=group==="probe"?4:causal || view==="error" || (group==="rapid" && packet.origin.level<1)?3:2;
  const error=view==="error";
  const subtract=v=>error?v.map((f,i)=>f-want[i]):v;
  band=data.low?[subtract(data.low),subtract(data.high)]:null;
  truth=subtract(truth);
  indicated=subtract(indicated);
  seriesA=[
    series("requested",error?"Target error":"Requested","want","dash",decimals,error?new Float64Array(packet.n):want),
    series("sensed",error?"Estimated error":"Estimated","seen","dot",decimals,indicated),
    series("delivered",error?"True error":"Delivered","true","",decimals,truth)
  ];
  legend("traceLegend",seriesA);
  show("methodExtra",causal?
    "Change only subtracts a second run identical until the added one gram-force request. It shows how much that one command caused. The controller cannot see this difference in real life.":
    (error?"Error is force minus the external request. A positive error means the finger pushes harder than requested. ":
    "Requested is the external goal. Estimated is the instrument’s estimate of the force. Delivered is the physical model’s reaction force. ")+
    (pair?"The finger average can hide opposite errors. Choose each finger separately.":band?
      "The faint band spans minimum to maximum contact force within a single frame.":"A locked shaft gives a torque equivalent. The moving finger measures contact in a separate model."));
  if(seriesB.length){grid();at(t);}
}
// Match the clock, device, command and sensing units before overlaying
// recordings. The comparison never rescales or shifts one trial.
function comparison(){
  const o=packet.origin;
  const add=(name,base,against,what,text)=>{
    const second=packets.get(name);
    check(second && second.n===packet.n && second.tick===packet.tick,
        "Comparison needs the same clock");
    if(what!=="height")check(second.channels.requested.words===packet.channels.requested.words,
        "Comparison needs the same request");
    return {second,base,against,what,text};
  };
  if(group==="level"){
    const active=o.setting==="search";
    const alternative=active?"locked":o.setting==="blind_flow"?"live":"search";
    return add("level_"+alternative,"Selected",active?"Fixed":alternative==="live"?"Intact":"Marked","error",
      "Compare the left finger’s error on the same freely turning block. The fixed fingers still control pressure.");
  }
  if(group==="lift" && o.level!==5){
    const drive=o.logic?"rtl":"lift";
    const suffix=o.level===4.5?"50_40":"50_45";
    const level=o.level===4.5?"4 N":"4.5 N";
    return add(drive+o.device+"_"+suffix,"Selected",level,"height",
      "Compare block height at "+fmt(o.level,1)+" N and "+level+". "+
      (o.mu===.5?"Both use μ 0.50.":"Friction also changes from μ 0.55 to 0.50."));
  }
  if(group==="rapid"){
    const plain=o.setting==="main";
    return add(packet.name.split("_")[0]+(plain?"_trimmed":"_main"),"Selected",
      plain?"Trim drive":"Main only","error",
      "Tracking error on the same device and surface, with exactly the same changes in pressure.");
  }
  if(group==="wave"){
    const clamp=o.setting==="clamp";
    const cpu=o.logic?"fpga":"arm";
    return add(cpu+(clamp?"_calibrated_6_1":"_clamp_-1_1"),"Selected",
      clamp?"Calibrated":"Locked","error",
      "Tracking error for the same held request. The locked shaft gives torque divided by 35 mm. The moving finger gives contact force.");
  }
  if(group==="probe"){
    const match={travel_paired0:"coil_paired0",coil_paired0:"travel_paired0",travel_fading0:"checked_fading0",checked_fading0:"travel_fading0"};
    const ref=match[packet.name] || (o.device===9?(packet.name==="interval9"?"raw259":"interval9"):
              o.device===1?(packet.name==="same_time1"?"fused251":"same_time1"):
              packet.name==="same_time0"?"checked_scale0":"same_time0");
    const label=probeModes.find(q=>q[0]===ref)[1].split(" · ")[1];
    return add(ref,"Selected","Paired run","delivered",
      "Contact force from the same arm with the same scheduled request. Paired run — "+label.toLowerCase()+".");
  }
  return null;
}
function pairedChart(){
  const {second,base,against,what,text}=comparison();
  const field=what==="height"?"height":"delivered";
  const values=decode(second.channels[field],second.n);
  const s=what==="error"?3:field==="height"?2:4;
  const calc=arr=>what==="error"?arr.map((v,i)=>v-data.requested[i]):arr;
  html("twinNote",clean(text)+" "+sectionLink("#replay/"+second.name,"Inspect the other run"));
  return [series(field,base,"true","",s,calc(data[field])),
          series(field,against,"navy","dash",s,calc(values))];
}
function secondView(key) {
  prefs.second[group]=key;
  const extra={
    height:[["arm","Hand","navy","dash",2],["height","Object","true","",2]],
    tilt:[["tilt","Face","true","",3],...(data.optic?[["optic","Estimate","seen","dot",3]]:[])],
    rotation:[["rotation","Body turn","true","",3]],
    slide:[["slide","Slide","navy","",3]],current:[["current","Slide drive","navy","",2]],
    slip:[["slip","Slip","seen","",3]],
    motor:[["motor",data.other?"Left motor":"Motor","navy","",3]],
    travel:[["travel",data.other?"Left drive":"Drive","navy","",3]],
    coil:[["coil","Coil","navy","",3]],
    shoulder:[["shoulder","Request","navy","",3]],
    joint:[["joint","Shoulder","navy","",0]],
    housing:[["housing","Wrist","navy","",2]],
    gap:[["gap","Signed gap","navy","",2]],
    bend:[["bend","Bend","navy","",2]],
    raw:[["raw","Reading","navy","",4]],
    range:[["low","Low","navy","dash",4],["high","High","true","",4]]
  };
  $("twinNote").hidden=key!=="twin";
  seriesB=key==="twin"?pairedChart():extra[key].map(row=>series(...row));
  legend("secondLegend",seriesB);grid();at(t);
}
function choices() {
  const allowed=[["absolute","Force"],["error","Error"]];
  if(data.change)allowed.push(["change","Change only"]);
  const view=prefs.view[group] || "absolute";
  buttons("views",allowed,view,forceView);
  $("sideLabel").hidden=!data.other;
  $("side").value=prefs.side;
  $("side").onchange=()=>{prefs.side=$("side").value;forceView(prefs.view[group]);};
  const secondaries=data.arm?[["tilt","Face tilt"],["rotation","Turn since release"],["slide","Slide position"],["current","Slide current"],["height","Lift"],["slip","Relative slide"],["travel","Motor travel"],["motor","Current"]]:
    group==="probe"?[["gap","Tip to surface"],["housing","Wrist height"],["bend","Spring"],["shoulder","Shoulder drive"],
              ["coil","Coil current"],["joint","Encoder"],["raw","Optical signal"],["range","Within frame"]]:
      [["motor","Current"],["coil","Trim drive"],["travel","Travel"],["range","Within frame"]];
  const avail=secondaries.filter(([k])=>(k==="range"?data.low:data[k]) && !(k==="coil" && packet.origin.setting==="main"));
  const pair=comparison();
  if(pair){
    const label=pair.what==="height"?"Compare lifts":pair.what==="error"?"Compare errors":"Compare forces";
    avail.splice(["wave","rapid"].includes(group)?0:1,0,["twin",label]);
  }
  const sel=avail.some(([k])=>prefs.second[group]===k)?prefs.second[group]:avail[0][0];
  select("second",avail,sel,secondView);
  forceView(view);secondView(sel);
}

function story(title,caption,result,detail,notes,link) {
  show("expTitle",title);show("expHint",caption);
  show("outcome",result);show("finding",detail);
  show("method",notes);
  $("traceNote").href=link+".md";
  const o=packet.origin;
  html("record",jump("../../../revc/force/evidence/"+o.source+".csv","Evidence row "+o.row)+
    " · "+clean(o.source)+(o.offset?" · Excerpt starts "+fmt(o.offset*packet.tick,2)+" ms into the run":"")+
    ". File hash begins "+clean(o.sha.slice(0,12))+".");
}
function describe() {
  const m=packet.markers,o=packet.origin;
  const last=packet.n-1;
  const cpu=o.logic?
   "Verilator clocks the FPGA current calculation. The host handles sensing, mechanics, higher-level control and checks.":
   "The processor version uses C current-control code. The host calculates mechanics and the higher-level force loop.";
  const full=(focus)=>["full","Full run",0,last,focus];
  const around=(key,label,point,start,end)=>[key,label,point-start,point+end,point];
  let initial="full";
  if(group==="lift"){
    const len=m.loadedEnd-m.loaded;
    events=[[m.moving,"Lift starts"],[m.loaded,"+1 gf"],[m.loadedEnd,"−1 gf"]];
    slices=[["full","Full lift",0,last,m.loaded+Math.round(.62*len)],
      ["rise","Take weight",0,m.loaded,m.moving+Math.round(.6*(m.loaded-m.moving))],
      ["loaded","Small step",m.loaded-1400,last,m.loaded+Math.round(.8*len)],
      around("up","Rise edge",m.loaded,80,500),around("down","Fall edge",m.loadedEnd,80,500)];
    const a=o.held?(o.full?"It carries the object and meets both force limits.":"It carries the object but misses the force limit."):"The lift fails the transport check.";
    const recommendation=!o.held?" Try 4.5 N or raise friction to 0.55.":o.full?" Check case 4 at the same grip.":" Compare the individual fingers with their average.";
    const result="The added 1 gf caused "+fmt(o.left,3)+" gf on the left and "+fmt(o.right,3)+" on the right.";
    story(o.held?(o.full?"The grip works in this case":"The two fingers disagree"):"A precise adjustment, a failed lift",
      "Try the same 360 g block with a different grip or surface. Watch the hand and block heights as it rises.",
      a,result+" The largest individual force error in the three windows is "+fmt(o.absolute,3)+" gf."+recommendation,
      "Time starts 20 ms before the lift. The shaded intervals score the last 45 ms before, during and after a 1 gf step. Each finger must stay within 0.25 gf of the external target there. At "+fmt(o.level,1)+" N each the motion adds "+fmt(o.extra,0)+" ms. The friction value is the static coefficient. "+cpu,
      o.logic?"CLOCK":"TAKE_WEIGHT");
  }else if(group==="level"){
    const locked=o.setting==="locked";
    events=[[m.free,"Guide opens"],[m.loaded,"+1 gf"],[m.loadedEnd,"−1 gf"]];
    if(!locked)events.push([m.unlock,"Slide on"]);
    if(m.frozen)events.push([m.frozen,"Freeze"]);
    if(m.cut)events.push([m.cut,"Stop"]);
    slices=[full(m.worst),["balance","Balance",m.free-300,m.loaded,m.free+2900],
      ["loaded","Small step",m.loaded-1400,last,m.worst],around("worst","Worst error",m.worst,330,280)];
    if(m.cut)slices.push(around("cut","Stop",m.cut,500,400));
    initial=o.setting==="stationary"?"balance":"loaded";
    story(locked?"When the block is free to rock":"Adjust the height of each finger",
      carriageText[o.setting],o.full?"Both fingers passed on this object.":
      !o.held?"The object failed the transport check.":o.stop?"An interlock stopped the slide.":
      o.step?"The change worked. Absolute force missed.":"The force change missed the target.",
      "Worst finger error "+fmt(o.absolute,3)+" gf in the shaded windows. The 1 gf change caused "+
        fmt(o.left,3)+" gf left and "+fmt(o.right,3)+" gf right. Maximum slip "+fmt(o.slip/1000,3)+" mm.",
      "Case 34. Grip 4.5 N per finger, friction 0.50. The guide opens 1 mm above the table. Face tilt includes the initial lean. The turn trace starts at zero. A slide changes the height difference by twice its travel. Both fingers must stay within 0.25 gf in each shaded window. "+cpu,
      locked?"FREE_LIFT":"LEVEL");
  }else if(group==="cycle"){
    events=[[m.touch,"Touch"],[m.before,"+¼ gf"],[m.loaded,"+1 gf"],[m.after,"+¼ gf"],[m.free,"Free"]];
    slices=[full(m.loaded+1000),around("touch","Contact",m.touch,400,2600),
      ...[["before","Gentle"],["loaded","Loaded"],["after","Gentle again"]].map(([k,label])=>
          [k,label,m[k]-1000,m[k+"End"]+1500,Math.floor((m[k]+m[k+"End"])/2)]),
      around("open","Release",m.free,2600,850)];
    const response=o.pulse.find(v=>v.place==="loaded");
    story("From a light touch to a 4 N squeeze",
      "Scrub through one complete pickup. Zoom into the tiny changes on either side of the lift.",
      "This pair passed all three step tests.",
      "The first contact reached "+fmt(o.first,2)+" gf. Under load, the step caused "+fmt(response.left_gf,3)+" and "+
        fmt(response.right_gf,3)+" gf. Both fingers let go.",
      "A guide prevents rotation. The block can move sideways and vertically. The controller limits centring corrections at light touch. This easier grip uses different inputs from the 48 tilted-contact trials. Each step has its own comparison run with that step omitted. The plot shows the full sequence.","HOIST");
  }else if(group==="rapid"){
    events=[[m.worst,"Largest deviation"]];
    slices=[full(m.worst),["first","First 50 ms",0,1000,425],
      around("worst","Worst change",m.worst,265,265),["last","Last 50 ms",last-1000,last,last-400]];
    const problem=!o.inside?"Travel exceeds the 8 mm allowance.":o.usable?
      "This device met its motion and force checks.":"This device missed a force or motion check.";
    const drive=o.setting==="main"?"The main motor works alone.":o.setting==="trimmed"?
      "The detailed model includes a finite voltage step, a delay, cable losses and winding drift. Light touch uses fixed correction.":
      "The extra coil adjusts the correction gain. This case omits detailed output-driver errors.";
    story("A small second motor for quick corrections",
      "Change the drive while keeping the finger and command sequence fixed. The softer surface needs more travel.",
      problem,"Root mean square (RMS) error is "+fmt(o.rms,3)+" gf. The worst instantaneous error is "+
        fmt(o.peak,3)+" gf. The drive needs "+fmt(o.travel,2)+" mm. "+drive,
      "One finger presses a stationary surface. The command varies by up to "+fmt(o.step,o.step<1?2:0)+
      " gf around "+(o.level<1?"1 gf":fmt(o.level,1)+" N")+". The irregular ramps last 1–12 ms. RMS gives extra weight to large errors. "+
      (o.level<1?"We test against 0.10 gf RMS and 0.50 gf peak.":"We test against 0.25 gf RMS and 1 gf peak.")+
      " Changing the contact also changes the simulated device. A 10.5 N scenario exceeds the nominal load of the small beam. It tests an alternative model.","BALANCE");
  }else if(group==="wave"){
    const locked=o.setting==="clamp";
    events=[[m.late,"Scoring starts"]];
    slices=[full(m.late+100),["first","First period",0,400,100],
      ["score","Scored cycles",m.late,last,m.late+100],["period","Final period",last-399,last,last-300]];
    initial="score";
    story("Replay Revision C’s exact command",
      "A 50 Hz wave asks for about ±2 gf on top of 4 N. Change the feedback path, then switch current controllers.",
      fmt(o.rms,3)+" gf RMS error against the held command.",
      "Against a smooth sine the error is "+fmt(o.smooth,3)+" gf. The paired response is "+fmt(100*o.gain,o.gain<.001?4:1)+
       "% of the commanded 50 Hz amplitude. "+(locked?"This is the locked-shaft baseline.":
       o.passed?"Both command directions met the late RMS and continuity screen.":"At least one direction missed the late RMS or continuity screen."),
      "Both tasks update the request every 0.5 ms. We score four cycles after 660 ms and also reverse the wave to separate the response from background motion. "+
       (locked?"The original fixture reports load torque divided by 35 mm. ":"The moving finger changes the mechanism and uses feedback at the object. Learning requires a repeating pattern. ")+cpu,
      "COMMON");
  }else if(group==="probe"){
    const failure=m.injection!==undefined;
    const firstTrip=Math.min(m.trip??Infinity,m.independent_trip??Infinity);
    const timing=Number.isFinite(firstTrip)?"First veto at "+fmt(firstTrip*packet.tick,2)+" ms.":"No veto.";
    const peak=o.peak>0?"Peak force was "+fmt(o.peak,4)+" gf.":"The probe never developed positive force.";
    const title=o.passed?"The dry probe holds 0.025 gf":failure?"Can the monitor catch it?":
       Number.isFinite(firstTrip)?"The move stopped before touch":o.lost>0?"A good average hides a bouncing tip":"The contact pressure moves with the arm";
    const verdict=o.passed?"This dry, stationary test passed.":timing;
    const contact=m.touch!==undefined&&m.declared!==undefined&&o.peak>0?
      " The controller declared touch "+fmt(Math.abs(m.declared-m.touch)*packet.tick,2)+
      (m.declared<m.touch?" ms before":" ms after")+" physical contact. Peak force occurred "+
      fmt((m.worst-m.touch)*packet.tick,2)+" ms after contact.":"";
    const detail=peak+contact+" The last 80 ms averaged "+fmt(o.hold,4)+" gf. "+
      (o.missing?"The tip was entirely clear for at least "+fmt(o.lost,2)+" ms in that window.":"Every contact substep in that window stayed above zero.")+
      (failure?" The fault starts at "+fmt(m.injection*packet.tick,2)+" ms.":"");
    events=[[m.advance,"Advance"],[m.release,"Withdraw"]];
    if(m.touch!==undefined)events.push([m.touch,"Touch"]);
    if(m.declared!==undefined)events.push([m.declared,"Detected"]);
    if(failure)events.push([m.injection,"Fault"]);
    if(Number.isFinite(firstTrip))events.push([firstTrip,"Veto"]);
    slices=[full(failure?m.injection:m.worst)];
    if(m.touch!==undefined)slices.push(around("contact","Touch",m.touch,180,880));
    if(failure)slices.push(around("fault","Fault",m.injection,100,790));
    if(Number.isFinite(firstTrip))slices.push(around("veto","Veto",firstTrip,120,345));
    if(o.peak>0)slices.push(around("peak","Peak",m.worst,135,145));
    slices.push(["hold","Final hold",m.hold,m.release-1,m.release-470],around("release","Release",m.release,320,750));
    if(failure)initial="fault";
    else if(o.peak>0)initial="hold";
    story(title,probeText[packet.name],verdict,detail,
       "A two-joint arm approaches a stationary dry surface with an 80 g tool. The request is scheduled even if the drive loses permission. A veto is a request to stop. Contact can persist. The signed gap goes negative during indentation. A 0.025 gf hold must remain between 0.01875 and 0.03125 gf at every mechanical step in the shaded 80 ms and satisfy the approach, peak and release checks.",
       ({surface_watch:"WATCH",extension:"EXTENSION",coil_motion:"COIL_MOTION"})[o.source]||"GLIDE");
  }
  return initial;
}

function choosePacket(name,write=true) {
  check(packets.has(name),"Unknown replay");
  const old=group,same=old===families.get(name);
  const prior=sliceName,position=t,oldCount=packet?.n;
  const anchor=packet?.markers.loaded;
  stop();
  packet=packets.get(name);group=families.get(name);data=signals(packet);
  prefs.chosen[group]=name;
  seriesA=[];seriesB=[];plot=null;
  for(const b of $("topics").children)pressed(b,b.dataset.group===group);
  controls();
  const first=describe();
  startRig();
  const keep=same && slices.some(s=>s[0]===prior) && (group!=="probe" || ["full","hold","peak","release","contact"].includes(prior));
  const key=keep?prior:first;
  const entry=slices.find(e=>e[0]===key);
  buttons("windows",slices,key,setWindow);
  t0=clamp(entry[2],0,packet.n-2);t1=clamp(entry[3],t0+1,packet.n-1);
  t=entry[4];
  // Fixed clocks make a paused side-by-side comparison possible.
  if(keep && (oldCount===packet.n || group==="lift") && !["peak","contact","worst"].includes(prior)){
    const delta=group==="lift" && position>=anchor?packet.markers.loaded-anchor:0;
    t=clamp(position+delta,t0,t1);
  }
  choices();windowOn(key,t0,t1,t);
  show("announcement",$("expTitle").textContent+". "+$("outcome").textContent);
  if(write){
    const hash="#replay/"+name;
    if(location.hash!==hash){
      try{history.replaceState(null,"",hash);}catch(err){location.replace(hash);}
    }
  }
}
function route(start) {
  const name=location.hash.match(/^#replay\/([a-z0-9_-]+)$/i)?.[1];
  if(name && packets.has(name)){
    if(name!==packet?.name)choosePacket(name,false);
    $("replay").scrollIntoView({block:"start"});
  }else{
    if(start)choosePacket(starters.lift,false);
    const target=document.getElementById(location.hash.slice(1));
    if(target?.tagName==="DETAILS"){
      target.open=true;
      target.scrollIntoView({block:"start"});
    }
  }
}
function startReplays() {
  startScope();
  for(const b of $("topics").children)b.onclick=()=>{
    const name=b.dataset.group;
    choosePacket(prefs.chosen[name]||starters[name]);
  };
  window.addEventListener("hashchange",()=>route(false));
  route(true);
}
