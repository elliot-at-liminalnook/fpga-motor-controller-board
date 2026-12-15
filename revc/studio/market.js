let modelPrice=true,found='';
function configureBudget(){
    const sources={
        home:[['region','Nearby · shared wiring'],['region-star','Nearby · separate feeds'],['pair','Paired FPGA']],
        market:[['buy','c1 + x1 · at motors'],['buy-near','c1 + x1 · nearby'],['buy-n1','c1 + n1 + x1 · at motors']]
    };
    for(const [id,options] of Object.entries(sources))
        for(const [key,label] of options)get(id).add(new Option(label,key));
    for(const key of ['home','market','count','volume','adapter','effort','hardware-extra']){
        const el=get(key);
        el[el.tagName==='SELECT'?'onchange':'oninput']=()=>{
            if(key==='adapter')modelPrice=false;
            found='';showPrice();
        };
    }
    get('adapter-reset').onclick=()=>{modelPrice=true;found='';showPrice();};
    get('threshold').onclick=findVolume;
}
function quotation(n){
    const axes=Number(get('count').value);
    const key=get('home').value+'/'+get('market').value+'/'+axes;
    const [home,buy,adapter,threshold]=data.orders[key][n-1];
    const extra=Number(get('effort').value);
    const unit=modelPrice?adapter:Number(get('adapter').value);
    const added=Number(get('hardware-extra').value);
    const complete=home+added*axes+extra/n,purchased=buy+(unit-adapter)*axes;
    return {home,added,adapter,unit,complete,purchased,
        diff:purchased-complete,threshold:threshold+added+extra/(axes*n),n,extra,axes};
}
function findVolume(){
    const eligible=Array.from({length:100},(_,j)=>quotation(j+1).diff>=0);
    const first=eligible.indexOf(true);
    if(first<0)found='No order of 1 to 100 robots covers the extra costs.';
    else {
        get('volume').value=String(first+1);
        found='The first order that covers the extra costs is '+(first+1)+
            (first===0?' robot.':' robots.')+(eligible.slice(first).includes(false)?
                ' At some larger orders the result reverses because prices change in steps.':'');
    }
    showPrice();
}
function showPrice(){
    const n=Number(get('volume').value),q=quotation(n);
    if(modelPrice)get('adapter').value=String(q.adapter);
    say('volume-read',n);
    say('hardware-read','$'+num(q.added,2));
    say('adapter-read','$'+num(q.unit,2));
    say('effort-read',money(q.extra));
    const per=x=>'$'+num(x,2);
    get('per-robot').innerHTML=table('Estimated cost per robot',['Item','Custom','Purchased'],[
        ['Drive installation',per(q.home),per(q.purchased)],
        ['Additional hardware',per(q.added*q.axes),'—'],
        ['Extra development',per(q.extra/n),'—'],
        ['Total',per(q.complete),per(q.purchased)]]);
    const chosen=q.diff>0?'Custom':'Purchased';
    const sentence=Math.abs(q.diff)<.005?'The estimates are tied to the cent.':
        `${chosen} costs ${per(Math.abs(q.diff))} less per robot at this order size.`;
    say('verdict',sentence+' '+found);
    say('price-note',`The adapter price that makes the two totals equal is ${per(q.threshold)} per motor. ${modelPrice?'The model updates adapter prices with order size.':'Your adapter price stays fixed as order size changes.'} Add only costs specific to the custom option beyond the estimate. Shared costs cancel. The commercial drive still needs a verified stop independent of its processor.`+
        (q.axes===48?' This repeats a complete 24-drive electrical system twice. Each side must respect its own current budget.':''));
}
