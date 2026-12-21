"""Run the local HTML offline at desktop and narrow widths."""
from .report import DEST
from ..check_page import check

TESTS="""
<script>
{
function change(k,v){
 $(k).value=v
 $(k).dispatchEvent(new Event('input'))
 if ($(k).value!==String(v))throw Error('invalid selection '+k)
}
function ensure(ok,key){if(!ok)throw Error(key)}
for(const design of $('design').options){
 change('design',design.value)
 for(const qty of $('n').options){
  change('n',qty.value)
  const q=db.offers[[design.value,qty.value,'base'].join('.')]
  ensure($('sum').textContent.includes(usd(q.cash)),'cash')
  ensure($('scores').querySelectorAll('.row').length===10,'jobs')
  ensure($('bill').rows.length===q.lines.length,'missing purchase')
 }
}
change('design','robust')
change('n',8)
for(const opt of $('shock').options){
 change('shock',opt.value)
 if(opt.value==='original')ensure($('warning').textContent.includes('Blocked'),'no stock')
}
change('shock','base')
change('find','C50506')
ensure($('bill').rows.length===1 && $('bill').innerText.includes('DRV8833PWPR'),'filter')
change('find','')
for(const s of $('strength').options)change('strength',s.value)
ensure(!/NaN|undefined|Infinity/.test(document.body.innerText),'non-finite')
ensure(document.documentElement.scrollWidth<=innerWidth+1,'overflow')
document.body.dataset.checked='yes'
}
</script>"""

if __name__=='__main__':check(DEST,TESTS,'market')
