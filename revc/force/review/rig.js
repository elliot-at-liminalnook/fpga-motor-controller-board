// Within each schematic motion follows a recorded quantity. The labels
// report its actual value. These are not dimensioned assembly drawings.
const SVG_NS="http://www.w3.org/2000/svg";
function rigSvg(inner) {
  return '<svg xmlns="'+SVG_NS+'" viewBox="0 0 252 212" fill="none" stroke-linecap="round" stroke-linejoin="round">'+
    '<defs><linearGradient id="metal" x1="0" x2="1" y1="0" y2="0">'+
    '<stop stop-color="var(--shell)"/><stop offset=".42" stop-color="var(--shellHi)"/>'+
    '<stop offset="1" stop-color="var(--case)"/></linearGradient>'+
    '<pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse"><path d="M0 8L8 0" stroke="var(--line)" stroke-width="1.3"/></pattern>'+
    '<pattern id="groove" width="5" height="6" patternUnits="userSpaceOnUse"><path d="M0 3H5" stroke="var(--bg)" stroke-width="1.2" opacity=".4"/></pattern>'+
    '<g id="pin"><circle r="10" fill="var(--joint)"/><circle r="6" fill="var(--shellHi)"/><circle r="2.6" fill="var(--joint)"/></g></defs>'+
    inner+'</svg>';
}
function plinth(y) {
  return '<g transform="translate(0 '+y+')"><rect x="14" y="0" width="224" height="12" fill="url(#hatch)"/>'+
     '<path d="M13 0H239" stroke="var(--joint)" stroke-width="2"/></g>';
}
function jaws(){
  const finger='<path d="M42 14H66V57L76 67V115L64 123H51L35 107V34Z" fill="url(#metal)" stroke="var(--joint)" stroke-width="1.6"/>'+
    '<path d="M48 35H59V55L67 61V105L59 111H50L43 104Z" fill="var(--shell)" stroke="var(--case)"/>'+
    '<path d="M58 69V95" stroke="var(--joint)" stroke-width="5"/><use href="#pin" x="55" y="24"/><use href="#pin" x="55" y="103"/>'+
    '<rect x="70" y="76" width="13" height="37" rx="2" fill="var(--true)" stroke="var(--true)"/>'+
    '<path d="M82 69Q87 67 89 72V116Q87 122 81 118H78V69Z" fill="var(--joint)"/>'+
    '<rect x="79" y="70" width="10" height="48" rx="2" fill="url(#groove)"/>'+
    '<path class="push" d="M20 94H36M29 87L36 94L29 101" stroke="var(--true)" stroke-width="3"/>';
  return rigSvg(plinth(193)+'<g id="load">'+
    '<rect x="89" y="97" width="74" height="96" rx="4" fill="var(--amber)" stroke="var(--seen)" stroke-width="1.7"/>'+
    '<path d="M94 105H158M94 184H158" stroke="var(--seen)" stroke-width="1.4" opacity=".45"/>'+
    '<circle cx="126" cy="145" r="13" stroke="var(--seen)" stroke-width="1.4"/>'+
    '<path d="M116 145H136M126 135V155" stroke="var(--seen)" stroke-width="1.4"/></g>'+
    '<g id="wrist"><path d="M94 -45H158V8H94Z" fill="url(#metal)" stroke="var(--case)" stroke-width="1.5"/>'+
    '<rect x="24" y="5" width="204" height="38" rx="11" fill="var(--case)" stroke="var(--joint)" stroke-width="1.6"/>'+
    '<rect x="33" y="14" width="186" height="20" rx="9" fill="var(--fog)" stroke="var(--joint)" stroke-width="1.2"/>'+
    '<path d="M79 24H173" stroke="var(--joint)" stroke-width="4"/>'+
    '<g id="jawL">'+finger+'</g><g id="jawR">'+finger+'</g></g>');
}
function tool(){
  return rigSvg(plinth(192)+
    '<g id="housing"><path d="M94 -24H158V32H94Z" fill="url(#metal)" stroke="var(--joint)" stroke-width="1.5"/>'+
    '<rect x="66" y="12" width="120" height="32" rx="5" fill="var(--case)" stroke="var(--joint)" stroke-width="1.5"/>'+
    '<path d="M75 43V123H93V56H159V123H177V43" fill="url(#metal)" stroke="var(--joint)" stroke-width="1.8"/>'+
    '<path d="M93 62H111V112H93ZM141 62H159V112H141Z" fill="var(--amber)" stroke="var(--seen)" stroke-width="1.6"/>'+
    '<path d="M100 69V105M150 69V105" stroke="var(--seen)" stroke-width="3" stroke-dasharray="2 4"/>'+
    '<use href="#pin" x="85" y="28"/><use href="#pin" x="167" y="28"/>'+
    '<path d="M66 123H99M153 123H186" stroke="var(--joint)" stroke-width="4"/></g>'+
    '<path id="flexL" stroke="var(--true)" stroke-width="3"/><path id="flexR" stroke="var(--true)" stroke-width="3"/>'+
    '<g id="probeFace"><rect x="116" y="85" width="20" height="73" fill="url(#metal)" stroke="var(--joint)" stroke-width="1.4"/>'+
    '<rect x="99" y="143" width="54" height="17" rx="3" fill="var(--case)" stroke="var(--joint)" stroke-width="1.6"/>'+
    '<path d="M108 160H144L130 190Q126 194 122 190Z" fill="var(--joint)"/>'+
    '<path d="M98 164H154" stroke="var(--true)" stroke-width="3"/></g>'+
    '<path d="M29 192H223" id="probePush" stroke="var(--true)" stroke-width="3.5"/>');
}
function jig(clamped,hasTrim) {
  const aux=hasTrim?
    '<path d="M112 57H140V125H112Z" fill="var(--amber)" stroke="var(--seen)" stroke-width="2"/>'+
    '<path d="M119 62V120M133 62V120" stroke="var(--seen)" stroke-width="3.5" stroke-dasharray="1 4"/>':"";
  return rigSvg('<rect x="15" y="47" width="80" height="88" rx="12" fill="url(#metal)" stroke="var(--joint)" stroke-width="1.6"/>'+
    '<circle cx="55" cy="91" r="29" fill="var(--joint)"/><circle cx="55" cy="91" r="23" fill="var(--fog)"/>'+
    '<g id="rotor"><path d="M55 91L55 74" stroke="var(--true)" stroke-width="5"/><circle cx="55" cy="91" r="8" fill="var(--joint)"/></g>'+
    '<path d="M95 80H170V102H95" fill="var(--shell)" stroke="var(--joint)" stroke-width="1.6"/>'+aux+
    (clamped?'<path d="M147 74H201V108H147Z" fill="url(#metal)" stroke="var(--joint)" stroke-width="1.5"/>'+
      '<path d="M158 61H186V121H158Z" fill="var(--joint)"/><use href="#pin" x="172" y="91"/>':
       '<path d="M148 80V102M156 80V102" stroke="var(--case)" stroke-width="2"/>'+
       '<g id="tip"><rect x="168" y="61" width="10" height="60" rx="2" fill="var(--true)"/>'+
       '<rect x="177" y="61" width="13" height="60" rx="4" fill="var(--joint)"/></g>')+
    '<rect x="190" y="39" width="34" height="104" rx="3" fill="var(--case)" stroke="var(--joint)" stroke-width="1.6"/>'+
    '<rect x="224" y="22" width="15" height="138" fill="url(#hatch)"/><path d="M224 22V160" stroke="var(--joint)" stroke-width="2"/>'+
    '<path d="M25 179H224" stroke="var(--line)" stroke-width="2"/>'+
    '<path id="forceArc" stroke="var(--true)" stroke-width="6"/><circle id="forceDot" cy="179" r="5" fill="var(--true)"/>');
}

function translate(id,x,y) {
  $(id).setAttribute("transform","translate("+x+" "+y+")");
}
let readVals,rigType;
function startRig() {
  const o=packet.origin;
  let description,title;
  if(group==="lift"||group==="cycle"||group==="level"){
    rigType="jaws";title=fmt(o.mass,0)+" g object · front view";
    html("machine",jaws());
    readVals=[["Hand height","arm",2,"mm"],["Block height","height",2,"mm"],
      ["Left force","delivered",2,"gf"],["Right force","other",2,"gf"]];
    description="Hand and block heights share one scale. The drawing omits tilt and side travel.";
    if(group==="level"){
      readVals=[["Face tilt","tilt",3,"°"],["Slide","slide",3,"mm"],
        ["Left force","delivered",3,"gf"],["Right force","other",3,"gf"]];
      description="Positive slide raises the right finger and lowers the left. Tilt and slide are shown at 6×. Both heights use one scale. Side drift is omitted.";
    }
  }else if(group==="probe"){
    rigType="tool";title="Spring probe · side view";
    html("machine",tool());
    readVals=[["Air gap","gap",2,"µm"],["Spring bend","bend",2,"µm"],["Peak in frame","high",4,"gf"],
      ["Coil drive","coil",3,"mA"]];
    description="The drawing magnifies the air gap and spring motion. The peak includes the faster contact calculation.";
  }else{
    const clamp=group==="wave" && o.setting==="clamp";
    rigType=clamp?"locked":"servo";
    title=clamp?"Locked motor":"One finger · fixed surface";
    html("machine",jig(clamp,group==="rapid" && o.setting!=="main"));
    readVals=[["Motor current","motor",3,"A"],["Tracking error","error",3,"gf"]];
    if(group==="rapid") {
      if(o.setting!=="main")readVals.push(["Trim current","coil",3,"mA"]);
      readVals.push(["Peak in frame","high",3,"gf"]);
    }
    description=clamp?"The original fixture locks the shaft. The bar shows its equivalent force at a 35 mm radius.":
      "The bar shows delivered force relative to the initial hold. The small stroke is exaggerated.";
  }
  show("schematicTitle",title);show("schemeNote",description);
  html("readings",readVals.map(([label],i)=>'<dt>'+label+'</dt><dd id="reading'+i+'"></dd>').join(""));
}
function moveRig(i) {
  const o=packet.origin;
  for(const [j,[,k,places,unit]] of readVals.entries()){
    let n=k==="error"?data.delivered[i]-data.requested[i]:data[k][i];
    if(k==="gap")n=Math.max(0,n);
    show("reading"+j,fmt(n,places)+" "+unit);
  }
  if(rigType==="jaws"){
    const a=data.delivered[i]>0,b=data.other[i]>0;
    translate("load",0,-1.95*data.height[i]);
    translate("wrist",0,44-1.95*data.arm[i]);
    const move=data.slide?1.95*6*data.slide[i]:0;
    if(data.tilt)$("load").setAttribute("transform","translate(0 "+(-1.95*data.height[i])+") rotate("+(-6*data.tilt[i])+" 126 145)");
    translate("jawL",a?0:-12,move);
    $("jawR").setAttribute("transform","translate("+(b?252:264)+" "+(-move)+") scale(-1 1)");
    $("jawL").querySelector(".push").style.opacity=a?"1":"0";
    $("jawR").querySelector(".push").style.opacity=b?"1":"0";
  }else if(rigType==="tool"){
    const nose=-34*Math.tanh(Math.max(0,data.gap[i])/60);
    const bend=18*Math.tanh(data.bend[i]/50);
    const y=nose+bend;
    translate("housing",0,y);translate("probeFace",0,nose);
    for(const [id,x,sign] of [["flexL",82,1],["flexR",170,-1]]){
      $(id).setAttribute("d","M"+x+" "+(123+y)+"q"+(10*sign)+" 0 "+(14*sign)+" "+(15-bend)+
          "t"+(15*sign)+" 12");
    }
    $("probePush").setAttribute("opacity",Math.min(1,data.delivered[i]/o.target));
  }else{
    const frac=Math.tanh((data.delivered[i]-o.level/GF)/((o.step||2.0394)*1.3));
    const x=124+92*frac;
    $("forceArc").setAttribute("d","M124 179H"+x);
    $("forceDot").setAttribute("cx",x);
    if(rigType==="servo" && group==="rapid"){
      $("rotor").setAttribute("transform","rotate("+70*Math.tanh((data.travel[i]-data.travel[0])/.01)+" 55 91)");
      translate("tip",2*frac,0);
    }
  }
}
