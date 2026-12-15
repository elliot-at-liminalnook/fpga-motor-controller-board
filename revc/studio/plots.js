'use strict';
// Numeric fields originate in the regression receipts. Routes only select known cases.
const get = id => document.getElementById(id);
const say = (id, value) => { get(id).textContent = value; };
const clamp = (x,lower,upper) => Math.max(lower,Math.min(upper,x));
const num = (x,n=1) => Number(x.toFixed(n)).toLocaleString('en-US',
    {maximumFractionDigits:n,minimumFractionDigits:n}).replace('-', '−');
const delta = (x,n=1) => (x>0?'+':'')+num(x,n);
const money = x => '$'+num(x,0);
const stamp = ms => num(ms,2)+' ms';
const frameTime = frame => (frame+1)*.05;
const badge = (name,active=false) =>
    `<span><i class="key${active?' dash':''}"></i>${name}</span>`;
function closest(values,x) {
    let a=0, b=values.length-1;
    while(a<b) {
        const m=(a+b)>>1;
        if(values[m]<x) a=m+1;
        else b=m;
    }
    return a>0 && x-values[a-1]<values[a]-x ? a-1:a;
}
function erase(node) { node.replaceChildren(); }
function button(parent,name,action,selected) {
    const node=document.createElement('button');
    node.type='button';
    node.textContent=name;
    node.onclick=action;
    if(selected!==undefined) node.setAttribute('aria-pressed',selected?'true':'false');
    parent.append(node);
    return node;
}
function choose(parent,items,select) {
    erase(parent);
    for(const [key,name] of items)
        button(parent,name,()=>select(key),false).dataset.key=key;
}
function mark(parent,key) {
    for(const b of parent.querySelectorAll('button')) {
        b.setAttribute('aria-pressed',b.dataset.key===key?'true':'false');
        b.classList.toggle('active',b.dataset.key===key);
    }
}
function scaleLabels(min,max) {
    // Choose a compact interval, keep zero in view and give constant signals room.
    const r=Math.max(.02,max-min)/2;
    const power=10**Math.floor(Math.log10(r));
    const gap=([1,2,2.5,5,10].find(k=>power*k>=r)||10)*power;
    let lo=Math.floor(min/gap)*gap, hi=Math.ceil(max/gap)*gap;
    if(lo===hi)hi+=gap;
    const ticks=[lo,hi];
    if(lo<0 && hi>0)ticks.push(0);
    else if((hi-lo)/gap>=2-1e-7)ticks.push(.5*(hi+lo));
    return {lo,hi,ticks};
}
// Cache the series and grid. Move only the cursor while the recording plays.
class Track {
    constructor(parent,time,series,unit,options={}) {
        this.time=time;
        this.series=series;
        this.unit=unit;
        this.options=options;
        const box=document.createElement('div');
        box.className='chart-box';
        this.legend=document.createElement('div');
        this.legend.className='readout';
        this.canvas=document.createElement('canvas');
        this.canvas.className='plot'+(options.last?' last':'');
        this.canvas.setAttribute('role','img');
        this.canvas.setAttribute('aria-label',series.map(s=>s[0]).join(' and ')+' in '+unit+' over time in milliseconds');
        this.layer=document.createElement('canvas');
        box.append(this.legend,this.canvas);
        parent.append(box);
        this.readings=series.map(([name],i)=>{
            const label=document.createElement('div');
            label.className=i?'secondary':'primary';
            label.innerHTML=badge(name,i>0)+' <span></span>';
            this.legend.append(label);
            return label.lastChild;
        });
        const focus=e=>{
            if(!this.axes)return;
            const b=this.canvas.getBoundingClientRect();
            const {x0,x1,t0,t1}=this.axes;
            const v=clamp((e.clientX-b.left-x0)/(x1-x0),0,1);
            options.pick(closest(this.time,t0+v*(t1-t0)));
        };
        this.canvas.onpointerdown=e=>{
            if(e.button!==0)return;
            if(this.canvas.setPointerCapture && e.isTrusted) this.canvas.setPointerCapture(e.pointerId);
            focus(e);
        };
        this.canvas.onpointermove=e=>{
            if(e.buttons===1 && this.canvas.hasPointerCapture(e.pointerId))focus(e);
        };
        this.resize();
    }
    resize(){
        const css=getComputedStyle(document.documentElement);
        const color=k=>css.getPropertyValue('--'+k).trim();
        this.ink=['accent','purple'].map(color);
        const {width:w,height:h}=this.canvas.getBoundingClientRect();
        if(w<100 || h<24) return;
        const ratio=clamp(window.devicePixelRatio||1,1,3);
        for(const canvas of [this.layer,this.canvas]){
            canvas.width=Math.round(w*ratio);
            canvas.height=Math.round(h*ratio);
        }
        const ctx=this.layer.getContext('2d');
        ctx.setTransform(ratio,0,0,ratio,0,0);
        ctx.font='11px system-ui, sans-serif';
        ctx.textBaseline='middle';
        const t0=this.time[0],t1=this.time.at(-1);
        let min=0,max=0;
        for(const [,values] of this.series){
            min=Math.min(min,...values);
            max=Math.max(max,...values);
        }
        if(this.options.extent)[min,max]=this.options.extent;
        const {lo,hi,ticks}=scaleLabels(min,max);
        const label=n=>Number(n.toFixed(3)).toString().replace('-','−');
        const x0=Math.ceil(Math.max(28,...ticks.map(n=>ctx.measureText(label(n)).width+7)));
        const x1=w-9,y0=9,y1=h-(this.options.last?23:8);
        const x=ms=>x0+(ms-t0)/(t1-t0)*(x1-x0);
        const y=a=>y1-(a-lo)/(hi-lo)*(y1-y0);
        this.axes={ratio,x,y,x0,x1,y0,y1,t0,t1,line:color('ink')};
        function line(xa,ya,xb,yb,shade,weight=1) {
            ctx.strokeStyle=shade;
            ctx.lineWidth=weight;
            ctx.beginPath();ctx.moveTo(xa,ya);ctx.lineTo(xb,yb);ctx.stroke();
        }
        ctx.fillStyle=color('muted');
        ctx.textAlign='right';
        for(const n of ticks) {
            ctx.fillText(label(n),x0-6,y(n));
            line(x0,y(n),x1,y(n),color(n===0?'steel':'line'),n===0?1:.8);
        }
        const divisions=w<360?3:5;
        for(let j=0;j<=divisions;j++){
            const t=t0+j/divisions*(t1-t0),p=x(t);
            line(p,y0,p,y1,color('line'),.7);
            if(this.options.last){
                ctx.textAlign=j===0?'left':j===divisions?'right':'center';
                ctx.fillText(num(t,this.options.places??(j===0?2:1))+(j===divisions?' ms':''),p,y1+13);
            }
        }
        if(this.options.event>=t0 && this.options.event<=t1){
            ctx.setLineDash([3,3]);
            line(x(this.options.event),y0,x(this.options.event),y1,color('gold'),1.2);
            ctx.setLineDash([]);
        }
        ctx.lineJoin='round';
        for(let s=0;s<this.series.length;s++){
            const [,values]=this.series[s];
            ctx.strokeStyle=this.ink[s];
            ctx.lineWidth=s?1.6:1.85;
            ctx.setLineDash(s?[5,4]:[]);
            ctx.beginPath();
            for(let i=0;i<this.time.length;i++){
                const px=x(this.time[i]);
                if(i && this.options.stairs?.includes(s))ctx.lineTo(px,y(values[i-1]));
                ctx.lineTo(px,y(values[i]));
            }
            ctx.stroke();
        }
        this.render(this.index??0);
    }
    render(index){
        this.index=index;
        if(!this.axes)return;
        const {x,y,y0,y1,ratio,line}=this.axes, px=x(this.time[index]);
        const ctx=this.canvas.getContext('2d');
        ctx.setTransform(1,0,0,1,0,0);
        ctx.clearRect(0,0,this.canvas.width,this.canvas.height);
        ctx.drawImage(this.layer,0,0);
        ctx.setTransform(ratio,0,0,ratio,0,0);
        ctx.lineWidth=1;ctx.strokeStyle=line;
        ctx.beginPath();ctx.moveTo(px,y0-3);ctx.lineTo(px,y1+3);ctx.stroke();
        for(let s=this.series.length-1;s>=0;s--) {
            const v=this.series[s][1][index];
            this.readings[s].textContent=num(v,this.options.dp??1)+' '+this.unit;
            ctx.beginPath();ctx.arc(px,y(v),s?4.6:3.4,0,Math.PI*2);
            ctx.fillStyle=this.ink[s];
            ctx.fill();
        }
    }
}
