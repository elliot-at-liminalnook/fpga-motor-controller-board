// Inserted only into a disposable file opened by studio_probe.
(()=>{
    const out=document.createElement('output');
    out.id='test-result';
    document.body.append(out);
    let checks=0;
    const check=(condition,msg)=>{
        if(!condition)throw Error(msg+' in '+page+' '+(clip?.id??''));
        checks++;
    };
    const hit=(part,key)=>get(part).querySelector('[data-key="'+key+'"]').click();
    const event=(id,value,kind)=>{
        get(id).value=value;
        get(id).dispatchEvent(new Event(kind,{bubbles:true}));
    };
    function fit(){
        check(get('error').hidden,get('error').textContent);
        check(document.documentElement.scrollWidth<=document.documentElement.clientWidth+1,'Page overflow');
        for(const sel of ['.scene','.playbar','.chart-box','.command','table','.comparison','#links','nav']){
            for(const el of document.querySelectorAll(sel)){
                if(!el.offsetWidth)continue;
                check(el.scrollWidth<=el.clientWidth+1,'Overflow in '+sel+' '+el.scrollWidth+' vs '+el.clientWidth);
            }
        }
        for(const svg of document.querySelectorAll('svg[role="img"]')){
            if(!svg.clientWidth)continue;
            check(!/NaN|Infinity|undefined/.test(svg.innerHTML),'Non-finite drawing');
            for(const node of svg.querySelectorAll('text')){
                const b=node.getBBox();
                check(b.x>=-1 && b.y>=-2 && b.y+b.height<=svg.clientHeight+2.5 &&
                    b.x+b.width<=svg.clientWidth+2,'Label cropped '+node.textContent+' '+[b.x,b.y,b.width,b.height].join('/'));
            }
        }
    }
    function test(){
        let n=0;
        for(const [section,group] of Object.entries(data.groups)){
            hit('pages',section);
            check(group.length===get('trial').options.length,'Selector coverage');
            for(const item of group){
                event('trial',item.id,'change');
                check(clip.id===item.id && page===section && get(section+'/'+item.id)?.hidden,'Clip navigation');
                check(get('figures').childElementCount===4,'Result cards');
                check(!/undefined|Infinity|NaN/.test(get('figures').textContent+get('reason').textContent),'Non-finite result');
                check(points.length===item.points.length && tracks.length===3,'Series');
                check(times.every((t,j)=>j===0 || t>times[j-1]),'Frame order');
                check(get('timestamp').textContent===stamp(times[current]),'Selected timestamp');
                check(tracks.every(t=>t.axes && t.index===current && t.canvas.width>100),'Traces');
                fit();
                for(const b of get('moments').children){
                    b.click();
                    check(b.title==='Jump to '+stamp(points[current].ms),'Event navigation');
                    check(tracks.every(t=>t.index===current),'Cursor alignment');
                }
                check(current===times.length-1 && get('next').disabled,'End');
                get('play').click();
                check(playing && current===0,'Replay after end');
                tick(origin+30*times[14]);cancelAnimationFrame(request);
                check(current===14,'Slowed motion');
                get('play').click();
                check(!playing,'Pause');
                get('prev').click();check(current===13,'Previous');
                get('next').click();check(current===14,'Next');
                event('time','0','input');
                check(current===0 && get('prev').disabled,'Start');
                const tr=tracks[0],rect=tr.canvas.getBoundingClientRect();
                tr.canvas.dispatchEvent(new PointerEvent('pointerdown',{clientX:rect.left+tr.axes.x1,button:0}));
                check(Math.abs(times.at(-1)-times[current])<1.6,'Pick from curve');
                get('trace-more').open=true;
                seek(1);
                check(get('measure').querySelectorAll('table').length===2,'Signal tables');
                fit();n++;
            }
        }
        go('impact','sweep_missing');
        check(points[current].force>70 && points[current].seen===0,'Missed contact');
        go('impact','short_30');check(clip.result.contact===-1,'Unreached barrier');
        go('impact','slow_old');
        check(get('figures').textContent.includes('69.80 N') && get('figures').textContent.includes('No alarm'),'Undetected force');
        go('impact','slow_blind_70');
        check(get('figures').textContent.includes('21.26 N') && get('figures').textContent.includes('7.90 ms'),'Motion response');
        go('impact','slow_free_heavy_70');
        check(get('figures').textContent.includes('No contact') && clip.result.latch<0,'No wall');
        go('impact','fast_24');
        check(points[current].force>65 && clip.result.reported_N===50,'Clipped sensor');
        go('motion','local_fast');
        check(!points[current].onh && points[current].one,'One stopped axis');
        const chooseMoment=name=>Array.from(get('moments').children).find(b=>b.textContent===name).click();
        chooseMoment('Stop command');
        check(points[current].ms===26.6 && points[current].onh && get('state').textContent==='Stop requested','Last active frame');
        chooseMoment('First off sample');
        check(points[current].ms===26.8 && !points[current].onh && get('state').textContent==='Shoulder off','First off sample');
        go('speed','fixed_30_four');
        check(!points[current].on && clip.result.last_source_W< -170,'Passive return');
        chooseMoment('Stop command');
        check(points[current].on && get('state').textContent==='Stop requested','Command at speed');
        chooseMoment('First off sample');
        check(!points[current].on && get('state').textContent==='Drive off','Passive motion');
        go('loss','base_lowering');
        check(!points[current].onh && !points[current].one,'Power lost');
        for(const mode of Object.keys(data.sweep)){
            hit('failures',mode);
            event('cut','27','input');
            check(sweepPlot.index===27 && cutIndex===27,'Cut slider');
            get('worst').click();
            const rows=data.sweep[mode];
            check(Math.max(...rows.map(r=>r[cutIndex]))===Math.max(...rows.flat()),'Worst cut');
            check(cutMode===mode,'Interruption navigation');
            const prior=cutIndex;
            event('cut-window','300','change');
            check(cutIndex===prior && get('cut-note').textContent.includes('within 300 ms'),'Same time, longer window');
            get('worst').click();
            check(Math.max(...cutReadings().map(r=>r[cutIndex]))===Math.max(...data.extended[mode].flat()),
                'Largest displacement after 300 ms');
            fit();event('cut-window','120','change');
            for(const idx of [cutIndex,0,27,131,704,708,1067]){
                event('cut',idx,'input');
                const note=get('cut-note').textContent;
                const censored=data.atEnd[mode].some(row=>row[idx]==='1');
                check(censored===note.includes('last sample'),'End of cut record');
                check(note.includes('within 120 ms'),'Explicit duration');
            }
            if(mode==='spare_failed'){
                event('cut',76,'input');
                check(get('cut-note').textContent.includes('below 0.01 mm'),'Distinct rounded travel');
            }
            fit();
        }
        hit('pages','joint');
        check(!get('response').hidden && get('replay').hidden && get('permission').hidden,'Joint view');
        check(data.joint.length===10 && get('joint-choice').options.length===10,'Torque trials');
        for(const trial of data.joint){
            event('joint-choice',trial.id,'change');
            check(joint.id===trial.id && get('joint/'+trial.id)?.hidden,'Routed torque test');
            const [a,b]=jointPlots;
            check(a.axes.y(0)===b.axes.y(0) && a.axes.y(1)===b.axes.y(1),'Common torque scale');
            for(const i of [0,100,212,399]){
                event('joint-cursor',i,'input');
                check(a.index===i && b.index===i,'Both cursors move');
                check(get('joint-position').textContent===num((i+.5)*.05,3)+' ms','Matched timestamps');
                check(a.series[1][1][i]===b.series[1][1][i],'Same request');
            }
            check(get('joint-scores').textContent.includes(num(trial.result.arm_tracking_error_pct,1)+'%'),'Tracking error');
            resize();fit();
        }
        hit('pages','permission');
        check(!get('permission').hidden && get('replay').hidden && get('installation').hidden,'Permission view');
        check(data.permission.length===8 && get('permission-select').options.length===8,'Permission examples');
        for(const sample of data.permission){
            event('permission-select',sample.id,'change');
            check(sample.id===example.id && get('permission/'+sample.id)?.hidden,'Permission routing');
            check(get('fit-verdict').classList.contains('ok')===(sample.id==='step3'),'Permission result');
            for(let i=0;i<20;i++){
                event('fit-cursor',i,'input');
                check(fitAt===i && get('fit-position').textContent.endsWith(' '+(i+1)+'/20'),'Readout');
                check(get('fit-readout').textContent.startsWith('Motor '+num(i<10?sample.a:sample.b,0)),'Motor steps');
            }
            get('fit-worst').click();
            check(Math.abs(sample.authorized[fitAt]-(fitAt<10?sample.a:sample.b))===sample.worst,'Worst sample');
            resize();fit();
        }
        route('permission','bogus');
        check(example.id==='start_shoulder' && example.worst===45,'Default permission case');
        hit('pages','layout');
        for(const [key] of slots){
            hit('hardware',key);
            check(locationKey===key && get('layout/'+key)?.hidden && get('connection').options.length===8,'Wiring coverage');
            for(const option of get('connection').options){
                event('connection',option.value,'change');
                const row=data.contacts.find(r=>r.layout===key && r.contact_factor===Number(option.value));
                check(get('wire-evidence').textContent.includes(num(row.extreme_V,4)+' V'),'Wire stress');
                check(get('wire-evidence').textContent.includes(num(row.cap_V,4)+' V'),'Wire cap');
            }
            fit();
        }
        for(const [key,records] of Object.entries(data.orders)){
            const [a,b,axes]=key.split('/');
            event('home',a,'change');event('market',b,'change');event('count',axes,'change');
            get('adapter-reset').click();
            for(const n of [1,50,100]){
                event('volume',n,'input');
                const q=quotation(n);
                check(Math.abs(q.complete-records[n-1][0]-100000/n)<.0001,'Development share');
                check(Math.abs(q.purchased-records[n-1][1])<.0001,'Market allowance');
            }
            const first=records.findIndex(([cost,buy],i)=>(buy-cost)*(i+1)>=100000);
            get('threshold').click();
            check(first>=0?Number(get('volume').value)===first+1:found.startsWith('No order'),'Break even');
            event('adapter',0,'input');
            check(Math.abs(quotation(1).purchased-records[0][1]+Number(axes)*records[0][2])<.001,
                'Adapter price removed twice');
            event('volume',1,'input');fit();
        }
        event('home','region','change');event('market','buy','change');event('count',24,'change');
        get('adapter-reset').click();event('effort',100000,'input');
        for(const [added,expected] of [[0,57],[.5,58],[5,62],[20,79],[30,97],[32,null]]){
            event('hardware-extra',added,'input');get('threshold').click();
            check(expected===null?found.startsWith('No order'):Number(get('volume').value)===expected,'Hardware premium');
            check(Math.abs(quotation(100).complete-quotation(100).home-1000-added*24)<1e-5,'Increment per motor');
            fit();
        }
        event('hardware-extra',0,'input');
        event('effort',0,'input');
        check(quotation(1).complete===quotation(1).home,'Zero development');
        event('adapter',300,'input');
        check(quotation(1).unit===300,'New market price');
        route('__proto__','bogus');check(page==='motion' && clip.id==='region_normal','Unknown route');
        resize();fit();
        check(n===Object.values(data.groups).flat().length,'Missing clips');
        out.textContent='PASS '+checks+' checks, '+n+' recordings at '+innerWidth+' px';
    }
    try{test();}catch(e){out.textContent=String(e)+' '+e.stack;}
})();
