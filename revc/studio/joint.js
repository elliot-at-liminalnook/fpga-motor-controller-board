// The curves average the final four cycles. RMS uses the full pre-averaged signal.
let joint,jointPlots=[];
function jointSeek(i){
    for(const plot of jointPlots)plot.render(i);
    const ms=num(joint.points[i][0],3)+' ms';
    get('joint-cursor').value=String(i);
    say('joint-position',ms);
    get('joint-cursor').setAttribute('aria-valuetext',ms+' into the 20 millisecond cycle');
}
function loadJoint(id){
    joint=data.joint.find(z=>z.id===id)??data.joint[0];
    get('joint-choice').value=joint.id;
    const d=joint.result,small=d.amplitude_Nm<.1;
    const scale=small?1000:1,unit=small?'mN·m':'N·m';
    const keys=['arm','fpga'],labels=['Processor','FPGA'];
    const all=joint.points.map(row=>row.slice(1).map(v=>v*scale)).flat();
    const extent=[Math.min(...all,0),Math.max(...all,0)];
    const host=get('joint-plots');
    erase(host);
    jointPlots=labels.map((label,k)=>new Track(host,joint.points.map(q=>q[0]),[
        [label,joint.points.map(q=>q[k+2]*scale)],['Request',joint.points.map(q=>q[1]*scale)]],unit,
        {pick:jointSeek,dp:small?2:3,places:2,last:k===1,extent}));
    say('joint-spec',d.supply_V+' V · '+d.gear+' to 1 gears · 20 ms per cycle');
    const mode=joint.id.slice(joint.id.indexOf('_')+1);
    const reason={
        small:['The small correction arrives late','Both responses lag by more than a quarter cycle. The steady offset alone exceeds the requested change.'],
        spring:['The load changes the response','With the springy fixture both controllers deliver about 39% of the requested variation. Each lags by almost one third of a cycle.'],
        play:['Clearance creates an impact','Crossing 0.33° of gear play causes a sharp load change. The peaks in the original samples exceed 28 N·m.'],
        rigid:['Ideal gears still have a delay','This fixture removes gear friction and holds the output fixed. The amplitude is about 10% larger than requested.'],
        preloaded:['The two controllers behave similarly','This test includes friction and starts with a steady load. Compare the smaller changes on the same joint.']
    }[mode];
    say('joint-title',reason[0]);
    say('joint-note','The request varies by ±'+num(d.amplitude_Nm*scale,3)+' '+unit+' around '+
        num(d.target_Nm*scale,2)+' '+unit+'. '+reason[1]+(small?' A millinewton metre (mN·m) is one thousandth of a newton metre.':''));
    const metric=(label,key,scale,decimals,end)=>[label,...keys.map(k=>num(d[k+'_'+key]*scale,decimals)+end)];
    get('joint-scores').innerHTML=table('Response at the load',['Result',...labels],[
        metric('Amplitude','gain',100,1,'%'),metric('Phase','angle_deg',1,1,'°'),
        metric('Mean offset','mean_offset_Nm',scale,small?2:3,' '+unit),
        metric('Total error','tracking_error_pct',1,1,'%')]);
    say('announcement',joint.name+'. '+reason[0]);
    jointSeek(100);
}
function configureJoint(){
    for(const trial of data.joint)get('joint-choice').add(new Option(trial.name,trial.id));
    get('joint-choice').onchange=e=>go('joint',e.target.value);
    get('joint-cursor').oninput=e=>jointSeek(Number(e.target.value));
}
