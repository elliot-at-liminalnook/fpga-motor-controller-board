const casesOf=(rows,key)=>rows.filter(x=>x.group===key);
const countOf=(rows,flag)=>sum(rows.map(x=>x[flag]));
function fraction(label,passed,n,color="true"){
  return bar(label,passed/n,passed+" / "+n,color);
}
function compareDesign(){
  const modes=[["finger","Transmission"],["strength","Strong grip"],["coil","Fast corrections"],["probe","First contact"],
    ["clock","ARM & FPGA"],["edge","Unseen faults"]];
  let question="dynamic_4.0_N",chip="arm";
  const results=study.records;
  function draw(mode){
    let label,title,body,href,detail,bars="";
    let extras=null;
    if(mode==="finger"){
      label="Full light–strong–light cycle";
      title="Try eight motor turns per output turn";
      body="Direct feedback at the contact lets the controller learn how far the mechanism and object compress. Increasing reduction cuts heat and can rescue a hold. It also makes the motor harder to stop when the hand hits something.";
      detail="First number is completed cycles. Energy is median winding heat per cycle. The 64 cases are a development comparison, including the approach and travel checks. Quieter angle sensing at 4:1 also gave 50 passes, at higher heat.";
      for(const n of [3,4,6,8,10,12]){
        const v=results.grip_drive.find(a=>a.experiment===n);
        bars+=bar(n+" to 1",v.completed/v.n,v.completed+" / "+v.n+"  ·  "+fmt(v.median_heat_J,3)+" J",n===8?"true":"navy");
      }
      href=jump("GRIP.md","Drive and travel tests")+" · "+jump("SPIN.md","Heat, speed and impact");
    }else if(mode==="strength"){
      label="Static estimate · one powered finger";
      title="How far can a strong finger close?";
      body="The tendon stretches before the object feels the whole squeeze. The pad and the object compress too. A larger motor cannot supply the missing stroke. Change the force and stiffness to see when the test finger runs out of room.";
      detail="The calculation uses a 35 mm lever, 8 to 1 reduction, 8 mm total travel and a centred load. It omits the initial gap, friction, heating of the wire and transient travel. The paired scores below the calculation use 24 moving fingers across all three stiffnesses per force. They include approach and travel.";
      bars='<div class="seg" id="squeeze" role="group" aria-label="Force per finger"></div>'+
        '<label class="compliance">Object stiffness<select id="hardness"></select></label>'+
        '<div id="travelBill" aria-live="polite"></div>';
      href=jump("STRENGTH.md","Winding heat, travel and sustained force");
      extras=()=>{
        let force=10.5,spring=2;
        function showFit(){
          const item=results.strong_static.find(r=>r.profile==="strong"&&r.force_N===force);
          const tests=results.load_gains.find(r=>r.variant==="pressure"&&r.force_N===force);
          const object=force/spring;
          const parts=[["Tendon at fingertip","navy",item.cord_mm],["Pad","want",item.rod_um/1000],
            ["Object","true",object]];
          const total=sum(parts.map(a=>a[2]));
          const remain=8-total;
          const scale=Math.max(8,total);
          const stack='<div class="stack" aria-hidden="true">'+parts.map(([,c,v])=>
            '<i style="width:'+(100*v/scale)+'%;background:var(--'+c+')"></i>').join("")+'</div>';
          const values='<dl class="measures">'+parts.map(([text,c,x])=>
            '<dt><span style="background:var(--'+c+')"></span>'+text+'</dt><dd>'+fmt(x,2)+' mm</dd>').join("")+'</dl>';
          html("travelBill",'<h3>'+fmt(total,2)+' mm needed · '+fmt(Math.abs(remain),2)+
            (remain>=0?' mm left':' mm short')+'</h3>'+stack+values+
            '<p>Estimated heat per motor at rest <b>'+fmt(item.nominal_W,2)+' W</b>. A 1 gf adjustment is '+
            fmt(100*GF/force,3)+'% of this load.</p><p>Across all stiffnesses, <b>'+tests.strong_ok+
            ' / '+tests.n+'</b> met the force check. With travel included, <b>'+tests.completed+' / '+tests.n+
            '</b> finished the cycle.</p>');
        }
        buttons("squeeze",[4,10.5,20,31.4].map(v=>[v,v+" N"]),force,v=>{force=v;showFit();});
        select("hardness",[[2,"Soft · 2 N/mm"],[10,"Medium · 10 N/mm"],[30,"Stiff · 30 N/mm"]],spring,v=>{spring=Number(v);showFit();});
        showFit();
      };
    }else if(mode==="coil"){
      label="Irregular motion · 24 new fingers";
      title="Use a small coil beside the main motor";
      body="One drive provides sustained pressure. A second drive acts close to the tip, where it can move faster. The simple extra drive performs well at light touch. At high loads the controller benefits from adapting to how much pressure a volt produces.";
      detail="Bars count completed tests. The second number is median RMS error across all devices. The final row adds voltage rounding, cable losses and delays, using fixed response at light touch and adaptation otherwise.";
      bars='<div class="seg" id="coilType" role="group" aria-label="Hold force"></div><div id="rapidBars"></div>';
      href=sectionLink("#replay/firm13_trimmed","Replay a sequence")+" · "+jump("BALANCE.md","Coil assumptions");
      extras=()=>{
        const items=[["dynamic_0.00980665_N","1 gf"],["dynamic_4.0_N","4 N"],["dynamic_10.5_N","10.5 N"]];
        function scenario(which){
          question=which;
          const options={main:"Motor only",unadapted:"Add coil",tracking:"Adaptive coil",trimmed:"Driver included"};
          html("rapidBars",results.shop_tasks.filter(row=>row.question===which).map(row=>
            bar(options[row.setting],row.passed/row.n,row.passed+" / "+row.n+" · "+fmt(row.value,3)+" gf",
               row.setting==="trimmed"?"true":"navy")).join(""));
        }
        buttons("coilType",items,question,scenario);scenario(question);
      };
    }else if(mode==="probe"){
      label="From air to 0.025 gf · dry surface";
      title="Use compliance to amplify a touch";
      body="At 0.025 gf, two 19 mm spring leaves bend by about 33 micrometres. Shortening them to 9.5 mm cuts the movement to about 4 micrometres. A small alignment error can now hide the signal. Two optical readers look at opposite edges to reject tip rotation.";
      detail="The first three results use the same fixed support and 48 trials. The next two compare arm motion on the same 16 examples. Eight more arms passed with the smooth motion and revised position estimate. Wet and flat impacts require separate tests.";
      results.span_summary.filter(r=>r.target_gf===.025 && r.group==="ordinary").forEach(v=>{
        bars+=fraction(({1:"9.5 mm",4:"15.1 mm",8:"19 mm"})[v.ratio]+" · stand",v.accepted,v.total);
      });
      for(const [text,table,key] of [["19 mm · original reach","gauge","fused25"],["19 mm · revised reach","probe","interval"]]){
        const q=casesOf(study[table],key);bars+=fraction(text,countOf(q,"accepted"),q.length,"navy");
      }
      href=sectionLink("#replay/interval9","Inspect a hold")+" · "+jump("GLIDE.md","Arm evidence");
    }else if(mode==="clock"){
      label="Matched 50 Hz wave · lower is better";
      title="Measure the force the object feels";
      body="The original locked shaft barely transmits the tiny changes. An instrument at a moving contact sees errors hidden by drivetrain friction. A lighter tip reduces inertia. Learning can correct a repeating waveform but cannot anticipate an unknown collision.";
      detail="Median RMS tracking error over the final 80 ms, versus the same 2 kHz command. One original axis and 15 moving fingers per implementation. Each controller runs the same higher-level strategy on a host. The change from the locked fixture includes new mechanics and feedback.";
      bars='<div class="seg" id="codeType" role="group" aria-label="Controller implementation"></div><div id="clockBars"></div><p id="warmStart" aria-live="polite"></p>';
      href=sectionLink("#replay/arm_clamp_-1_1","Compare the waveforms")+" · "+jump("COMMON.md","Timing and limits")+" · "+jump("REPEAT_START.md","Startup and cancellation")+" · "+sectionLink("#prepare","Prepare 3 ms early");
      extras=()=>{
        function scenario(cpu){
          chip=cpu;
          const population=study.harmonic.filter(v=>v.refine===1);
          const med=(kind,mode)=>median(population.filter(v=>v.cpu===kind && v.setting===mode).map(v=>v.rms_gf));
          const scale=maximum(waveModes.flatMap(([mode])=>chips.map(([c])=>med(c,mode))));
          html("clockBars",waveModes.map(([mode,text])=>{
            const x=med(chip,mode);
            return bar(text,x/scale,fmt(x,3)+" gf",mode==="clamp"?"seen":"navy");}).join(""));
          const starts=study.warm.filter(r=>r.cpu===cpu);
          const rms=m=>fmt(median(starts.filter(r=>r.initial===m).map(r=>r.first_gf)),3);
          show("warmStart","First 20 ms on 16 new fingers, both starting directions. Median error fell from "+
            rms("cold")+" gf to "+rms("group")+" gf with a correction from other fingers. A correction from the same finger gave "+
            rms("own")+" gf. "+countOf(starts,"first_pass")+" of "+starts.length+" starts met 0.25 gf RMS.");
        }
        buttons("codeType",chips,chip,scenario);scenario(chip);
      };
    }else{
      label="What a force sensor cannot tell you";
      title="Zero can still mean stuck";
      body="A water bridge can pull on a tip while the two solid surfaces push apart. A sensor behind them measures their difference. In a model where the bridge pulled with 0.082 gf, the net reading near 0.10 gf concealed around 0.18 gf of pressure between the solids.";
      detail="These are rounded example values. A net measurement cannot uniquely recover the compressive force. Inspect the gap and look for adhesion during release. A contact on a small radius can also carry high stress at very low total force.";
      bars=bar("Net load",.1/.2,"≈0.10 gf","navy")+bar("Liquid attraction",.082/.2,"≈0.082 gf","seen")+
        bar("Solid compression",.182/.2,"≈0.18 gf","danger");
      href=jump("WET.md","Wet contact")+" · "+jump("FILM.md","Local pressure")+" · "+jump("TACK.md","Release energy");
    }
    html("compare",'<div class="two"><div><div class="eyebrow">'+label+'</div><h3>'+title+'</h3><p>'+body+
      '</p><p>'+href+'</p></div><div>'+bars+'</div></div><p class="figureNote">'+detail+'</p>');
    if(extras)extras();
  }
  buttons("devices",modes,"finger",draw);draw("finger");
  function predict(scale){
    const cells=study.starts.filter(r=>r.scale===scale);
    const both=key=>Array.from(new Set(cells.map(r=>r.i))).filter(i=>cells.filter(r=>r.i===i).every(v=>v[key])).length;
    check(cells.length===24,"Missing preparation panel");
    let lines="<h3>Median first-period error</h3>";
    for(const [key,caption] of [["wave","Store a wave"],["onset","Also learn the start"],["first_gf","Also prepare 3 ms early"]]){
      const value=median(cells.map(r=>r[key]));
      lines+=bar(caption,value,fmt(value,3)+" gf",key==="first_gf"?"true":"navy");
    }
    const fresh=study.validation.filter(r=>r.scale===scale);
    const passed=key=>Array.from(new Set(fresh.map(r=>r.i))).filter(i=>fresh.filter(r=>r.i===i).length===2&&
      fresh.filter(r=>r.i===i).every(v=>v[key])).length;
    check(fresh.length===24,"Missing holdout");
    html("firstPeriod",lines+"<h3>Another 12 fingers</h3><p>Same 200 ms correction, new devices and noise. Each finger still practices six pairs of movements.</p>"+
      bar("Prepared start",passed("prepared")/12,passed("prepared")+" / 12","true")+
      bar("All 37 periods",passed("entire")/12,passed("entire")+" / 12","navy")+
      "<p>Median first-period error was "+fmt(median(fresh.map(v=>v.first_gf)),3)+" gf. The worst cycle reached "+
      fmt(maximum(fresh.map(v=>v.worst_gf)),3)+" gf RMS.</p>");
    html("prepay","<h3>"+both("prepared")+" of 12 pass both ways with preparation</h3>"+
      "<p>The largest departure before the wave began was "+fmt(maximum(cells.map(v=>v.before_peak_gf)),3)+
      " gf. We charge the finger for moving early. The prior peak and the RMS errors over the first 20 ms and all 23 ms must each stay within 0.25 gf.</p>"+
      "<p>With the learned correction fading out at 80 ms, "+both("entire")+" of 12 held every cycle within the RMS limit in both directions. "+
      "Extending it to 200 ms raised that to <strong>"+both("longer")+" of 12</strong>. The worst cycle still reached "+
      fmt(maximum(cells.map(v=>v.worst)),3)+" gf RMS against a 0.25 gf limit.</p>");
  }
  buttons("padScale",[[.8,"Firmer"],[1,"As practiced"],[1.25,"Softer"]],1,predict);predict(1);
  const u=study.probe.filter(v=>v.group==="interval" || v.group==="fresh_interval");
  const lo=minimum(u.map(v=>v.delivered_gf)),hi=maximum(u.map(v=>v.delivered_gf));
  html("reality","<h3>Distinguish resolution from accuracy</h3><p>The arm-mounted probe held a target of 0.025 gf with final averages of "+
    fmt(lo,4)+" to "+fmt(hi,4)+" gf across "+u.length+" dry trials. In a separate experiment, a short probe could also change a 1 gf contact by 0.025 gf on a fixed stand. Moving the contact across the tip cut the single-reader result from 40 of 40 to 8. A second reader helped. "+
    jump("RESOLUTION.md","The paired change")+' · '+jump("PIVOT.md","The moving contact")+"</p>");
}

function protection(){
  const options=[
    ["wall_ok","Contact"],["air_ok","Clear path"],["air_retreat","Wrong retreat"],
    ["air_shared_fake","False contact"],["wall_both_blind","Hidden contact"],
    ["air_copy","Copy check"],["air_reverse","Independent check"]
  ];
  const content={
    wall_ok:["The reversal is allowed.","Both readers see force above the 2 N trigger. The authorized rule says to retreat. Look at how slowly the actual winding current changes compared with the command."],
    air_ok:["The arm can continue.","Neither reader reports contact. The plan permits a forward request. Compare the same arm position with and without an obstacle."],
    air_retreat:["The observer rejects the reversal.","The wrong requests match a genuine retreat exactly. With no contact reported, the separate calculation still expects a forward command."],
    air_shared_fake:["Both programs accept a false retreat.","The two readers share the false 3.5 N observation. Agreement is misleading. A monitor needs a way to challenge its inputs."],
    wall_both_blind:["The contact goes unnoticed at this decision.","Both readings say zero at the obstacle. The arm keeps pushing instead of retreating. A second copy of the same bad reading cannot resolve that conflict."],
    air_copy:["A copy of the request misses the error.","The shoulder command changes sign. Checking it against a copy made after the fault allows it through. The trace also shows what a separate calculation would have required."],
    air_reverse:["The independent calculation catches the error.","The same sign change disagrees with the plan and observed motion. The observer rejects it in the first update. The winding still responds before power disappears."]
  };
  let current="wall_ok";
  function snapshot(){
    const offset=$("elapsed").valueAsNumber;
    const row=study.timeline[current][offset+10];
    const values=[
      ["Object force",fmt(row.reaction_N)+" N"],["Observer sees",fmt(row.watch_N)+" N"],
      ["Shoulder request",signed(row.request_h_A)+" A"],["Plan expects",signed(row.permitted_h_A)+" A"]
    ];
    html("flows",values.map(([name,n])=>'<div class="flow"><small>'+name+'</small><b>'+n+'</b></div>').join(""));
    $("decisionTime").value=signed(row.from_event_ms)+" ms";
    show("actual","Shoulder winding "+signed(row.applied_h_A,3)+" A · "+
      (row.active_h?"drive enabled":"drive disabled")+". Elbow request "+signed(row.request_e_A)+" A.");
  }
  function display(which){
    current=which;$("elapsed").value=0;snapshot();
    const x=study.policy[current],info=content[current];
    const verdict=x.bad===2790?"Rejected":(current==="air_ok"||current==="wall_ok"?"Accepted":"Missed");
    const flags=verdict==="Missed"?"bad":"pass";
    const headline="Decision at 139.50 ms · "+verdict;
    html("monitor",'<div class="eyebrow '+flags+'">'+headline+'</div><h3>'+info[0]+'</h3><p>'+info[1]+
      '</p><p class="micro">Peak contact in the full run was '+fmt(x.peak_N,2)+
      ' N. Permitted requests use a separate calculation. The case with a copied command bypasses that comparison. All times and currents are simulated.</p>');
  }
  buttons("faults",options,current,display);$("elapsed").oninput=snapshot;display(current);
  const miss=study.monitor.filter(v=>["scale","fading","joint","already_half"].includes(v.group) &&
       v.trip<0 && v.independent_trip<0 && v.peak_gf>1.5*v.target_gf);
  html("guardrail","<h3>The cutoff still needs mechanical backup</h3><p>Of 18,628 one-millisecond joint commands that should have continued, the original monitor rejected 17,159. The separate motion calculation accepted them all. A shared sensor error escaped both. "+
     "In another test a stop allowed 1.85 mm of drop with fast brakes and 94.69 mm with slow ones.</p>"+
     (miss.length?"<p>On the probe, "+miss.length+" injected pressure faults exceeded the proposed limit without a veto in the first monitor test. "+
     sectionLink("#replay/checked_fading0","Inspect a drifting sensor")+" · "+jump("WATCH.md","First fault tests")+"</p>":""));
  const cases=study.coilPairs.filter(x=>x.group==="paired");
  const cap=.0375;
  const range=maximum(cases.map(r=>r.old_peak_gf));
  function showCase(i){
    const a=cases.find(t=>t.device===i);
    const beam=(label,value,color)=>bar(label,value/range,fmt(value,5)+" gf",color);
    html("pairedBars",'<p class="eyebrow">Peak force · 0.025 gf request</p>'+
      beam("Travel and spring",a.old_peak_gf,"danger")+
      beam("Proposed ceiling",cap,"navy")+
      beam("Add coil voltage",a.peak_gf,"true")+
      "<p>The new check stopped the drive "+fmt(a.earlier_ms)+" ms before the old run first crossed the ceiling. The task ended in a stop.</p>");
  }
  buttons("faultPairs",cases.map(t=>[t.device,"Arm "+t.device]),0,showCase);showCase(0);
  const models=[["floating","Two terminals"],["warm","Higher drift"],["opposite","Reverse drift"],
     ["bias_up","Current drifts up"],["bias_down","Current drifts down"],["lead","Lead resistance rises"],
     ["late","One input"],["cold","No heating"]];
  function pickSensor(id){
    const item=study.voltage[id];
    const answer=([falseAlarms,hits])=>hits+" / 9 timely and "+falseAlarms+" / 186 false";
    html("faultCompare","<h3>Warnings on stored motion</h3>"+
      list([["Fixed check",answer(item.fixed)],["Allow for drift",answer(item.corrected)]])+
      "<p>We estimate drift from readings at least 10 ms old. A slow failure can also look like drift. Some faults still escape.</p>");
  }
  select("sensorChoice",models,"floating",pickSensor);pickSensor("floating");
}

function costs(){
  const products=[
    ["lift","Lifting finger"],["normal","Pressure finger"],["fast","Pressure + fast trim"],
    ["precision","Lift + precision readout"],["dual","Lift + fast trim"],
    ["probe","Separate probe"],["spread","Probe · shared strip"],
    ["catalogue","Probe · catalogue drive"],["small","Probe · single winding"],
    ["reflect","Probe · fine scale"],["field","Probe · magnetic scale"],["compensate","Probe · motion sensing"]
  ];
  const scenarios=[
    ["base","8 units · $45 / h"],["one","1 unit · $45 / h"],["pair","2 units · $45 / h"],
    ["free_time","8 · unpaid labor"],["professional","8 · $90 / h"],["double_build","8 · twice the time"],
    ["retry","8 · ten build attempts"],["cheap","8 · half allowances"],["dear","8 · double allowances"],
    ["yen120","8 · ¥120 / dollar"],["yen180","8 · ¥180 / dollar"],["optimistic","8 · favorable mix"],
    ["difficult","8 · difficult build"]
  ];
  const untested={
    dual:"The combined lifting finger and fast trim mechanism still need a packaging and performance test.",
    spread:"Sharing one position strip cuts cost only if the pieces stay accurate after cutting. The complete assembly remains untested.",
    catalogue:"A commercial moving coil offers another route. We have no comparable complete-system result for this mechanism.",
    small:"Using one winding saves hardware but changes flux and symmetry. No equivalent assembly result is available.",
    compensate:"An added motion measurement can help subtract inertia. Its noise, phase and mounting still need validation."
  };
  function showPrice(){
    const key=$("build").value,scenario=$("rates").value;
    const values=study.records;
    const row=values.shop.find(r=>r.scenario===scenario && r.name===key);
    const finger=row.inherited_USD>0, lift=["lift","precision","dual"].includes(key);
    const price=row.allocated_USD;
    const buckets=[["Price references","true",row.priced_USD],["Parts allowances","seen",row.assumed_USD],
      ["Local work","want",row.work_USD],["Shared drive & position","navy",row.inherited_USD]].filter(v=>v[2]>0);
    const stack='<div class="stack" aria-hidden="true">'+buckets.map(([,c,x])=>
      '<i style="width:'+(100*x/price)+'%;background:var(--'+c+')"></i>').join("")+"</div>";
    const parts='<dl class="measures">'+buckets.map(([name,c,x])=>
      '<dt><span style="background:var(--'+c+')"></span>'+name+'</dt><dd>'+money(x,2)+'</dd>').join("")+'</dl>';
    const subtitle=lift?"Two axes cost "+money(2*price,2)+". ":
      (finger?"One powered hinge. ":"Includes the probe drive. ");
    const tool=values.shop_tools.find(r=>r.name===(lift?"lift":finger?"normal":"probe") && r.units===row.lot);
    const fixture=tool?" Reference and fixture share at base rates adds "+money(tool.allocated_USD,2)+
      " per unit for "+row.lot+"." :"";
    const mix=scenario==="optimistic"?"60% of usual time, half the allowances and 90% of referenced prices. ":
      scenario==="difficult"?"160% of usual time, twice the allowances, 125% of reference prices and ten starts. ":"";
    const left='<div class="eyebrow">'+(finger?"One axis":"Existing arm · add one tool")+'</div>'+
      '<div class="big">'+money(price,2)+' <span class="compareBase">· '+fmt(row.allocated_g,0)+' g</span></div>'+
      stack+parts+'<p class="micro">'+mix+subtitle+row.starts+' build attempts for '+row.lot+' units. '+
      fmt(row.minutes/60,2)+' work hours per unit.'+fixture+'</p>';
    const compare=(setting,question)=>values.shop_tasks.find(t=>t.fixture===key && t.question===question && t.setting===setting);
    let bars="",title="",note="",foot="";
    if(untested[key]){
      title="Cost option only";
      note=untested[key];
      const original=values.shop.find(v=>v.name===(lift?"lift":"probe") && v.scenario===scenario);
      bars=bar("Reference",original.allocated_USD/Math.max(price,original.allocated_USD),money(original.allocated_USD))+
           bar("Selected",price/Math.max(price,original.allocated_USD),money(price),"navy");
      foot="This price does not earn a performance result.";
    }else{
      const pairs=lift?2:1;
      const score=t=>fraction((t.question.startsWith("dynamic")?({"dynamic_0.00980665_N":"1 gf","dynamic_4.0_N":"4 N",
        "dynamic_10.5_N":"10.5 N"})[t.question]:t.question.startsWith("lift")?"Friction "+fmt(Number(t.question.slice(7))):"0.025 gf"),
        t.passed,t.n);
      let primary;
      if(lift){
        title="Complete the lift";
        const easier=compare("long","lift_mu0.55"),hard=compare("long","lift_mu0.5");
        bars=score(easier)+score(hard);
        primary=easier;
        note="The 95th percentile stiffness error is "+fmt(easier.value,1)+
          "%. Spending more on readout precision helped estimate stiffness but saved no extra lifts on this fixed schedule.";
        foot="For the grippier surface, per pair. This is a separate transport study at 4 N, with 240 ms extra time.";
      }else if(finger){
        title="Follow irregular changes";
        const setting=key==="normal"?"main":"trimmed";
        const tasks=values.shop_tasks.filter(t=>t.setting===setting && t.fixture===key);
        primary=compare(setting,"dynamic_4.0_N");
        bars=tasks.map(score).join("");
        note="At 4 N, median tracking error was "+fmt(primary.value,3)+" gf RMS. "+
          (key==="normal"?"The large motor alone moves too slowly on these sequences.":"The small correction coil adds speed, weight and thermal load.");
        foot="For the rapid 4 N test, per hinge.";
      }else{
        title="Approach a dry surface";
        primary=compare(({probe:"equal",reflect:"fine",field:"serial"})[key],"dry_25_mgf");
        bars=score(primary);
        note="Largest contact peak "+fmt(primary.value,4)+" gf. This is a fixed test stand. It excludes wrist vibration, wetting and unknown geometry."+
          (key==="field"?" The magnetic reader adds interference and sourcing risk.":"");
        foot="For the fixed probe task, per tool.";
      }
      const pp=10000*primary.passed/(primary.n*price*pairs);
      note+='<br><br><strong>'+fmt(pp,1)+' percentage points of this test panel per $100.</strong>';
      foot+=" Compare within a task. A test fraction cannot predict field reliability.";
    }
    html("bill","<div>"+left+'</div><div><h3>'+title+'</h3>'+bars+'<p>'+note+'</p><small>'+foot+'</small></div>');
    const which=finger?key:"lift";
    const total=values.shop_whole.find(r=>r.name===which && r.layout==="region" && r.added==="probe");
    html("whole",'<div><h3>'+money(total.subtotal_USD)+' for a partial 24-axis example</h3><p>Eight '+
      products.find(([n])=>n===which)[1].toLowerCase()+' axes and one standard probe on the regional system. The calculation replaces eight generic allowances and charges shared drive electronics once. These totals always use base labor rates, including one single-unit probe.</p></div>'+
      '<div><p>A $130 allowance for each of 32 brakes brings it to <strong>'+money(total.proxy_with_brakes_USD)+
      '</strong>. The partial mass is '+fmt(total.subtotal_kg,1)+' kg. Remaining structure, support reductions, a complete battery system, manufacturing development, independent validation, tax and delivery are still outside the estimate.</p></div>');
  }
  select("build",products,"lift",showPrice);select("rates",scenarios,"base",showPrice);showPrice();
}

function measured(){
  const evidence=study.records;
  function render(mode){
    let title,about,bars="",notes;
    if(mode==="people"){
      const peak=evidence.human.find(v=>v.measure==="peak_N");
      title="How much force did people use?";
      for(const [key,label] of [["p50","Median peak"],["p90","90th percentile"],["p99","99th percentile"]])
        bars+=bar(label,peak[key]/20,fmt(peak[key])+" N","navy");
      const range=evidence.way_ceiling.find(r=>r.ceiling_N===7.649);
      about="In "+range.n.toLocaleString("en-US")+" documented lifts by 12 people, "+
        range.over_peak.toLocaleString("en-US")+" peaks exceeded 7.65 N. A probe optimized for gentle touches cannot cover this whole range. The experiment did not test the smallest human adjustment.";
      notes=jump("HUMAN.md","Analysis of the WAY recordings");
    }else if(mode==="nist"){
      title="The hand and the stand disagreed";
      bars=evidence.nist.map(v=>bar(v.method+" F"+v.digit,v.reference_mean_N/4,fmt(v.hand_sensor_mean_N)+" → "+
        fmt(v.reference_mean_N)+" N","navy")).join("");
      about="Five NIST tests asked for 1 N. Read hand estimate → test stand. Bars show the stand. These means use our analysis windows on separate clocks. The records alone cannot tell us why the readings differed.";
      notes=jump("METROLOGY.md","Independent reference and timing");
    }else{
      const cases=evidence.segments_grip;
      title="Slip warnings are hard to transfer";
      for(const [method,label] of [["pooled","Four regions"],["two","Two regions"]]){
        const row=cases.find(v=>v.method===method);
        bars+=fraction(label,row.in_window,row.evaluated,"navy");
      }
      const frozen=evidence.slip.find(v=>v.signal==="outer");
      about="We tuned these two rules on the gripper data. Neither gave a false warning on the 54 secure lifts. Timing uses motion as a proxy. In separate labelled lab trials, a fixed 50 ms outer-sensor rule warned in time on "+
          frozen.in_window+" of "+frozen.n+" slips. Its median delay was "+fmt(frozen.delay_ms,0)+" ms.";
      notes=jump("SLIP.md","Timing, controls and missed events");
    }
    html("measurement","<h3>"+title+"</h3>"+bars+"<p>"+about+"</p>"+notes);
  }
  buttons("datasets",[["people","Human lifts"],["nist","Robot forces"],["slip","Slip"]],"people",render);
  render("people");
}

function evidenceLinks(){
  const identity=study.identity;
  show("libraryTitle",study.library.length+" study notes and experiments");
  html("library",study.library.map(([file,title])=>jump(file,title)).join(""));
  html("identity","<span>"+identity.records+" replays · "+identity.frames.toLocaleString("en-US")+
    " controller frames · "+identity.entries+" evidence files · Revision C "+clean(identity.baseline.slice(0,12))+
    "</span>"+jump("../../../revc/force/evidence/review.json","Evidence hash "+identity.evidence.slice(0,16)));
}
