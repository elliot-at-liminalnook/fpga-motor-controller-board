// All 48 cases are carried through both computations. The cell opens
// the evidence even where the page has no full-length replay.
const sequence = [[4,.55],[4,.50],[4.5,.50],[5,.50]];
function trialId(j,n){return j+"_"+Math.round(n.mu*100)+"_"+Math.round(n.level_N*10);}
function trialClass(item){
  return item.full_both?["both","✓","Carried and accurate"]:item.held?
    ["carried","≈","Carried, uneven force"]:["lost","×","Transport failed"];
}

function punches(){
  const cases=study.matrix.arm;
  let output="";
  for(const [field,title,tint] of [["step","Made the step","true"],["held","Carried it","navy"],["full_both","Passed both¹","seen"]]){
    const n=sum(cases.map(a=>a[field]));
    output+='<div><b>'+n+' / 48</b><p class="micro">'+(field==="full_both"?"All checks":title)+
      '</p><svg aria-hidden="true" viewBox="0 0 108 54">';
    for(let i=0;i<48;i++){
      const x=6+13.6*(i%8),y=5.5+8.6*Math.floor(i/8);
      output+='<rect x="'+(x-4.9)+'" y="'+(y-3)+'" width="9.8" height="6" rx="2" fill="var(--'+
         (i<n?tint:"hair")+')"/>';
    }
    output+="</svg></div>";
  }
  html("punch",output);
}

function matrix(){
  const hands=[...new Set(study.matrix.arm.map(row=>row.index))];
  let chip="arm",picked="54_50_40";
  function info(){
    const item=study.matrix[chip].find(row=>trialId(row.index,row)===picked);
    const bound=study.geometry.find(row=>trialId(row.index,row)===picked);
    const [category,,verdict]=trialClass(item);
    const tag=(chip==="arm"?"lift":"rtl")+picked;
    const reason=item.full_both?"Every scored force stays within 0.25 gf at both contacts.":
     !item.held?(item.minimum_mm<18?"The block reaches the table during the scored interval.":"Height passes, but slide exceeds 0.10 mm."):
      item.full_mean?"The finger average passes. One or both individual forces miss the target.":"Even the finger average misses the ±0.25 gf band.";
    let body='<div class="eyebrow">Case '+item.index+' · '+item.level_N+' N · μ '+fmt(item.mu)+'</div>'+
      '<h3>'+verdict+'</h3><p>'+reason+'</p>'+
      list([["Change · left",fmt(item.left_gf,3)+" gf"],["Change · right",fmt(item.right_gf,3)+" gf"],
        ["Worst error",fmt(item.individual_gf,3)+" gf"],["Lowest height",fmt(item.minimum_mm,2)+" mm"],
        ["Most slide",fmt(item.slip_um/1000,3)+" mm"]]);
    body+='<p class="micro">Common tilt '+fmt(bound.tilt_deg,3)+'°. Steady, supported without rotation, '+
      (bound.guided_gf===null?"this load is infeasible.":"the best possible worst error is "+fmt(bound.guided_gf,3)+" gf.")+
      ' The height and slide tests include the repeat without a step.</p>';
    body+=packets.has(tag)?'<p>'+sectionLink("#replay/"+tag,"Replay this lift")+'</p>':
       '<p>'+jump("../../../revc/force/evidence/"+(chip==="arm"?"take_precision_cases":"clock_lift_cases")+".csv","Open the trial table")+'</p>';
    html("trialDetail",body);
    toggle("gridTrials",picked);
  }
  function draw(){
    const board=$("gridTrials");
    board.innerHTML='<small>Case →</small>'+hands.map(id=>"<small>"+id+"</small>").join("");
    for(const [level,mu] of sequence){
      const row=study.matrix[chip].filter(v=>v.level_N===level && v.mu===mu);
      check(row.length===12,"Incomplete set of lifts");
      const label=document.createElement("strong");
      label.innerHTML=level+' N <i>μ '+fmt(mu)+'</i>';
      board.append(label);
      for(const item of row){
        const [key,glyph,title]=trialClass(item);
        const el=document.createElement("button");
        el.type="button";
        el.dataset.id=item.index;
        el.value=trialId(item.index,item);
        el.textContent=glyph;
        el.className=key;
        el.setAttribute("aria-label","Case "+item.index+", "+level+" N, friction "+fmt(mu)+". "+title);
        el.onclick=()=>{picked=el.value;info();};
        board.append(el);
      }
    }
    info();
  }
  buttons("matrixBar",chips,chip,v=>{chip=v;draw();});
  draw();
}

// A horizontal force x suffices to describe every balanced grip with
// these two point contacts. Intersect the six half lines n>=0 and
// -mu*n <= shear <= mu*n with 0<=x<=8, then minimize worst error.
function balance(mass,angle,grip,mu) {
  const a=angle*Math.PI/180,c=Math.cos(a),s=Math.sin(a),y=.5*mass*GF;
  let lower=0,upper=8;
  const restrict=(slope,constant)=>{
    if(Math.abs(slope)<1.e-12){
      if(constant>1.e-11)upper=-1;
    }else if(slope>0)upper=Math.min(upper,-constant/slope);
    else lower=Math.max(lower,-constant/slope);
  };
  for(const sign of [1,-1]){
    const u=sign*s;
    restrict(-c,-u*y);
    restrict(-u-mu*c,(c-mu*u)*y);
    restrict(u-mu*c,(-c-mu*u)*y);
  }
  const bound=Math.abs(mass*s)/2;
  const tolerance=Math.asin(Math.min(1,.5/mass))*180/Math.PI;
  if(lower>upper+1.e-10)return {ok:false,bound,tolerance};
  const x=clamp(grip/c,lower,upper);
  const left=x*c+y*s,right=x*c-y*s;
  const best=Math.max(Math.abs(left-grip),Math.abs(right-grip))/GF;
  return {ok:true,bound,x,y,left,right,best,tolerance,lower,upper};
}
function geometryDiagram(mass,angle,a){
  const sin=Math.sin(angle*Math.PI/180),cos=Math.cos(angle*Math.PI/180);
  const span=61*cos;
  const arrow=(x,y,u,v,tint)=>{
    const length=Math.hypot(u,v);
    if(length<.02)return "";
    const t=Math.atan2(v,u)*180/Math.PI;
    const r=Math.min(8,.37*length);
    return '<g transform="translate('+x+' '+y+') rotate('+t+')" fill="var(--'+tint+')">'+
      '<rect y="-1.6" height="3.2" width="'+(length-.7*r)+'" rx="1.5"/>'+
      '<path d="M'+length+' 0l-'+r+' '+(r*.67)+'v-'+(r*1.34)+'Z"/></g>';
  };
  let shapes='<rect x="'+(148-span)+'" y="40" width="'+(span*2)+'" height="168" rx="4" transform="rotate('+
      (-angle)+' 148 124)" fill="var(--amber)" stroke="var(--seen)" stroke-width="1.6"/>'+
    '<path d="M42 124H254M87 19V220M209 19V220" stroke="var(--soft)" stroke-dasharray="4 6" opacity=".68"/>'+
    '<circle cx="148" cy="124" r="5" fill="var(--seen)"/>';
  for(const k of [1,-1]){
    const cx=148-k*61;
    shapes+='<g transform="translate('+cx+' 124) rotate('+(-angle)+') scale('+k+' 1)">'+
      '<path d="M-53 -13H-25L-13 -7V7L-25 13H-53Z" fill="var(--shell)" stroke="var(--joint)" stroke-width="1.4"/>'+
      '<rect x="-14" y="-27" width="14" height="54" rx="5" fill="var(--joint)"/>'+
      '<circle r="4" fill="var(--true)"/></g>';
    if(a.ok){
      const n=k===1?a.left:a.right;
      const q=a.y*cos-k*a.x*sin;
      shapes+=arrow(cx,124,k*cos*n*6,-k*sin*n*6,"true")+arrow(cx,124,-sin*q*6,-cos*q*6,"navy");
    }
  }
  shapes+=arrow(148,124,0,mass*GF*6,"seen");
  const label=(x,y,word,tint)=>'<text x="'+x+'" y="'+y+'" text-anchor="middle" font-size="13.5" fill="var(--'+tint+')">'+clean(word)+'</text>';
  shapes+=label(148,17,fmt(angle,2)+"°","ink")+label(148,241,"Weight  "+fmt(mass*GF)+" N","seen");
  if(a.ok)shapes+=label(53,74,fmt(a.left,3)+" N","true")+label(243,74,fmt(a.right,3)+" N","true");
  const alt=a.ok?"Normal force on left "+fmt(a.left,3)+" N, right "+fmt(a.right,3)+" N.":"Grip cannot support this mass.";
  html("angles",'<svg viewBox="0 0 296 252" role="img" aria-label="'+clean(alt)+'">'+shapes+'</svg>'+
    '<p class="micro" style="text-align:center">'+(a.ok?"Green pushes into the face. Blue acts along it.":"No static grip at this tilt.")+'</p>');
}
function geometry() {
  const fields=["mass","angle","grip","mu"];
  const presets=[[360,1,4,.55],[360,.04,4,.55],[360,0,3,.45],[660,12,4,.38]];
  function calculate(){
    const values=fields.map(id=>$(id).valueAsNumber);
    const [m,a,f,u]=values;
    fields.forEach((name,i)=>{ $(name+"V").value=[fmt(m,0)+" g",fmt(a)+"°",fmt(f)+" N",fmt(u)][i]; });
    toggle("examples",presets.findIndex(p=>p.every((n,i)=>n===values[i])));
    const r=balance(...values);
    geometryDiagram(m,a,r);
    const text=!r.ok?"No static grip":fmt(r.best,r.best<10?3:2)+" gf";
    const explanation=!r.ok?"Even the full 8 N horizontal allowance cannot hold the mass with this friction and tilt.":
      (r.best>.2500000001?"At least one finger has to miss the ±0.25 gf band.":"Both contacts can fit the ±0.25 gf band in static balance.")+
      (r.best>r.bound+1.e-6?" The traction or drive limit forces an extra "+fmt(r.best-r.bound,3)+" gf of error.":" Gravity sets this limit.");
    const measuresList=[["From tilt alone",fmt(r.bound,3)+" gf"],["Necessary tilt limit¹",fmt(r.tolerance,3)+"°"]];
    if(r.ok)measuresList.push(["Inward drive each",fmt(r.x,3)+" N"]);
    html("equilibrium",'<div class="eyebrow">Best worst error</div><strong class="big'+
      (!r.ok||r.best>.2500000001?" bad":"")+'">'+text+'</strong><p>'+explanation+'</p>'+list(measuresList)+
      '<p class="micro">¹ To stay within ±0.25 gf if traction permits. The dynamic trials below also include tapered objects.</p>');
  }
  buttons("examples",[[0,"1° tilt"],[1,"Aligned"],[2,"Slippery"],[3,"Too heavy"]],0,j=>{
    fields.forEach((name,i)=>{$(name).value=presets[j][i];});calculate();
  });
  for(const name of fields)$(name).oninput=calculate;
  calculate();
}
function reorientation(){
  const trials=study.orientation.filter(r=>r.level_N===4.5);
  const count=(method,property="complete")=>sum(trials.filter(a=>a.strategy===method).map(a=>a[property]));
  const batch=trials.filter(r=>r.strategy==="same");
  check(batch.length===24 && trials.length===6*batch.length,"wrong alignment trial population");
  html("orientation",'<h3>Would turning the object help?</h3><p>In 24 simulated 4.5 N grips, '+
    count("same")+" passed without reorientation. Repeating the pickup after estimating the tilt from lateral motion gave "+
    count("tracked")+". Exact knowledge of tilt gave "+count("ideal")+
    ". These totals also require acceptable scans. The test resets the object between attempts and assumes a positioning fixture. The next test releases the guide and lets the block turn.</p>");
  const kinds=[["same","Original pose"],["inferred","Grip readings alone"],["tracked","Add lateral scale"],
    ["missed","Lose two scale counts"],["fixture","Fixed 0.04° residual"],["ideal","Remove common tilt"]];
  const display=kinds.map(([k,label])=>bar(label,count(k)/24,count(k)+" / 24",k==="ideal"?"navy":"true")).join("");
  const filtered=trials.filter(r=>r.strategy==="tracked");
  const err=filtered.map(a=>Math.abs(a.remaining_deg));
  html("turns",'<div>'+display+'</div><div><h3>Watch the object move sideways</h3><p>The fingertips close differently if the two faces are misaligned. An extra scale tracks the centre during three small shifts and helps separate real tilt from object motion.</p>'+
    '<p>With the scale, the median residual tilt was '+fmt(median(err),3)+"°, the worst "+fmt(maximum(err),3)+
    "°. Of "+count("tracked","full_both")+" runs passing the loaded criteria, "+count("tracked")+" also passed the scan requirements.</p>"+
    '<p>Each bar tests the same 24 combinations and a matched run that omits the 1 gf change. The last two bars assume angle knowledge unavailable to the controller. '+jump("ALIGNMENT.md","Read the pose experiment")+"</p></div>");
}


function activeBalance(){
  const all=study.turning.trials;
  const cost=study.turning.costs;
  const entries=[
    ["locked","Fixed fingers","fixed","Keep both fingers at equal height while both still adjust pressure."],
    ["search","Marks + weight correction","marked","Read two marks set to the true starting angle. Steer toward a small tilt to offset the difference in vertical load."],
    ["angle","Marks + aim for level","marked","Use the same two calibrated marks. Aim straight up even if the two fingers support different loads."],
    ["wound","Marks + wound coil","wound","Use the marked object. Replace the catalogue motor with a custom winding at different temperatures."],
    ["search_prior","Scan + measure change","scan","Estimate starting tilt from a scan. The two marks only give the change in angle afterward."],
    ["live","Scan + texture","track_coarse","Read surface motion with two trackers. Include guide friction, extra delay and a coarser slide sensor."],
    ["copper","Texture + wound coil","copper","Try the custom winding on the slide with guide friction and two trackers."],
    ["dim2","One reading 2% low","track_coarse","Reduce the sensitivity of the right tracker by 2%. The scan remains unchanged."],
    ["sum_error","Accumulating error","track_coarse","Add an independent 2 µm standard deviation to the motion accumulated at each 8 ms update."]
  ];
  let chosen="search";
  function render(place){
    const options=entries.filter(([id])=>place==="centre"||["locked","search","angle"].includes(id));
    if(!options.some(([id])=>id===chosen))chosen="search";
    const panel=id=>all.filter(q=>q.law===id&&q.body===place);
    const base=panel("locked");
    const key=x=>x.seed+"_"+x.index;
    const pass=a=>sum(a.map(r=>r.complete));
    function pick(id) {
      chosen=id;
      const rows=panel(id);
      const vals=rows.map(q=>q.individual_gf),before=base.map(q=>q.individual_gf);
      const wins=sum(vals.map((v,i)=>Number(v<before[i])));
      const errorTerm=(set,k)=>fmt(median(set.map(q=>Math.abs(q[k]))),3);
      const diagnose=(name)=>errorTerm(base,name)+" → "+errorTerm(rows,name)+" gf";
      const worst=rows[vals.indexOf(maximum(vals))];
      const a=worst.common_gf, b=worst.half_gf;
      check(Math.abs(Math.abs(a)+Math.abs(b)-worst.individual_gf)<1.e-6,"Unexplained force imbalance");
      const distinction=id==="locked" ? "" :
        '<p>At the worst instant of each lift, compare the middle values for fixed fingers and this design.</p>'+
        list([["Error in mean force",diagnose("common_gf")],["Half the gap between fingers",diagnose("half_gf")]]);
      const [_,label,kit,text]=entries.find(t=>t[0]===id);
      const bill=cost[kit];
      const parts=id==="locked"?"Estimated pair "+money(bill.allocated_USD)+".":
        "Estimated addition "+money(bill.stage_USD)+" and "+fmt(bill.stage_g,0)+" g per pair.";
      html("heldLevel","<h3>"+clean(label)+"</h3><p>"+clean(text)+"</p>"+
        list([["Lifted within limits",sum(rows.map(q=>q.held))+" / 24"],["All checks",pass(rows)+" / 24"],
            ["Median worst error",fmt(median(vals),3)+" gf"],["Largest error",fmt(maximum(vals),3)+" gf"]])+
        '<p>'+(id==="locked"?"":wins+" of 24 had less error than with fixed fingers. ")+parts+'</p>'+
        distinction+'<p class="micro">Largest miss in this group · case '+worst.index+
          (worst.seed===6479483?" in the first set":" in the second set")+
          '. The left finger missed by '+signed(a+b,3)+' gf and the right by '+signed(a-b,3)+
          ' gf at the same instant. Their mean missed by '+signed(a,3)+' gf.</p>');
    }
    const bars=options.map(([id,label])=>{
      const rows=panel(id);
      check(rows.length===24 && rows.every((r,i)=>key(r)===key(base[i])),"Mismatched block");
      return bar(label,pass(rows)/24,pass(rows)+" / 24",id==="locked"?"navy":"true");
    });
    const side=place==="centre"?"Centred":place==="left"?"Left":"Right";
    html("postures",'<div class="eyebrow">'+side+' · complete lifts</div>'+bars.join("")+
       '<p class="micro">Both fingers must make the 1 gf change and stay within 0.25 gf of the requested force. The block must clear 18 mm and slide less than 0.1 mm. '+(place==="centre"?"":"Only the marked setup ran with the shifted mass.")+'</p>');
    select("methodTilt",options,chosen,pick);
    pick(chosen);
  }
  buttons("centre",[["left","1 mm left"],["centre","Centre"],["right","1 mm right"]],"centre",render);
  render("centre");
}
