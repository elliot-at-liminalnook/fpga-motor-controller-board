// Use the same time mapping for every signal, including nonuniform sample gaps.
const byId = id => document.getElementById(id);
const fmt = (x, digits=2) => (Math.abs(x) < .5 * 10 ** -digits ? 0 : x).toFixed(digits).replace('-', '−');
const angle = q => q * (180 / Math.PI);
const color = c => 'var(--' + c + ')';
const txt = (id, v) => { byId(id).textContent = v; };
const setPressed = (id, v) => byId(id).setAttribute('aria-pressed', String(v));
const mark = (c, dash) => '<i class="mark" style="color:' + color(c) + ';border-top-style:' + (dash ? 'dashed' : 'solid') + '"></i>';
const assert = (valid, message) => { if (!valid) throw new Error(message); };

function nearest(rows, t) {
  let l=0, r=rows.length-1;
  while (l < r) {
    const j = (l+r) >> 1;
    if (rows[j].time < t) l=j+1;
    else r=j;
  }
  return l && Math.abs(rows[l-1].time-t) <= Math.abs(rows[l].time-t) ? l-1 : l;
}

function line(label, name, c='teal', digits=2, dash=false, step=false) {
  const read = typeof name === 'function' ? name : row => row[name];
  return {label, read, c, digits, dash, step};
}

function track(title, unit, series, options={}) {
  return {title, unit, series, ...options};
}

function ticks(low, high, intervals) {
  const raw=(high-low)/intervals;
  const mag=10 ** Math.floor(Math.log10(raw));
  const step=[1,2,2.5,5,10].find(x=>x*mag >= raw*(1-1e-10)) * mag;
  const places=Math.max(0, Math.ceil(-Math.log10(step))+1);
  const points=[];
  for (let i=Math.ceil(low/step);i<=Math.floor(high/step);i++) {
    points.push({at:i*step,text:String(+(i*step).toFixed(places)).replace('-', '−')});
  }
  return points;
}

function drawSignals(container, specs, rows, lo, hi, timeUnit, seek) {
  const start = rows[lo].time, end = rows[hi].time;
  assert(end > start, 'Empty scope interval');
  container.replaceChildren();
  const width = Math.round(container.clientWidth);
  const left=47, right=17, span=width-left-right;
  const x=t=>left+(t-start)*span/(end-start);
  const go = e => {
    const box=e.currentTarget.getBoundingClientRect();
    const part=Math.min(1,Math.max(0,((e.clientX-box.left)*width/box.width-left)/span));
    seek(start+part*(end-start));
  };
  const update=[];
  for (const [j, spec] of specs.entries()) {
    const axis = j === specs.length-1;
    const fig=document.createElement('figure');
    fig.className=axis?'track bottom':'track';
    fig.innerHTML='<figcaption class="row spread"><h3>' + spec.title + ' <span class="small">' +
       spec.unit + '</span></h3><div class="legend"></div></figcaption>' +
       '<svg class="trace" role="img" aria-label="'+spec.title+' over time"></svg>';
    container.append(fig);
    const svg=fig.querySelector('.trace');
    const h=Math.round(svg.clientHeight)-(axis?19:0), top=9, bottom=h-7;
    const lowHigh = spec.series.map(s=>{
      let low=Infinity, high=-Infinity;
      for(let i=lo;i<=hi;i++){
        const v=s.read(rows[i]);
        if(v===null) continue;
        assert(Number.isFinite(v), 'Invalid ' + spec.title);
        low=Math.min(low,v);
        high=Math.max(high,v);
      }
      return [low,high];
    });
    let low=Math.min(...lowHigh.map(v=>v[0])), high=Math.max(...lowHigh.map(v=>v[1]));
    if(spec.bounds) [low, high]=spec.bounds;
    if(spec.limit !== undefined) high=Math.max(high,spec.limit);
    if(high-low < 1e-8) { low-=1;high+=1; }
    const pad=(high-low)*.065;
    low-=pad;high+=pad;
    const y=v=>top+(bottom-top)*(high-v)/(high-low);
    let parts=[];
    for (const tick of ticks(low,high,3.8)) {
      const v=y(tick.at);
      parts.push('<line x1="'+left+'" y1="'+v+'" x2="'+(width-right)+'" y2="'+v+'" stroke="'+color(tick.at===0?'axis':'line')+'"/>',
        '<text x="'+(left-7)+'" y="'+(v+3.8)+'" text-anchor="end">'+tick.text+'</text>');
    }
    for (const tick of ticks(start,end,Math.max(3,span / 76))) {
      const u=x(tick.at);
      parts.push('<line x1="'+u+'" y1="'+top+'" x2="'+u+'" y2="'+bottom+'" stroke="'+color('line')+'"/>');
      if (axis && u <= width-right-23) parts.push('<text x="'+u+'" y="'+(h+10)+'" text-anchor="middle">'+tick.text+'</text>');
    }
    if (axis) parts.push('<text x="'+(width-1)+'" y="'+(h+10)+'" text-anchor="end">'+timeUnit+'</text>');
    if (start<0 && end>0) parts.push('<line x1="'+x(0)+'" y1="'+top+'" x2="'+x(0)+'" y2="'+bottom+'" stroke="'+color('gold')+'" stroke-dasharray="3 3"/>');
    if (spec.limit !== undefined) parts.push('<line x1="'+left+'" x2="'+(width-right)+'" y1="'+y(spec.limit)+'" y2="'+y(spec.limit)+'" stroke="'+color('red')+'" stroke-dasharray="6 3"/>');
    const labels=[];
    for(const s of spec.series){
      const el=document.createElement('span');
      el.style.color=color(s.c);
      el.innerHTML=mark(s.c,s.dash) + s.label + ' <b></b>';
      fig.querySelector('.legend').append(el);
      labels.push(el.querySelector('b'));
    }
    for(const s of [...spec.series].reverse()) {
      let d='', first=true;
      for(let i=lo;i<=hi;i++){
        const val=s.read(rows[i]);
        if (val===null) {first=true; continue;}
        const xs=x(rows[i].time).toFixed(2), ys=y(val).toFixed(2);
        d+=first?'M'+xs+','+ys:s.step?'H'+xs+'V'+ys:'L'+xs+','+ys;
        first=false;
      }
      parts.push('<path fill="none" d="'+d+'" stroke="'+color(s.c)+'" stroke-width="'+(s.dash?1.55:1.8)+'" stroke-linejoin="round" '+(s.dash?'stroke-dasharray="5 3"':'')+'/>');
    }
    parts.push('<line class="head" y1="'+top+'" y2="'+bottom+'" stroke="'+color('text')+'"/>');
    for (const s of spec.series) parts.push('<circle r="3.3" fill="'+color(s.c)+'" stroke="'+color('surface')+'"/>');
    svg.innerHTML=parts.join('');
    const head=svg.querySelector('.head'), dots=svg.querySelectorAll('circle');
    update.push(row=>{
      const cx=x(row.time);
      head.setAttribute('x1',cx);head.setAttribute('x2',cx);
      spec.series.forEach((s,k)=>{
        const v=s.read(row);
        labels[k].textContent=v===null?'—':fmt(v,s.digits);
        dots[k].setAttribute('cx',cx);
        dots[k].setAttribute('cy',v===null?-10:y(v));
      });
    });
    svg.onpointerdown=e=>{svg.setPointerCapture(e.pointerId);go(e);};
    svg.onpointermove=e=>{if(svg.hasPointerCapture(e.pointerId)) go(e);};
  }
  return row=>{for(const render of update) render(row);};
}

// The front view preserves the angle of the rotor. Output enlargement is explicit.
function makeDials() {
  let marks='';
  for(let d=-150;d<=150;d+=10){
    marks+='<path d="M0 -66v'+(d%30===0?'8':'4')+'" transform="rotate('+d+')" stroke="var(--axis)" stroke-width="'+(d===0?2.8:1.15)+'"/>';
  }
  const dial = a=>'<div><div class="dial-title">Axis '+a.toUpperCase()+'</div>'+
    '<svg viewBox="0 0 150 133" aria-hidden="true"><g transform="translate(75 69)">'+
    '<circle r="54" fill="var(--tint)"/>'+marks+
    '<circle r="37" stroke="var(--fill)" stroke-width="7" fill="var(--surface)"/>'+
    Array.from({length:8},(_,k)=>'<path d="M0 -30V-38" stroke-width="9" stroke="var(--axis)" transform="rotate('+k*45+')"/>').join('')+
    '<circle r="25" fill="var(--surface)" stroke="var(--axis)"/>'+
    '<g id="rotor-'+a+'"><path d="M-11-16H11L13-6H-13Z" fill="var(--gold)"/><path d="M-11 16H11L13 6H-13Z" fill="var(--fill)"/>'+
    '<path d="M0-19V-30" stroke="var(--gold)" stroke-width="4"/></g>'+
    '<g id="arm-'+a+'"><path d="M0-6V-51" stroke="var(--teal)" stroke-width="7" stroke-linecap="round"/>'+
    '<circle cy="-52" r="6" fill="var(--teal)"/><circle cy="-52" r="2.5" fill="var(--surface)"/></g>'+
    '<circle r="7" fill="var(--text)"/><circle r="3" fill="var(--surface)"/>'+
    '<path id="goal-'+a+'" d="M0-58V-70" stroke="var(--blue)" stroke-width="3" stroke-dasharray="5 2"/>'+
    '</g></svg><div class="dial-value" id="out-'+a+'"></div><span class="state" id="run-'+a+'"></span></div>';
  byId('scene').innerHTML='<div class="dials">'+dial('a')+dial('b')+'</div><div class="key" id="dial-key"></div>';
}

function makeCircuit() {
  byId('scene').innerHTML='<svg class="circuit" viewBox="0 0 312 132" aria-hidden="true">'+
    '<g stroke="var(--axis)" stroke-width="2" fill="none" stroke-linejoin="round">'+
    '<path d="M28 61V27H64M95 27H275V44M275 88V108H28V71M124 27V60M124 74V108M110 60H138M110 74H138M10 61H46M18 71H38"/>'+
    '<path id="load" d="M192 27V47L184 51L200 59L184 67L200 75L184 83L192 87V108"/>'+
    '<path id="blade" d="M64 27H95" stroke-width="4"/>'+
    '<circle r="4" cx="64" cy="27" fill="var(--surface)"/><circle r="4" cx="95" cy="27" fill="var(--surface)"/>'+
    '<circle id="motor-icon" cx="275" cy="66" r="22" stroke-width="3"/></g>'+
    '<g text-anchor="middle" fill="var(--muted)" font-size="12"><text x="28" y="127">Feed</text>'+
    '<text x="124" y="127">Capacitor</text><text id="load-label" x="192" y="127">Sink</text><text x="275" y="127">Motors</text>'+
    '<text x="275" y="71" font-weight="650" font-size="14">A+B</text></g></svg>'+
    '<div class="row spread"><span class="state" id="feed"></span><span class="state" id="grant"></span></div>';
}
