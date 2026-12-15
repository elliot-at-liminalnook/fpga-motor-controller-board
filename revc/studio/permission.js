// Replay the two 10-update holds against the closest one-millisecond ramp.
let example,fitAt=10;
function drawPermission(i){
    const svg=get('fit-plot'),W=svg.clientWidth,H=svg.clientHeight;
    if(!W || !H)return;
    fitAt=i;
    const {authorized:r,a,b}=example,ask=Array(20).fill(a).fill(b,10);
    const lo=Math.min(a,b,...r),hi=Math.max(a,b,...r);
    const left=hi>999 || lo< -999?53:41,right=W-14,top=39,bottom=H-39;
    const X=j=>left+j*(right-left)/20,Y=v=>bottom-(bottom-top)*(v-lo)/(hi-lo);
    const gap=Math.abs(ask[i]-r[i]),ms=example.trigger-.5+i/20;
    const text=(x,y,anchor,value)=>'<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'">'+value+'</text>';
    const line=(x1,y1,x2,y2,c)=>'<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="var(--'+c+')"/>';
    let ink=text(0,17,'start','Reporting steps');
    const mid=lo<0 && hi>0 && Math.min(-lo,hi)>.18*(hi-lo)?0:Math.round((hi+lo)/2);
    for(const v of [lo,mid,hi]){
        ink+=line(left,Y(v),right,Y(v),'line')+text(left-7,Y(v)+4,'end',num(v,0));
    }
    for(const j of (W<430?[0,10,20]:[0,5,10,15,20])){
        const t=example.trigger-.5+j/20;
        const label=num(t,Number.isInteger(t)?0:2)+(j===20?' ms':'');
        ink+=text(X(j),H-13,j===0?'start':j===20?'end':'middle',label);
    }
    ink+=line(X(i),top-7,X(i),bottom+6,'muted');
    function trace(vals,key,dashed){
        const d=vals.map((v,j)=>(j===0?'M'+X(0)+' ': 'H'+X(j)+'V')+Y(v)).join('')+'H'+X(20);
        return '<path d="'+d+'" fill="none" stroke="var(--'+key+')" stroke-width="2.5" '+
               (dashed?'stroke-dasharray="6 3"':'')+'/>';
    }
    ink+=trace(ask,'accent',false)+trace(r,'purple',true);
    const cx=X(i),cy=Y(r[i]);
    ink+='<circle cx="'+cx+'" cy="'+Y(ask[i])+'" r="5" fill="var(--accent)"/>';
    ink+='<path d="M'+cx+' '+(cy-5)+'l5 5-5 5-5-5z" fill="var(--purple)"/>';
    svg.innerHTML=ink;
    say('fit-position',stamp(ms)+' · '+(i+1)+'/20');
    get('fit-cursor').value=String(i);
    get('fit-cursor').setAttribute('aria-valuetext','Update '+(i+1)+' of 20 at '+stamp(ms));
    say('fit-readout','Motor '+num(ask[i],0)+'   ·   Monitor '+num(r[i],0)+'   ·   Difference '+num(gap,0)+
        (gap===1?' step':' steps')+'   ·   '+(gap<=1?'Within tolerance here':'Outside tolerance here'));
    svg.setAttribute('aria-label','The motor request changes from '+a+' to '+b+' steps. The reference starts at '+
          r[0]+' and reaches '+r[19]+' on update twenty. The largest gap is '+example.worst+' steps.');
}
function loadPermission(id){
    example=data.permission.find(x=>x.id===id)??data.permission[0];
    const {name,a,b,worst,trigger,amps}=example,ok=worst<=1;
    get('permission-select').value=example.id;
    say('fit-scope',amps?'Reconstructed from the simulated request':'Illustration with small digital values');
    say('fit-verdict',ok?'All 20 updates fit':'The closest ramp misses by '+num(worst,0)+' steps');
    get('fit-verdict').classList.toggle('ok',ok);
    say('fit-change',amps?'At '+stamp(trigger)+' the request changes from '+num(amps[0],3)+' A to '+
        num(amps[1],3)+' A. That is a jump of '+num(Math.abs(b-a),0)+' reporting steps.':
        'An example request stays at zero for ten updates, then holds at '+b+' steps for ten more.');
    say('fit-note',amps?'The monitor allows a difference of one step at every update. Even with advance knowledge it cannot match both halves.':
        ok?'The ramp starts one step below zero and ends one step above the request. Every sampled value is close enough.':
        'Moving just one step further makes a match impossible. Compare the three-step example.');
    say('fit-method','The graph spans one millisecond. Each value lasts 50 microseconds. The dashed line minimizes the largest gap when both endpoints can be chosen freely within the test profile. It illustrates the most favorable comparison, independent of neighboring commands.');
    say('announcement',name+'. '+get('fit-verdict').textContent);
    drawPermission(10);
}
function configurePermission(){
    const control=get('permission-select');
    for(const r of data.permission)control.add(new Option(r.name,r.id));
    control.onchange=()=>go('permission',control.value);
    get('fit-cursor').oninput=e=>drawPermission(Number(e.target.value));
    get('fit-worst').onclick=()=>drawPermission(example.authorized.findIndex((v,k)=>
        Math.abs(v-(k<10?example.a:example.b))===example.worst));
}
