// All studies and excerpts are embedded locally by report.py.
const $ = id => document.getElementById(id);
const check = (p, label) => { if (!p) throw Error(label); };
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const GF = 0.00980665;
const fmt = (x, n = 2) => {
  const y = Math.abs(x) < 0.5 * 10 ** -n ? 0 : x;
  return y.toFixed(n).replace(/^-/, "−");
};
const money = (x, places=0) => "$" + x.toLocaleString("en-US", {minimumFractionDigits:places, maximumFractionDigits:places});
const signed = (x, n = 2) => (x > 0 ? "+" : "") + fmt(x,n);
const clean = str => String(str).replaceAll("&","&amp;").replaceAll("<","&lt;")
    .replaceAll(">","&gt;").replaceAll('"',"&quot;").replaceAll("'","&#39;");
const show = (id, value) => { $(id).textContent = value; };
const html = (id, value) => { $(id).innerHTML = value; };
const jump = (href,label) => '<a href="' + clean(href) + '">' + clean(label) + '</a>';
const sum = v => v.reduce((a,b) => a+b,0);
const median = values => {
  const sorted = values.slice().sort((a,b)=>a-b), n = sorted.length;
  check(n>0, "No cases");
  return (sorted[(n-1)>>1]+sorted[n>>1])/2;
};
const maximum = (v, a=0,b=v.length) => {
  let ans=-Infinity;
  for (let i=a;i<b;i++) ans = Math.max(ans,v[i]);
  return ans;
};
const minimum = (v,a=0,b=v.length) => {
  let ans=Infinity;
  for (let i=a;i<b;i++) ans = Math.min(ans,v[i]);
  return ans;
};
function measures(rows) {
  return rows.map(([label, val])=>'<dt>'+clean(label)+'</dt><dd>'+clean(val)+'</dd>').join("");
}
const list = rows => '<dl class="measures">' + measures(rows) + '</dl>';
const sectionLink = (href,label) => '<a class="plain" href="'+clean(href)+'">'+clean(label)+' ↗</a>';

function message(err) {
  $("failure").hidden = false;
  show("failure","The experiment could not be displayed. "+err.message+". See the written findings and evidence tables below.");
}
window.addEventListener("error", e=>message(e.error || {message:e.message}));
const study = JSON.parse($("findings").textContent);
const records = JSON.parse($("replays").textContent);
const families = new Map();
const packets = new Map();
for (const [group,entries] of Object.entries(records)) {
  for (const row of entries) {
    check(!packets.has(row.name),"Duplicate replay");
    families.set(row.name,group);
    packets.set(row.name,row);
  }
}

function options(entries) {
  return entries.map(([k,label])=>'<option value="'+clean(k)+'">'+clean(label)+'</option>').join("");
}

function select(id, entries, active, fn) {
  const el = $(id);
  el.innerHTML = options(entries);
  el.value = String(active);
  check(el.selectedIndex !== -1, "Unknown option for " + id);
  el.onchange = () => fn(el.value);
}

function pressed(el,on) {
  el.setAttribute("aria-pressed", String(on));
}
function toggle(id, k) {
  for(const button of $(id).querySelectorAll("button")) pressed(button,button.value===String(k));
}
function buttons(id, entries, value, fn) {
  const el = $(id);
  el.replaceChildren();
  for(const [k,label] of entries) {
    const button = document.createElement("button");
    button.type="button";
    button.value=String(k);
    button.textContent=label;
    pressed(button,String(k)===String(value));
    button.onclick=()=>{
      toggle(id,k);
      fn(k);
    };
    el.append(button);
  }
}
function bar(label,w,note,color="true") {
  return '<div class="barRow"><div class="barLabel"><span>'+clean(label)+'</span><b>'+clean(note)+'</b></div>'+
     '<div class="track" aria-hidden="true"><i style="width:'+clamp(100*w,0,100)+'%;background:var(--'+color+')"></i></div></div>';
}

// Undo integer first differences and runs. report.py separately checks
// every decoded sample against its original quantized SHA-256 digest.
function decode(item,n) {
  const raw=atob(item.data);
  const y=new Float64Array(n);
  let run=false,j=0,amount=0,u=0,k=0;
  for(let i=0;i<raw.length;i++){
    const b=raw.charCodeAt(i);
    u+=(b&127)*2**k;
    if(b&128){ k+=7; check(k<49,"Corrupt signal length"); continue; }
    if(run){
      check(u>=1 && j+u<=n,"Invalid run");
      y.fill(amount/item.scale,j,j+u);
      j+=u;
      run=false;
    }else if(u===0){
      run=true;
    }else{
      amount+=u%2?(u+1)/2:-u/2;
      check(Number.isSafeInteger(amount) && j<n,"Data out of bounds");
      y[j++]=amount/item.scale;
    }
    k=u=0;
  }
  check(!run && !k && j===n,"Missing signal samples");
  return y;
}

const channelUnits={
  paired:"gf", shade:"gf", requested:"gf", delivered:"gf", sensed:"gf", goal:"gf",
  height:"mm", arm:"mm", slip:"mm", travel:"mm", motor:"A", coil:"mA", bend:"µm",
  tilt:"°", rotation:"°", optic:"°", aim:"°", slide:"mm", current:"mA",
  housing:"µm", gap:"µm", shoulder:"A", joint:"count", raw:"gf", high:"gf", low:"gf"
};
const prefs={side:"left",unit:"gf",second:{},chosen:{},view:{level:"error"}};
let data,group,packet,epoch=0;
function signals(row) {
  const y={};
  for(const [key,v] of Object.entries(row.channels)) y[key]=decode(v,row.n);
  check(y.requested && y.delivered && y.sensed,"Incomplete replay");
  return y;
}
function series(id,label,color,dash="",precision=2,source=data[id],unit=channelUnits[id]){
  check(source && source.length===packet.n && unit, "Missing series "+id);
  return {id,label,color,dash,precision,values:source,unit};
}
function paired(left,right) {
  if(prefs.side==="left")return left;
  if(prefs.side==="right")return right;
  return left.map((v,i)=>(v+right[i])/2);
}
function seriesLabel(s,t) {
  return fmt(s.values[t],s.precision)+" "+s.unit;
}
