// Draw both links in their recorded poses at a single, uniform length scale.
function hand(p){
    const x=240*Math.cos(p.h), z=240*Math.sin(p.h);
    return {x,z,u:x+160*Math.cos(p.h+p.e),v:p.z};
}
const lineSvg=(a,b,c,d,color,width=1,more='')=>
    `<line x1="${a}" y1="${b}" x2="${c}" y2="${d}" stroke="var(--${color})" stroke-width="${width}" ${more}/>`;
const circle=(x,y,r,c,more='')=>
    `<circle cx="${x}" cy="${y}" r="${r}" fill="var(--${c})" ${more}/>`;
const txt=(x,y,label,col='ink',size=13,anchor='start',weight=550)=>
    `<text x="${x}" y="${y}" fill="var(--${col})" font-size="${size}" text-anchor="${anchor}" font-weight="${weight}">${label}</text>`;
const rect=(x,y,w,h,c,r=0,more='')=>
    `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="var(--${c})" ${more}/>`;
function setSvg(svg,w,h,caption,content){
    svg.setAttribute('viewBox',`0 0 ${w} ${h}`);
    svg.setAttribute('aria-label',caption);
    svg.innerHTML=content;
}
function scenery(){
    const svg=get('machine');
    const {width:w,height:h}=svg.getBoundingClientRect();
    if(!w || !h)return;
    if(page==='speed'){
        scene={w,h};
        return;
    }
    const small=w<385;
    const left=small?26:45, right=small?43:62;
    const bottom=Math.min(0,...points.map(p=>Math.min(p.z,240*Math.sin(p.h))));
    const top=Math.max(40,...points.map(p=>Math.max(p.z,p.goal,240*Math.sin(p.h))));
    const scale=Math.min((w-left-right)/400,(h-55)/(top-bottom));
    const x0=left+(w-left-right-400*scale)/2;
    const y0=h/2+(top+bottom)*scale*.5+(bottom< -65?0:small?-4:-2);
    const rightX=x0+400*scale;
    const grid=scale>.8?40:60;
    let content='';
    const size=small?11:12;
    for(let j=-4;j<=4;j++){
        const mm=j*grid, y=y0-mm*scale;
        if(y<10 || y>h-9)continue;
        content+=lineSvg(4,y,rightX+6,y,j?'line':'steel',1,'stroke-dasharray="2 4"');
        content+=txt(w-2,y+4,delta(mm,0),'muted',size,'end',450);
    }
    for(let j=0;j<=5;j++){
        const x=x0+80*j*scale;
        content+=lineSvg(x,8,x,h-9,'line',1,'stroke-dasharray="2 5"');
    }
    if(page==='impact' && clip.result.wall_mm<50){
        const wall=y0-scale*clip.result.wall_mm;
        const bw=Math.max(52,78*scale);
        content+=rect(rightX-bw+9,wall-9,bw,9,'alert-bg',1);
        for(let x=rightX-bw+10;x<rightX+2;x+=7)content+=lineSvg(x,wall,x+6,wall-8,'gold',1);
        content+=lineSvg(rightX-bw+8,wall,rightX+10,wall,'gold',2);
        content+=txt(rightX+9,wall-15,`${clip.result.wall_mm} mm wall`,'gold',size,'end');
    }
    if(page==='loss'){
        const r=clip.result, a=hand({h:r.h0_rad,e:r.e0_rad,z:r.initial_z_mm});
        const xe=x0+a.x*scale,ye=y0-a.z*scale,xt=x0+a.u*scale,yt=y0-a.v*scale;
        const path=`M${x0} ${y0}L${xe} ${ye}L${xt} ${yt}`;
        content+=`<path d="${path}" stroke="var(--gold)" stroke-width="2" stroke-dasharray="6 3" fill="none"/>`;
        content+=circle(xt,yt,4,'gold');
    }
    scene={content,x0,y0,scale,w,h,small,size};
}
function drawLink(x1,y1,x2,y2,thick){
    const length=Math.hypot(x2-x1,y2-y1),angle=Math.atan2(y2-y1,x2-x1)*180/Math.PI;
    const edge=Math.max(1,thick*.055);
    let s=`<g transform="translate(${x1} ${y1}) rotate(${angle})">`;
    s+=rect(0,-thick*.5,length,thick,'metal',thick*.25,'stroke="var(--steel)"');
    s+=rect(thick*.8,-.22*thick,length-1.6*thick,.44*thick,'surface',thick*.2,'stroke="var(--steel)"');
    s+=lineSvg(thick*.65,thick*.4,length-thick*.65,thick*.4,'steel',edge);
    s+=lineSvg(thick*.5,-thick*.4,length-thick*.5,-thick*.4,'accent',edge);
    for(let i=1;i<4;i++)
        s+=rect(length*i/4-.16*thick,-thick*.3,.32*thick,.6*thick,'metal',0,`transform="rotate(${i%2?35:-35} ${length*i/4} 0)"`);
    return s+'</g>';
}
function pivot(x,y,r,rad,enabled){
    const color=enabled?'deep':'alert';
    let s=circle(x,y,r,color)+circle(x,y,r*.78,'surface')+circle(x,y,r*.55,'steel')+circle(x,y,r*.4,'shaft');
    for(let i=0;i<6;i++){
        const angle=Math.PI*i/3+rad;
        s+=circle(x+r*.66*Math.cos(angle),y-r*.66*Math.sin(angle),Math.max(1,r*.055),color);
    }
    return s+lineSvg(x,y,x+.42*r*Math.cos(rad),y-.42*r*Math.sin(rad),'surface',2);
}
function drawArm(p){
    const {content,x0,y0,scale:s,w,h,small,size}=scene;
    const a=hand(p),xe=x0+a.x*s,ye=y0-a.z*s,xt=x0+a.u*s,yt=y0-a.v*s;
    const r=clamp(23*s,11,26),goal=y0-(p.planZ??p.goal)*s;
    let g=content;
    const left=x0-1.11*r;
    g+=`<path d="M${left} ${y0+1.48*r}l${.37*r} -${1.65*r}h${1.48*r}l${.37*r} ${1.65*r}z" fill="var(--steel)"/>`;
    g+=rect(left-3,y0+1.48*r,r*2.22+6,4,'shaft',2);
    g+=lineSvg(x0+315*s,goal,x0+413*s,goal,'purple',2,'stroke-dasharray="5 4"');
    if(p.planX!==null && Math.abs(p.planX-a.u)>5){
        const target=x0+p.planX*s;
        g+=lineSvg(xt,yt,target,goal,'purple',1.7,'stroke-dasharray="5 4"');
        g+=circle(target,goal,4,'purple');
    }
    g+=drawLink(x0,y0,xe,ye,1.22*r);
    g+=drawLink(xe,ye,xt,yt,.91*r);
    g+=pivot(x0,y0,r,p.h,p.onh)+pivot(xe,ye,.8*r,p.h+p.e,p.one);
    g+=circle(xt,yt,small?5:7,p.force>0?'alert':'accent','stroke="var(--surface)" stroke-width="2"');
    // The labels follow the joints. The fingertip and goal refer to the centre of the end marker.
    const y1=y0-r-10,y2=ye-r*.8-10;
    if(y1>14)g+=txt(x0-r,y1,'Shoulder',p.onh?'ink':'alert',size);
    if(p.h<-.32)g+=txt(xe-r-5,ye+3,'Elbow',p.one?'ink':'alert',size,'end');
    else if(y2>14)g+=txt(xe,y2,'Elbow',p.one?'ink':'alert',size,'middle');
    const below=yt<h-42 && p.h+p.e<.35;
    const readY=below?Math.max(yt+30,goal+19):yt-23;
    const color=p.force>0?'alert':'accent';
    g+=lineSvg(xt,below?yt+5:yt-5,xt,below?readY-11:readY+6,color,1.2);
    g+=txt(xt+9,readY,delta(p.z)+' mm',color,small?13:16,'end',700);
    if(w>=382 && h-y0>65){
        const x=x0+1.7*r;
        g+=lineSvg(x,h-24,x+s*100,h-24,'muted',1.3);
        for(const k of [x,x+s*100])g+=lineSvg(k,h-28,k,h-20,'muted',1.3);
        g+=txt(x+s*50,h-9,'100 mm','muted',11,'middle',450);
    }
    setSvg(get('machine'),w,h,`${stamp(p.ms)}. Hand height ${num(p.z,2)} millimetres. Shoulder ${p.onh?'enabled':'off'}, elbow ${p.one?'enabled':'off'}.`,g);
}
function steadyLimit(r,p) {
    // The no-load prediction is proportional to the actual supply.
    // The one nonzero-current clip has a constant supply.
    return r.amp===0 ? r.limit_rad_s*p.volts/r.supply_end : r.limit_rad_s;
}
function drawSpeed(p){
    const {w,h}=scene,r=clip.result,limit=steadyLimit(r,p);
    const small=w<365, size=small?12:14;
    const x=8,span=w-16;
    const boxes=[['Supply',p.volts,'V',0,42,0,'blue'],
        ['Forced speed',p.speed,'rad/s',0,32,limit,'accent'],
        ['Drive input',p.source,'W',-1100,1100,0,'accent']];
    let g='';
    for(let j=0;j<3;j++){
        const [name,value,unit,lo,hi,marker,base]=boxes[j];
        const col=value<0 || (marker && value>marker)?'alert':base;
        const y=Math.round((h-3)/3*j)+size+3;
        const zero=x-lo/(hi-lo)*span,actual=x+clamp((value-lo)/(hi-lo),0,1)*span;
        g+=txt(x,y,name,'ink',size)+txt(w-x,y,num(value,unit==='W'?0:1)+' '+unit,col,size+1,'end',650);
        g+=rect(x,y+8,span,10,'wash',3);
        g+=rect(Math.min(actual,zero),y+8,Math.abs(actual-zero),10,col,2);
        const threshold=x+(marker-lo)/(hi-lo)*span;
        if(j>0)g+=lineSvg(threshold,y+4,threshold,y+21,j===1?'purple':'muted',2);
        if(j===1)g+=txt(x,y+35,`Estimated limit ${num(limit,2)} rad/s`,'purple',size-1);
        if(j===2)g+=txt(x,y+35,'← Returned','muted',size-1)+txt(w-x,y+35,'Drawn →','muted',size-1,'end');
    }
    setSvg(get('machine'),w,h,`${num(p.speed)} radians per second. Estimated limit ${num(limit,2)}. Electrical input ${num(p.source)} watts.`,g);
}
