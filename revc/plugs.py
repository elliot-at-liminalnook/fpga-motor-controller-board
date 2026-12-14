"""Apply arbitrary winding permutations to disposable simulation sources."""
from .held import HERE,WORK,digest,canonical,data_hash,need
from .variants import unique

PLUG='plant/plug.hpp'


def harness(bench):
    lab=(HERE/'plant/lab.hpp').read_text()
    lab=unique(lab,'#include "Vmachine.h"','#include "Vmachine.h"\n#include "plug.hpp"')
    lab=unique(lab,'struct Lab {','struct Lab {\n    Plug leads[2];')
    lab=unique(lab,'motor[a].step(word,vbus,in.load[a],sub);',
                          'motor[a].step(leads[a].word(word),vbus,in.load[a],sub);')
    lab=unique(lab,'phase[3*a+j]=x.i[idx];','phase[3*a+j]=x.i[leads[a].dest[idx]];')
    for f in ('carrier','bridge','motor'):
        lab=unique(lab,f'#include "{f}.hpp"',f'#include "../../../plant/{f}.hpp"')
    code=unique((HERE/bench).read_text(),'#include "../plant/witness.hpp"','#include "witness.hpp"')
    body={f:(HERE/'plant'/f).read_text() for f in ('plug.hpp','range.hpp','witness.hpp')}
    body.update({'lab.hpp':lab,'run.cpp':code})
    folder=WORK/'plug'/data_hash(canonical(body).encode())[:18]
    folder.mkdir(parents=True,exist_ok=True)
    for name,s in body.items():
        p=folder/name
        if not p.is_file():p.write_text(s)
        need(digest(p)==data_hash(s.encode()),'Generated connector simulation changed')
    local=folder.relative_to(HERE)
    return local/'run.cpp',(PLUG,'plant/witness.hpp',bench,*[local/f for f in body if f!='run.cpp'])
