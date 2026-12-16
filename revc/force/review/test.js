// Used only by screen_check.py in a copy. The distributed page never
// runs browser tests, intentionally corrupts signals or sends messages.
try{
  const full=__ALL_PACKETS__;
  const fixed=__STATIC_DATA__;
  let inspected=0,operators=0;
  const validate=(ok,label)=>{check(ok,"browser test · "+label);operators++;};
  const button=(id,key)=>{
    const el=Array.from($(id).querySelectorAll("button")).find(v=>v.value===String(key));
    validate(el,"missing action "+id+" "+key);
    el.click();
    validate(el.getAttribute("aria-pressed")==="true","button "+id+" "+key);
  };
  function update(id,v,type="change"){
    const input=$(id);
    input.value=String(v);
    input.dispatchEvent(new Event(type,{bubbles:true}));
    validate($(id)?.value===String(v),id+" lacks "+v);
  }
  function screenFits(cause){
    const d=document.documentElement;
    validate(d.scrollWidth<=d.clientWidth,"overflow "+cause+" "+d.scrollWidth+" / "+d.clientWidth);
    for(const id of ["machine","selection","traceLegend","secondLegend","readings","time","windows","monitor","bill","pairedBars","faultCompare","recognition","tinyResult","calibration","heldLevel","trialDetail"]){
      const el=$(id);
      if(el.offsetWidth>0){
        validate(el.scrollWidth<=el.clientWidth+1,id+" overflows "+cause+" "+el.scrollWidth+" / "+el.clientWidth);
        validate(!/NaN|undefined|Infinity/.test(el.innerHTML),"bad value in "+id);
      }
    }
    validate($("failure").hidden,"page error");
  }
  for(const r of fixed){
    const q=balance(r.mass_g,r.degree,r.target_N,r.mu);
    validate(q.ok===!!r.feasible && Math.abs(q.bound-r.lower_gf)<.00001 &&
      (!q.ok||Math.abs(q.best-r.optimum_gf)<.00001),"angular balance "+r.degree+" "+r.mass_g);
  }
  validate(balance(360,0,4,.55).best<1.e-8,"symmetric grip");
  validate(!balance(660,12,4,.38).ok,"impossible grip");
  validate(ticks(0,12,6).some(p=>p[1]==="2"),"ticks and units");
  const sample=new Float64Array([4,40,-35,-1,6,7,8,5,-70,14]);
  const save0=t0,save1=t1,selected=[];
  t0=0;t1=9;
  vertices(sample,2,(_,v)=>selected.push(v));
  validate(selected.includes(40)&&selected.includes(-70)&&selected.includes(-35),"discarded spike");
  t0=save0;t1=save1;
  screenFits("first view");
  for(const id of [0,1,2,3])button("examples",id);
  update("angle","0.03","input");update("grip","4.5","input");
  validate($("angleV").value==="0.03°","angle output");
  for(const key of ["left","right","centre"]){
    button("centre",key);
    validate($("postures").querySelectorAll(".barRow").length===(key==="centre"?9:3),"rotating sample size");
    for(const choice of Array.from($("methodTilt").options)){
      update("methodTilt",choice.value);
      validate($("heldLevel").querySelector("h3").textContent===choice.textContent,"balance result");
      const data=study.turning.trials.filter(q=>q.law===choice.value&&q.body===key);
      const peak=data.reduce((a,b)=>b.individual_gf>a.individual_gf?b:a);
      validate($("heldLevel").textContent.includes(signed(peak.common_gf+peak.half_gf,3)+" gf"),"worst left contact");
    }
    screenFits("mass "+key);
  }
  for(const cpu of ["arm","fpga"]){
    button("matrixBar",cpu);
    validate($("gridTrials").querySelectorAll("button").length===48,"case matrix");
    for(const el of $("gridTrials").querySelectorAll("button")){
      el.click();
      validate($("trialDetail").textContent.includes("Case "+el.dataset.id+" ·"),"matrix selection");
    }
  }
  $("textureScale").open=true;
  for(const name of ["extra","live"]){
    button("calPanel",name);
    validate($("calibration").querySelectorAll(".barRow").length===4,"reader comparison");
    screenFits(name);
  }
  $("textureScale").open=false;
  for(const name of ["locked","live","search"]){
    update("smallDesign",name);
    for(const amount of [1,.5,.25,.1,.05,.025]){
      button("smallSize",amount);
      const totals=study.smaller.scores.find(r=>r.name===name&&r.step_gf===amount);
      validate($("tinyResult").querySelectorAll(".barLabel b")[1].textContent===totals.complete+" / 24","held pulse counts");
      for(const time of [5,20,45,120,200]){
        update("observeAt",time);
        const n=study.smaller.readings.find(r=>r.source==="delivered"&&r.name===name&&r.step_gf===amount&&r.when_ms===time);
        validate($("recognition").querySelector(".barLabel b").textContent===n.triplets+" / 24","signed triplets");
      }
    }
    screenFits("loading increments");
  }
  $("priceSensitivity").open=true;
  for(const amount of [1,.5,.25,.1,.05,.025]){
    button("smallSize",amount);
    for(const criterion of ["within","cases_per_1000"]){
      update("compareBy",criterion);
      for(const choice of Array.from($("pressureBand").options)){
        update("pressureBand",choice.value);
        const label=$("gripCosts").querySelectorAll(".barLabel b");
        const width=choice.value==="any"?null:Number(choice.value);
        const cases=study.smaller.prices.filter(r=>r.step_gf===amount&&r.band_gf===width);
        validate(label.length===3&&cases.length===3,"tolerance costs");
        cases.forEach((row,i)=>validate(label[i].textContent===(criterion==="within"?
          row.within+" / 24":fmt(row.within*1000/row.pair_USD,1)),"job comparison "+row.mechanism));
      }
    }
  }
  screenFits("tolerances");
  $("priceSensitivity").open=false;
  for(const item of study.coilPairs.filter(row=>row.group==="paired")){
    button("faultPairs",item.device);
    validate($("pairedBars").textContent.includes(fmt(item.peak_gf,5)),"coil intervention result");
  }
  for(const choice of Array.from($("sensorChoice").options)){
    update("sensorChoice",choice.value);
    const record=study.voltage[choice.value].corrected;
    validate($("faultCompare").textContent.includes(record[1]+" / 9 timely and "+record[0]+" / 186 false"),"retrospective check");
    screenFits("terminal "+choice.value);
  }
  $("prepare").open=true;
  for(const q of [.8,1.25,1]){
    button("padScale",q);
    const rows=study.starts.filter(r=>r.scale===q);
    const items=$("firstPeriod").querySelectorAll(".barLabel b");
    validate(items.length===5&&items[2].textContent===fmt(median(rows.map(r=>r.first_gf)),3)+" gf","scheduled preparation");
    const checks=study.validation.filter(r=>r.scale===q);
    let pairs=0;
    for(let i=0;i<12;i++)if(checks.filter(r=>r.i===i&&r.entire).length===2)pairs++;
    validate(items[4].textContent===pairs+" / 12","held-out periods");
    validate($("prepay").textContent.includes(fmt(maximum(rows.map(r=>r.before_peak_gf)),3)+" gf"),"early peak");
    validate($("prepay").textContent.includes((q===1.25?"10":"11")+" of 12"),"all periods by compliance");
    screenFits("startup");
  }
  $("prepare").open=false;
  for(const id of ["coil","strength","clock","probe","edge","finger"]){
    button("devices",id);
    if(id==="strength")for(const force of [4,10.5,20,31.4]){
      button("squeeze",force);
      const term=study.records.strong_static.find(v=>v.profile==="strong" && v.force_N===force);
      for(const k of [30,10,2]){
        update("hardness",k);
        const remaining=term.free_for_object_mm-force/k;
        const caption=fmt(Math.abs(remaining),2)+(remaining<0?" mm short":" mm left");
        validate($("travelBill").textContent.includes(caption),"travel allowance");
        screenFits("squeeze "+force+" "+k);
      }
    }
    if(id==="coil")button("coilType","dynamic_10.5_N");
    if(id==="clock"){
      validate($("warmStart").textContent.includes("0.818 gf"),"first period on Arm");
      button("codeType","fpga");
      validate($("warmStart").textContent.includes("0.815 gf")&&$("warmStart").textContent.includes("0 of 96"),"first period in logic");
    }
    screenFits(id);
  }
  for(const id of ["air_ok","wall_ok","air_retreat","air_shared_fake","wall_both_blind","air_copy","air_reverse"]){
    button("faults",id);update("elapsed",2,"input");
    validate($("decisionTime").value==="+0.10 ms","fault clock");
  }
  for(const p of Array.from($("build").options)){
    update("build",p.value);
    for(const sc of Array.from($("rates").options)){
      if(!full && !["base","one","difficult"].includes(sc.value))continue;
      update("rates",sc.value);
      const cost=study.records.shop.find(r=>r.name===p.value && r.scenario===sc.value).allocated_USD;
      validate($("bill").textContent.includes(money(cost,2)),"cost of "+p.value);
      validate(!/NaN|undefined/.test($("bill").textContent),"invalid allocation");
    }
    screenFits(p.value);
  }
  for(const id of ["people","nist","slip"])button("datasets",id);
  validate($("library").querySelectorAll("a").length===study.library.length,"library");
  for(const topic of $("topics").querySelectorAll("button")){
    topic.click();
    validate(topic.dataset.group===group,"topic");
    if(group==="lift"){
      update("engine","fpga");update("condition","50_45");update("device",4);
      validate(packet.name==="lift4_50_45","no unsupported FPGA replay");
      button("views","change");update("side","mean");
      validate(Math.abs(seriesA[2].values[t]-(data.caused[t]+data.caused_right[t])/2)<1e-8,"bilateral average");
      update("side","right");button("views","absolute");
      validate(seriesA[2].values[t]===data.other[t],"right pressure");
    }
    if(group==="wave"){update("engine","fpga");update("waveMode","calibrated");}
    if(group==="probe")update("probeMode","coil_paired0");
    if(group==="level")update("carriage","blind_flow");
    if(group==="rapid"){update("load","strong");update("material",3);update("drive","main");}
    update("cursor",t0+2,"input");
    $("play").click();validate(!stopped,"play");$("play").click();validate(stopped,"pause");
    $("zoom").click();validate(sliceName==="zoom","zoom");
    button("windows","full");
    button("views","error");
    for(const extra of Array.from($("second").options))update("second",extra.value);
    screenFits(group);
  }
  for(const [name,row] of packets){
    if(!full && !Object.values(starters).includes(name))continue;
    choosePacket(name,false);
    button("views","absolute");
    validate(t>=t0 && t<=t1 && screen.width>0 && plot.cols>100,"plot bounds "+name);
    validate(packet===row && t1<row.n,"selected recording");
    if(group==="probe"){
      validate(probeText[name],"missing probe explanation");
      if(name==="interval9"||name==="fused259"){
        const note=$("finding").textContent;
        const [when,top]=name==="interval9"?["8.80","20.45"]:["1.95","0.60"];
        validate(note.includes(when+" ms after physical contact")&&note.includes(top+" ms after contact"),"touch chronology "+name);
      }
      validate(Math.abs(maximum(data.high)-row.origin.peak)<1e-6,"probe peak");
    }
    if(group==="lift"||group==="level") {
      const begin=packet.markers.loadedEnd-900;
      const update=median(Array.from(data.change.slice(begin,begin+900)));
      validate(update===1 && Math.abs(sum(data.caused.slice(begin,begin+900))/900-row.origin.left)<.00001,
        "step amplitude "+name);
    }
    if(group==="wave" || group==="rapid"){
      const delta=data.requested.map((v,i)=>(data.delivered[i]-v)**2).slice(packet.markers.late||0);
      validate(Math.abs(Math.sqrt(sum(delta)/delta.length)-row.origin.rms)<1e-5,"RMS "+name);
    }
    const other=comparison();
    if(other){
      update("second","twin");
      validate(seriesB.length===2 && seriesB[0].values.length===row.n &&
        seriesB[1].values.length===row.n && !$("twinNote").hidden,"comparison "+name);
      const field=other.what==="height"?"height":"delivered";
      const alt=decode(other.second.channels[field],row.n);
      const base=other.what==="error"?data.requested[t]:0;
      validate(alt[t]-base===seriesB[1].values[t],"other trace at cursor "+name);
    }else validate($("twinNote").hidden,"unmatched comparison");
    $("estimateOn").click();
    validate(!$("estimateOn").checked && plot.lanes[0].entries.length===2,"hide estimate");
    $("estimateOn").click();
    validate($("estimateOn").checked && plot.lanes[0].entries.length===3,"show estimate");
    for(const part of slices){
      if(full || part[0]==="full")button("windows",part[0]);
      validate(t0>=0 && t0<t1 && t1<packet.n && t0<=t && t<=t1,"time interval "+part[0]);
    }
    const last=packet.n-1;
    button("windows","full");update("cursor",last,"input");
    validate(t===last && $("time").textContent===fmt(last*.05,2)+" ms","final time "+name);
    const ctx=screen.getContext("2d");
    const pixels=ctx.getImageData(0,0,screen.width,screen.height).data;
    validate(pixels.some((v,i)=>i%4===3 && v>25),"blank chart");
    screenFits(name);inspected++;
  }
  let rejected=false;
  try{decode({data:btoa(String.fromCharCode(0,3)),scale:1},2);}catch{rejected=true;}
  validate(rejected,"unbounded replay repeat");
  validate(!/NaN|Infinity|undefined/.test(document.body.innerText),"invalid text");
  document.body.dataset.check="PASS "+inspected+" replays, "+operators+" checks";
}catch(e){
  document.body.dataset.check="FAIL "+e.message;
  message(e);
}
