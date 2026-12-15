// Standalone reading mode. All articles remain accessible without scripting.
'use strict';
const reader=(()=>{
    const by=id=>document.getElementById(id), list=by('catalog'), sidebar=by('left');
    const search=by('search'), menu=by('menu'), matches=by('matches');
    const links=Array.from(list.querySelectorAll('[data-slug]'));
    const sections=Array.from(list.querySelectorAll('section'));
    const main=by('content');
    const pages=links.map(a=>by(a.dataset.slug));
    const normalize=t=>t.toLowerCase().normalize('NFKC').replace(/[\u2010-\u2015\u2212]+/g,'-');
    const index=pages.map(el=>normalize(el.id+' '+el.dataset.group+' '+el.textContent));
    const narrow=matchMedia('(max-width:850px)');
    let current=-1;
    const selector=by('scenario');
    const scenarios=Array.from(by('scenarios').children);
    function explain(id){
        const visible=scenarios.find(s=>s.getAttribute('aria-labelledby')===id)||scenarios[0];
        for(const el of scenarios)el.hidden=el!==visible;
        selector.value=visible.getAttribute('aria-labelledby');
    }
    selector.addEventListener('change',()=>{
        explain(selector.value);
        history.replaceState(null,'','#'+selector.value);
    });
    function open(value){
        const expanded=value && narrow.matches;
        sidebar.classList.toggle('open',expanded);
        menu.setAttribute('aria-expanded',String(expanded));
        main.inert=expanded;
    }
    function focusSearch(){
        open(true);
        search.focus({preventScroll:true});
        search.select();
    }
    function filter(){
        const terms=normalize(search.value).trim().split(/\s+/).filter(Boolean);
        let count=0;
        links.forEach((a,i)=>{
            const found=terms.every(term=>index[i].includes(term));
            a.hidden=!found;
            if(found)count++;
        });
        for(const group of sections)group.hidden=!group.querySelector('a:not([hidden])');
        matches.textContent=!terms.length?'Search titles and full text':
            !count?'No matches. Try fewer words.':count===1?'1 matching chapter':count+' matching chapters';
        sidebar.scrollTop=0;
    }
    function showCurrent(){
        if(current<0 || links[current].hidden || !sidebar.clientWidth)return;
        const selected=links[current].getBoundingClientRect(), box=sidebar.getBoundingClientRect();
        const top=sidebar.querySelector('.tools').getBoundingClientRect().bottom;
        if(selected.top<top || selected.bottom>box.bottom)
            sidebar.scrollTop+=selected.top-top-Math.max(0,(box.bottom-top-selected.height)*.35);
    }
    function turn(which,i,label){
        const a=by(which);
        a.hidden=!links[i];
        if(!a.hidden){
            a.textContent=label+' · '+links[i].textContent;
            a.setAttribute('href','#'+pages[i].id);
        }
    }
    function go(moveFocus=true){
        let key;
        try{ key=decodeURIComponent(location.hash.slice(1)); }catch{key='';}
        const anchor=by(key);
        open(false);
        if(anchor===main && current>=0){
            main.focus({preventScroll:true});
            scrollTo(0,0);
            return;
        }
        const page=anchor?.closest('article')||pages[0];
        const position=pages.indexOf(page);
        if(current!==position){
            if(current>=0){
                pages[current].hidden=true;
                links[current].removeAttribute('aria-current');
            }
            current=position;
            page.hidden=false;
            links[current].setAttribute('aria-current','page');
            document.title=links[current].textContent+' · Revision C';
            turn('back',current-1,'Previous');
            turn('forward',current+1,'Next');
            by('identity').textContent='Simulation inputs and results · Chapter '+(current+1)+' of '+pages.length+
                ' · '+page.id.toUpperCase()+' · Local study, December 2026';
        }
        if(page.id==='system')explain(key);
        if(moveFocus)page.querySelector('h1').focus({preventScroll:true});
        if(page.id!=='system' && anchor && anchor!==page && page.contains(anchor)){
            anchor.scrollIntoView({block:'start'});
        }else scrollTo(0,0);
        showCurrent();
    }
    function fail(error){
        document.documentElement.classList.remove('ready');
        for(const p of pages)p.hidden=false;
        for(const p of scenarios)p.hidden=false;
        open(false);
        by('error').hidden=false;
        by('error').textContent='Search could not start. Read the chapters below. '+error.message;
    }
    try{
        for(const p of pages)p.hidden=true;
        document.documentElement.classList.add('ready');
        filter();
        go(false);
        addEventListener('hashchange',()=>go());
        addEventListener('keydown',event=>{
            if(event.ctrlKey || event.metaKey || event.altKey || event.isComposing)return;
            if(event.key==='/' && document.activeElement!==search){
                event.preventDefault();focusSearch();
            }else if(event.key==='Escape'){
                if(search.value){
                    event.preventDefault();search.value='';filter();showCurrent();
                }else if(sidebar.classList.contains('open')){
                    open(false);menu.focus();
                }else if(document.activeElement===search)pages[current].querySelector('h1').focus();
            }
        });
        search.addEventListener('input',filter);
        search.addEventListener('keydown',event=>{
            if(event.key==='Enter' && !event.isComposing){
                const first=links.find(a=>!a.hidden);
                if(first){event.preventDefault();first.click();}
            }
        });
        menu.addEventListener('click',()=>{
            if(sidebar.classList.contains('open'))open(false);
            else{focusSearch();showCurrent();}
        });
        document.addEventListener('click',event=>{
            const a=event.target.closest('a[href^="#"]');
            if(!a || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey)return;
            if(a.hash===location.hash){event.preventDefault();go();}
        });
        narrow.addEventListener('change',()=>{open(false);showCurrent();});
    }catch(error){fail(error);}
    return {go};
})();
