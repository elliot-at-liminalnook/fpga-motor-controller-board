// Appended only by the local offline browser test.
(()=>{
    const out=document.createElement('output');
    out.id='test-result';
    document.body.append(out);
    const by=id=>document.getElementById(id);
    let count=0;
    const check=(x,msg)=>{if(!x)throw Error(msg+' at '+location.hash);count++;};
    const links=Array.from(document.querySelectorAll('#catalog a'));
    const goto=key=>{
        history.replaceState(null,'','#'+key);
        reader.go();
    };
    const search=by('search');
    const query=text=>{
        search.value=text;search.dispatchEvent(new Event('input',{bubbles:true}));
        return links.filter(a=>!a.hidden).map(a=>a.dataset.slug);
    };
    const keypress=k=>window.dispatchEvent(new KeyboardEvent('keydown',{key:k,cancelable:true}));
    const fit=()=>{
        check(document.documentElement.scrollWidth<=document.documentElement.clientWidth+1,'Page overflow');
        for(const el of document.querySelectorAll('header,header nav,article:not([hidden]),#left,#content,footer')){
            if(!el.offsetWidth)continue;
            check(el.scrollWidth<=el.clientWidth+1,'Horizontal overflow '+el.tagName);
            if(el.matches('header,header nav'))check(el.scrollHeight<=el.clientHeight+1,'Navigation height');
        }
    };
    try{
        check(by('error').hidden,'Startup error');
        check(links.length===document.querySelectorAll('article').length && links.length>=160,'Chapter coverage');
        check(by('back').hidden && !by('forward').hidden,'First chapter');
        for(const [i,a] of links.entries()){
            const key=a.dataset.slug;
            goto(key);
            check(document.querySelectorAll('article:not([hidden])').length===1 && !by(key).hidden,'Chapter selection');
            check(a.getAttribute('aria-current')==='page','Selected link');
            check(document.title.startsWith(a.textContent),'Title');
            check(by('identity').textContent.includes('Chapter '+(i+1)+' of '+links.length),'Page count');
            if(i)check(by('back').hash===links[i-1].hash,'Previous');
            if(i+1<links.length)check(by('forward').hash===links[i+1].hash,'Next');
            fit();
        }
        check(by('forward').hidden,'Last chapter');
        const chapter=by('progress'),section=chapter.querySelector('h2');
        goto(section.id);
        check(!chapter.hidden && section.getBoundingClientRect().top>=document.querySelector('header').clientHeight-1,
            'Hidden section link');
        goto('fake-section');
        check(!by('decision').hidden,'Unknown link');
        goto('guide');
        keypress('/');
        check(document.activeElement===search,'Search shortcut');
        check(query('2,387,840 motion').includes('progress'),'Body search');
        check(query('cUt-ScAn').includes('cut-scan'),'Slug search');
        check(query('revcZZ_nomatch').length===0 && by('matches').textContent.includes('No matches'),'Empty result');
        keypress('Escape');
        check(links.every(a=>!a.hidden) && !search.value,'Reset');
        if(innerWidth<=850){
            check(by('content').inert && by('menu').getAttribute('aria-expanded')==='true','Mobile open');
            fit();
            keypress('Escape');
            check(!by('content').inert && by('menu').getAttribute('aria-expanded')==='false','Mobile close');
            by('menu').click();
            fit();
            document.querySelector('#catalog a[href="#guide"]').click();
            check(!by('content').inert && !by('guide').hidden,'Current page closes drawer');
        }else check(by('left').offsetWidth>0 && !by('content').inert,'Desktop chapter list');
        goto('decision');fit();
        out.textContent='PASS '+count+' checks, '+links.length+' chapters at '+innerWidth+' px';
    }catch(error){out.textContent='FAIL '+error.message+' '+error.stack;}
})();
