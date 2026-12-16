// A blind read receives a candidate size and a scheduled time. It
// never sees the signed movement request or a matched baseline.
function smallerChanges(){
  let mechanism="search",scale=.25,moment=200;
  const methods=[["locked","Fixed fingers"],["search","Move with marks"],["live","Move with texture"]];
  const timing=[[5,"First 5 ms"],[20,"First 20 ms"],[45,"First 45 ms"],[120,"First 120 ms"],[200,"Last 45 of 200 ms"]];
  let width=.25,measure="within";
  function costs(){
    const jobs=methods.map(([id,name])=>{
      const row=study.smaller.prices.find(r=>r.mechanism===id&&r.step_gf===scale&&r.band_gf===width);
      check(row&&row.articles===24,"Missing matched costs");
      return {name,id,row};
    });
    const absolute=measure==="within";
    const best=maximum(jobs.map(j=>j.row[measure]));
    const high=jobs.filter(j=>j.row[measure]===best);
    const baseline=jobs[0].row;
    const marks=jobs[1].row;
    const difference=marks.within-baseline.within;
    show("jobRequest","Both fingers have to make a "+scale+" gf increase, decrease and return while carrying the block. "+
      "Keep the 25% change tolerance. Choose how close the grip must be to the absolute target.");
    html("gripCosts","<h3>"+(absolute?"Objects meeting the job":"Objects per $1,000")+"</h3>"+
      jobs.map(({name,id,row})=>bar(name+" · "+money(row.pair_USD),
       absolute?row.within/24:row.cases_per_1000/(24000/baseline.pair_USD),
       absolute?row.within+" / 24":fmt(row.cases_per_1000,1),id===mechanism?"true":"navy")).join(""));
    const lead=best===0?"No mechanism passes":high.length===1?high[0].name+" leads":"The top scores tie";
    const impact=difference===0?"does not change the count":
       ("gives "+Math.abs(difference)+(difference===1?" more success":difference>0?" more successes":" fewer successes"));
    html("costReason","<h3>"+lead+"</h3><p>Adding the catalogue height motor and marks costs about "+
      money(marks.pair_USD-baseline.pair_USD)+" and "+fmt(marks.allocated_g-baseline.allocated_g,0)+
      " g per pair. It "+impact+" here.</p><p>Even with no absolute limit, "+marks.other_failures+
      " of the 24 marked pairs miss another requirement. A mark must be available on the object.</p>"+
      (absolute?"":"<p class=\"micro\">Divide each count by its estimated pair price in thousands of dollars. The score describes these 24 cases. It cannot predict lifetime savings.</p>"));
  }
  function redraw(){
    costs();
    const kind=t=>t.name===mechanism&&t.step_gf===scale;
    const task=study.smaller.scores.find(kind);
    const timing=study.smaller.readings.filter(x=>kind(x)&&x.when_ms===moment);
    const model=timing.find(x=>x.source==="delivered"),display=timing.find(x=>x.source==="indicated");
    check(task&&timing.length===2&&model&&display,"Missing pressure trial");
    const line=(label,n,color)=>bar(label,n/24,n+" / 24",color);
    const size=scale.toString();
    const label=moment===200?"Final 45 ms":"First "+moment+" ms";
    html("recognition",'<h3>'+label+' · Read three grips</h3>'+
      line("Actual force",model.triplets,"true")+line("Controller estimate",display.triplets,"seen")+
      "<p>Using the actual force on both sides, the observer called "+model.false+
      " unchanged grips a change. On the controller readings it called "+display.false+
      " unchanged grips a change.</p><p>The observer decides up or down when the mean changes by more than "+
      fmt(scale*.5,scale===.025?4:3)+" gf. It has to get all three answers right on both fingers.</p>");
    html("tinyResult",'<h3>Final 45 ms · Deliver ±'+size+' gf</h3>'+
      line("Change within 25%",task.step,"true")+line("Also hold within 0.25 gf",task.complete,"navy")+
      "<p>The target changes by "+fmt(100*scale*GF/4.5,3)+"% of the grip force. The final test includes transport, the return and absolute accuracy on both fingers.</p>"+
      '<p class="micro">Across both directions the median change error was '+fmt(task.mean_error_gf,4)+
      " gf. Median fluctuation within a hold was "+fmt(task.median_ripple_gf,4)+" gf from low to high.</p>");
  }
  buttons("smallSize",[1,.5,.25,.1,.05,.025].map(n=>[n,String(n)+" gf"]),scale,k=>{scale=k;redraw();});
  select("smallDesign",methods,mechanism,x=>{mechanism=x;redraw();});
  select("observeAt",timing,moment,x=>{moment=Number(x);redraw();});
  select("pressureBand",[.1,.15,.2,.25,.3,.4,.5,.75,1,2,3,4,5].map(x=>[x,"±"+x+" gf"]).concat([["any","No absolute limit"]]),
      width,k=>{width=k==="any"?null:Number(k);costs();});
  select("compareBy",[["within","Objects meeting the job"],["cases_per_1000","Objects per $1,000"]],measure,k=>{measure=k;costs();});
  redraw();
  const setup=[["live","Known 24 · centred"],["extra","New 12 · shifted mass"]];
  function adjust(id){
    const n=id==="live"?24:12;
    function result(name,caption,shade){
      const tests=study.smaller.optics.filter(x=>x.policy===name && Boolean(x.unseen)===(id==="extra"));
      check(tests.length===n,"Unequal calibration trial counts");
      const passes=sum(tests.map(r=>r.complete));
      return bar(caption,passes/n,passes+" / "+n,shade);
    }
    html("calibration",result("nominal","Factory setting","navy")+result("low","Right reader 10% low","danger")+
         result("restored","Same error, then calibrate","true")+
         result("changed","Lose 3% after calibration","seen"));
  }
  buttons("calPanel",setup,"live",adjust);adjust("live");
}
