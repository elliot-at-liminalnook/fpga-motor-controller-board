'use strict';
// Run against the complete review in a disposable copy. Exercise the public
// controls, SVG geometry and human-readable outputs in a real browser.
(() => {
  const result=document.createElement('output');
  result.id='test-result';document.body.append(result);
  const get=id=>document.getElementById(id);
  const click=id=>get(id).click();
  const all=s=>[...document.querySelectorAll(s)];
  const change=(id, value, type='change')=>{
    const el=get(id);
    el.value=value;
    el.dispatchEvent(new Event(type));
  };
  let checks=0;
  const test=(cond,msg)=>{
    checks++;
    if(!cond) throw new Error(get('trial').value+' / '+get('signals').value+' / '+msg);
  };
  const go=view=>document.querySelector('[data-view="'+view+'"]').click();
  function fits(){
    test(get('error').hidden,get('error').innerText);
    test(document.documentElement.scrollWidth<=document.documentElement.clientWidth,'Horizontal scroll');
    test(!document.body.innerText.includes('NaN'),'Non-numeric reading');
    test(!document.body.innerText.includes('undefined'),'Missing value');
  }
  function bounds(){
    const axes=all('svg.trace');
    test(axes.length===3,'Three charts');
    for(const svg of axes) {
      const w=svg.clientWidth,h=svg.clientHeight;
      test(w>160&&h>=85,'Chart size');
      for(const p of svg.querySelectorAll('path,text,circle')){
        if(p.localName==='circle' && p.getAttribute('cy')==='-10') continue;
        const b=p.getBBox();
        test(b.x>=-1&&b.y>=-1&&b.x+b.width<=w+1&&b.y+b.height<=h+1,
            'Clipped '+p.localName+' '+[b.x,b.y,b.width,b.height,w,h].join(' '));
      }
    }
    const heads=axes.map(s=>s.querySelector('.head').getAttribute('x1'));
    test(new Set(heads).size===1,'Cursor alignment');
  }
  try{
    const ids=all('[id]').map(n=>n.id);
    test(new Set(ids).size===ids.length,'Unique IDs');
    test(get('out-a').textContent==='2.223°' && get('out-b').textContent==='−2.223°','Mirrored 44 ms reference');
    const old=get('arm-a').getAttribute('transform');
    click('scale');
    test(old!==get('arm-a').getAttribute('transform'),'Real-scale dial');
    click('scale');
    test(old===get('arm-a').getAttribute('transform'),'Enlargement reversible');
    for(const tab of ['motion','power']){
      go(tab);
      const cases=[...get('trial').options].map(o=>o.value);
      test(cases.length===(tab==='motion'?29:13),'All cases');
      for (const key of cases){
        change('trial',key);
        test(get('trial').value===key,'Select test');
        const def=get('signals').value;
        fits();bounds();
        for(const option of get('signals').options) {
          if(def===option.value) continue;
          change('signals',option.value);bounds();
        }
        if(tab==='motion'){
          click('b');test(get('detail-title').textContent.startsWith('Axis B'),'Axis selection');
          click('a');
        }
        const first=get('cursor').min, last=get('cursor').max;
        change('cursor',last,'input');
        test(get('next').disabled,'Last point');
        click('prev');test(!get('next').disabled,'Previous point');
        change('cursor',first,'input');
        test(get('prev').disabled,'First point');
        click('next');test(!get('prev').disabled,'Next point');
        click('close');bounds();
        for(const b of all('#jumps button')) b.click();
        test(get('next').disabled,'End jump');
        bounds();click('full');
        click('other');test(get('trial').value!==key,'Paired case');
      }
    }
    go('motion');
    change('trial','g12_hard');
    test(get('run-a').textContent==='Drive off'&&get('run-b').textContent==='Drive enabled','Single-axis trip');
    test(get('readings').innerText.includes('Signal unusable'),'Overloaded sensor');
    test(get('detail').innerText.includes('200.63 N·m'),'Full-rate peak');
    all('#jumps button').find(b=>b.textContent==='Drive off').click();
    test(get('stamp').value==='53.65 ms','First disabled period');
    click('prev'); test(get('run-a').textContent==='Drive enabled','Pre-trip sample');
    change('trial','g12_power');
    test(get('run-a').textContent==='Drive off'&&get('run-b').textContent==='Drive off','Shared shutdown');
    change('trial','g12_lost_b1000');
    test(get('run-a').textContent==='Drive off'&&get('run-b').textContent==='Drive enabled','A expires alone');
    go('power');change('trial','stopped_clock');
    test(get('grant').textContent==='Hardware stop'&&get('readings').textContent.includes('A and B'),'Stale logic status');
    test(get('detail').textContent.includes('51.22 A'),'Winding peak');
    change('trial','absent');
    test(get('detail').textContent.includes('52.30 V'),'Missing cutoff');
    go('cost');fits();
    test(get('price-result').innerText.includes('$84.53'),'First robot price');
    click('tie');test(get('price-result').innerText.includes('tie.'),'Exact price tie');
    change('adapter',50,'input');
    test(get('price-result').innerText.includes('Buying saves'),'Lower adapter price');
    click('estimate');change('units',100);
    test(get('price-result').innerText.includes('$41.76'),'Production price');
    for(const n of [1,10,100])for(const axes of [24,48])for(const cells of [8,10])for(const gear of [8,12]){
      get('units').value=n;get('motors').value=axes;get('cells').value=cells;change('gear',gear);
      test(all('.price').length===7,'Price cases');fits();
    }
    go('loss');fits();
    test(get('masks').innerText.includes('0 of 32')&&get('supply-cost').innerText.includes('$557'),'Separation and cost');
    for(const plan of get('architecture').options)for(const axes of [24,48])for(const service of ['torque','commands']){
      get('architecture').value=plan.value;get('loss-size').value=axes;change('service',service);
      test(all('.mask').length===4,'Failure alternatives');fits();
    }
    go('scope');fits();
    go('motion');click('play');
    test(get('play').textContent==='Pause','Playback start');
    click('play');test(get('play').textContent==='Play','Pause');
    click('play');go('scope');test(get('play').textContent==='Play','Stop on navigation');
    result.textContent='PASS '+checks+' assertions';
  } catch(e) {result.textContent='Failed '+String(e);}
})();
