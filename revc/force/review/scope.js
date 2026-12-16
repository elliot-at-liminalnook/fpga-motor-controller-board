// A scrubber works in controller frames. Never spline measured samples.
// Draw a static bitmap once per scale change. The moving cursor is cheap.
const screen = $("signals");
const surface = document.createElement("canvas");
let plot = null, playId=0, seriesA=[], seriesB=[], slices=[], sliceName="", t0=0, t1=0, t=0;
let events=[], band=null;
let stopped=true;
function color(name) {
  return getComputedStyle(document.documentElement).getPropertyValue("--"+name).trim();
}
function ticks(lo,hi,n) {
  const gap=(hi-lo)/n;
  const p=10**Math.floor(Math.log10(gap));
  const step=p*[1,2,2.5,5,10].find(v=>v*p>=gap*.999999);
  let places=0;
  while(places<7 && Math.abs(step*10**places-Math.round(step*10**places))>1.e-7)places++;
  const a=Math.ceil(lo/step-1.e-8), b=Math.floor(hi/step+1.e-8);
  const marks=[];
  for(let i=a;i<=b;i++)marks.push([step*i,fmt(step*i,places)]);
  return marks;
}

function lane(entries,upper,lower,n,target,shadow) {
  let lo=Infinity,hi=-Infinity;
  for(const v of entries.map(x=>x.values).concat(shadow||[])){
    lo=Math.min(lo,minimum(v,t0,t1+1));
    hi=Math.max(hi,maximum(v,t0,t1+1));
  }
  const mid=.5*(lo+hi),half=Math.max(.56*(hi-lo),.5*10**(-entries[0].precision));
  const l=mid-half,u=mid+half;
  const marks=ticks(l,u,n);
  const py=v=>upper+(lower-upper)*(u-v)/(u-l);
  return {entries,upper,lower,marks,py,target,shadow};
}

// Keep first, last, minimum and maximum in temporal order in each column.
function vertices(v,cols,visit) {
  const count=t1-t0+1;
  if(count<=cols*3){
    for(let i=t0;i<=t1;i++) visit(i,v[i]);
    return;
  }
  for(let k=0;k<cols;k++){
    const a=t0+Math.floor(k*count/cols), b=t0+Math.floor((k+1)*count/cols)-1;
    let low=a,high=a;
    for(let i=a+1;i<=b;i++){
      if(v[i]<v[low])low=i;
      if(v[i]>v[high])high=i;
    }
    visit(a,v[a]);
    const c=Math.min(low,high),d=Math.max(low,high);
    if(c>a && c<b)visit(c,v[c]);
    if(d>c && d<b)visit(d,v[d]);
    if(b>a)visit(b,v[b]);
  }
}

function drawLane(ctx,lane) {
  const {x,w,px,cols,xt}=plot;
  const {upper,lower,py,entries,marks,target,shadow}=lane;
  function line(x0,y0,x1,y1) {
    ctx.beginPath();ctx.moveTo(x0,y0);ctx.lineTo(x1,y1);ctx.stroke();
  }
  ctx.textAlign="right";ctx.textBaseline="middle";
  ctx.lineWidth=1;ctx.fillStyle=color("soft");
  for(const [v,label] of marks){
    ctx.strokeStyle=color(v===0?"line":"hair");
    line(x,py(v),w,py(v));ctx.fillText(label,x-8,py(v));
  }
  ctx.strokeStyle=color("hair");
  ctx.globalAlpha=.5;
  for(const [v] of xt)line(px(v/packet.tick),upper,px(v/packet.tick),lower);
  ctx.globalAlpha=1;
  ctx.save();ctx.beginPath();ctx.rect(x,upper-1,w-x,lower-upper+2);ctx.clip();
  if(target) {
    for(const [a,b] of target){
      ctx.fillStyle=color("true");ctx.globalAlpha=.085;
      ctx.fillRect(px(a),upper,px(b)-px(a),lower-upper);
    }
    ctx.globalAlpha=1;
  }
  if(shadow){
    const [lowerSeries,upperSeries]=shadow;
    ctx.fillStyle=color("true");ctx.globalAlpha=.18;
    ctx.beginPath();
    vertices(upperSeries,cols,(i,v)=>ctx.lineTo(px(i),py(v)));
    const path=[];
    vertices(lowerSeries,cols,(i,v)=>path.push([px(i),py(v)]));
    for(let i=path.length-1;i>=0;i--)ctx.lineTo(path[i][0],path[i][1]);
    ctx.closePath();ctx.fill();ctx.globalAlpha=1;
  }
  ctx.strokeStyle=color("line");ctx.setLineDash([4,4]);
  for(const [i] of events)line(px(i),upper,px(i),lower);
  ctx.lineJoin="round";
  // Give overlapping set points their own dashes on top of the result.
  for(const q of [...entries].sort((a,b)=>Number(!!a.dash)-Number(!!b.dash))){
    ctx.strokeStyle=color(q.color);
    ctx.lineWidth=q.dash==="dash"?1.55:q.dash==="dot"?1.65:2.05;
    ctx.lineCap=q.dash==="dot"?"round":"butt";
    ctx.setLineDash(q.dash==="dash"?[6,4]:q.dash==="dot"?[1.1,4]:[]);
    ctx.beginPath();
    let prev=null;
    vertices(q.values,cols,(i,v)=>{
      // The requested command holds until its next controller update.
      if(prev!==null && q.id==="requested" && v!==prev)ctx.lineTo(px(i),py(prev));
      ctx.lineTo(px(i),py(v));
      prev=v;
    });
    ctx.stroke();
  }
  ctx.restore();
}

function grid() {
  if(!packet || !seriesA.length || !seriesB.length)return;
  const ratio=clamp(window.devicePixelRatio||1,1,3);
  const {width,height}=screen.getBoundingClientRect();
  if(width<1||height<1)return;
  for(const c of [screen,surface]){
    c.width=Math.round(width*ratio);c.height=Math.round(height*ratio);
  }
  const ctx=surface.getContext("2d");
  ctx.scale(ratio,ratio);
  ctx.font='11.5px '+color("mono");
  const top=24,foot=height-26,split=top+.60*(foot-top);
  let highlights=null;
  if(group==="lift" || group==="level") {
    const {loaded,loadedEnd}=packet.markers;
    highlights=[loaded,loadedEnd,packet.n].map(i=>[i-900,i]);
  }else if(group==="wave")highlights=[[packet.markers.late,packet.n]];
  else if(group==="probe")highlights=[[packet.markers.hold,packet.markers.release]];
  const visible=seriesA.filter(s=>s.id!=="sensed" || $("estimateOn").checked);
  const lanes=[lane(visible,top,split-9,height<260?4:5,highlights,band),
               lane(seriesB,split+11,foot,3,null,null)];
  let widest=0;
  for(const l of lanes)for(const [,word] of l.marks)widest=Math.max(widest,ctx.measureText(word).width);
  const x=Math.ceil(widest)+10, w=width-12, cols=Math.max(1,Math.floor(w-x));
  const px=i=>x+cols*((i-t0)/(t1-t0));
  const xt=ticks(t0*packet.tick,t1*packet.tick,Math.max(2,Math.floor(cols/70)));
  plot={x,w,cols,px,xt,ratio,lanes,top,foot};
  for(const l of lanes)drawLane(ctx,l);
  ctx.textBaseline="middle";ctx.fillStyle=color("soft");
  ctx.textAlign="center";
  let last=-Infinity;
  for(const [v,label] of xt){
    const word=label+" ms",len=ctx.measureText(word).width;
    const m=clamp(px(v/packet.tick),len/2,width-len/2);
    if(m-len/2>=last+9){ctx.fillText(word,m,height-9);last=m+len/2;}
  }
  last=-Infinity;
  ctx.font="500 11.5px "+color("sans");
  ctx.fillStyle=color("level");
  for(const [i,label] of events.filter(e=>e[0]>=t0 && e[0]<=t1).sort((a,b)=>a[0]-b[0])){
    const len=ctx.measureText(label).width;
    const m=clamp(px(i),x+len/2-8,w+7-len/2);
    if(m-len/2>=last+8){ctx.fillText(label,m,10);last=m+len/2;}
  }
  screen.setAttribute("aria-label","Time from "+fmt(t0*packet.tick,2)+" to "+fmt(t1*packet.tick,2)+
    " milliseconds. "+lanes.map(l=>l.entries.map(s=>s.label+" in "+s.unit).join(", ")).join(". ")+
    ". The slider reports each sample.");
  crosshair();
}

function crosshair() {
  if(!plot)return;
  const ctx=screen.getContext("2d");
  ctx.clearRect(0,0,screen.width,screen.height);ctx.drawImage(surface,0,0);
  ctx.save();ctx.scale(plot.ratio,plot.ratio);
  const x=plot.px(t);
  ctx.beginPath();ctx.strokeStyle=color("ink");ctx.globalAlpha=.72;ctx.lineWidth=1;
  ctx.moveTo(x,plot.top-3);ctx.lineTo(x,plot.foot+3);ctx.stroke();
  ctx.globalAlpha=1;
  for(const l of plot.lanes)for(const s of l.entries){
    ctx.beginPath();ctx.arc(x,l.py(s.values[t]),3.7,0,2*Math.PI);
    ctx.fillStyle=color(s.color);ctx.fill();
    ctx.lineWidth=1.1;ctx.strokeStyle=color("paper");ctx.stroke();
  }
  ctx.restore();
}

function legend(id,items) {
  html(id,items.map((s,i)=>'<span><i aria-hidden="true" class="'+s.dash+'" style="color:var(--'+s.color+
       ')"></i><small>'+clean(s.label)+'</small><b id="'+id+i+'"></b></span>').join(""));
}
function at(frame) {
  t=clamp(Math.round(frame),t0,t1);
  $("cursor").value=t;
  const stamp=fmt(t*packet.tick,2)+" ms";
  show("time",stamp);
  $("cursor").setAttribute("aria-valuetext",stamp+". "+seriesA.map(s=>s.label+" "+seriesLabel(s,t)).join(", "));
  seriesA.forEach((s,i)=>show("traceLegend"+i,seriesLabel(s,t)));
  seriesB.forEach((s,i)=>show("secondLegend"+i,seriesLabel(s,t)));
  crosshair();
  moveRig(t);
}
function stop() {
  stopped=true;
  if(playId)cancelAnimationFrame(playId);
  playId=0;
  html("play",'<span aria-hidden="true">▶</span> Play');
  $("play").setAttribute("aria-label","Play selected interval");
}
function play() {
  if(!stopped){stop();return;}
  stopped=false;
  if(t===t1)at(t0);
  html("play",'<span aria-hidden="true">Ⅱ</span> Pause');
  $("play").setAttribute("aria-label","Pause playback");
  let frame=t,mark=performance.now();
  function next(now){
    if(stopped)return;
    frame+=Math.max(0,now-mark)*Number($("speed").value)/packet.tick;
    mark=now;
    at(frame);
    if(t>=t1){stop();return;}
    playId=requestAnimationFrame(next);
  }
  playId=requestAnimationFrame(next);
}

function windowOn(name,a,b,focus) {
  stop();sliceName=name;
  t0=clamp(Math.floor(a),0,packet.n-2);t1=clamp(Math.ceil(b),t0+1,packet.n-1);
  t=clamp(Math.round(focus),t0,t1);
  $("cursor").min=t0;$("cursor").max=t1;
  toggle("windows",name);
  $("zoom").disabled=t1-t0<=20;
  grid();at(t);
}

function setWindow(key) {
  const part=slices.find(s=>s[0]===key);
  check(!!part,"Unknown time slice");
  windowOn(key,...part.slice(2));
}

function startScope() {
  $("estimateOn").onchange=()=>{
    $("traceLegend").classList.toggle("mutedRead",!$("estimateOn").checked);
    grid();
  };
  $("play").onclick=play;
  $("cursor").oninput=e=>{stop();at(Number(e.target.value));};
  $("zoom").onclick=()=>{
    const count=Math.max(20,Math.round((t1-t0)*.2));
    const a=clamp(t-Math.floor(count/2),t0,t1-count);
    windowOn("zoom",a,a+count,t);
  };
  let down=null;
  function point(e){
    const a=e.clientX-screen.getBoundingClientRect().left;
    at(t0+(a-plot.x)/plot.cols*(t1-t0));
  }
  screen.onpointerdown=e=>{
    if(!plot)return;
    stop();down=e.pointerId;screen.setPointerCapture(down);point(e);
  };
  screen.onpointermove=e=>{ if(e.pointerId===down)point(e); };
  screen.onpointerup=screen.onlostpointercapture=screen.onpointercancel=()=>{down=null;};
  new ResizeObserver(grid).observe($("traceArea"));
  matchMedia("(prefers-color-scheme:dark)").addEventListener("change",grid);
  document.addEventListener("visibilitychange",()=>{if(document.hidden)stop();});
}
