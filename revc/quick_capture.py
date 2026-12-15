"""Fold two bytes per CRC step and remove diagnostic maxima from the fast path."""
from contextlib import contextmanager
import argparse
import json
from . import staged as s,capture_budget as budget,exchange,sentry
from .variants import unique
from .held import HERE,EVIDENCE,WORK,need,digest,data_hash,canonical
from .baseline import tab,save


@contextmanager
def compile_fast():
    with s.build() as (wd,tool,meta):
        source=(wd/'m0/report_stage.c').read_text()
        config=wd/'m0/receive_pulse.h'
        config.write_text(unique(config.read_text(),'    unsigned session;',
                                 '    unsigned session;\n    unsigned short upper[256];'))
        meta['fast_setup']=digest(config)
        begin=source.index('    const unsigned char* bytes=')
        end=source.index('    if(crc!=v[6])')
        (wd/'m0/words.c').write_text(source[:begin]+'''    for(unsigned j=0;j<6;++j) {
        unsigned pair=crc^__builtin_bswap16(v[j]);
        crc=setup->upper[pair>>8]^setup->table[pair&255u];
    }
'''+source[end:])
        (wd/'m0/quick_edge.c').write_bytes((HERE/'m0/quick_edge.c').read_bytes())
        for name,src,fn in (('report','words','report_stage'),('edges','quick_edge','edge_stage')):
            meta['normal_'+name]=meta.pop(name)
            meta[name]=exchange.single(wd,tool,name,'m0/'+src+'.c',fn,sentry.M0)
        check=wd/'m0/check_timing.hpp'
        compare='        if(std::memcmp(&expected,&actual,sizeof(expected)))'
        update='''        // Both programs must agree on the verdict. Keep the
        // off-processor diagnostics for the comparison plots.
        if constexpr(std::is_same_v<Out,CaptureDecision>) {
            if(actual.largest || actual.displacement)
                throw std::runtime_error("unexpected diagnostic");
            actual.largest=expected.largest;
            actual.displacement=expected.displacement;
        }
'''
        host=unique(check.read_text(),compare,update+compare)
        base='        c.cfg.session=cfg.session;'
        host=unique(host,base,'''        // Generate the extra table without relying on the word formula.
        for(unsigned j=0;j<256;++j) {
            unsigned v=cfg.table[j];
            for(int i=0;i<8;i++)v=((v<<1)^((v&32768u)?0x3d65u:0u))&65535u;
            cfg.upper[j]=static_cast<unsigned short>(v);
        }
'''+base)
        check.write_text('#include <type_traits>\n'+host)
        meta['quick_host']=digest(check)
        tool(*s.wr.g.m4run.CXX,'m4/read_fixture.cpp','-l:libunicorn.so.2','-o','simulation')
        yield wd,tool,meta


def match(full,quick):
    # Preserve every mechanical and electrical sample, verdict and
    # message field. Only the four timing columns can differ.
    index=s.FIELDS.index('rx_busy')+1
    count=0
    with full.open('rb') as a,quick.open('rb') as b:
        for x,y in zip(a,b,strict=True):
            left=x.split()
            right=y.split()
            need(len(right)==len(left)==len(s.FIELDS)+1 and
                 left[:index]==right[:index] and left[index+4:]==right[index+4:],
                 f'Fast receiver changed update {count}')
            count+=1
    return count


def verify(record=False):
    normal=json.loads((EVIDENCE/'staged.json').read_text())
    full=WORK/'staged-trace.txt'
    need(digest(full)==normal['trace'],'Reproduce the split stage first')
    jobs=list(s.trials())
    scores,info=s.run(jobs,'quick',compile_fast)
    need(info['stimulus']==normal['stimulus'] and info['code_hash']==normal['code_hash'],'Changed controls')
    for k in ('report','edges'):
        need(canonical(info['normal_'+k])==canonical(normal[k]),'Changed base code')
    frames=match(full,WORK/'quick-trace.txt')
    need(frames==len(jobs)*3200,'Missing frames')
    costs=[max(x[k] for x in scores) for k in ('received','captured')]
    need(sum(costs)<sum(budget.measured('staged')),'No cycle saving')
    result=budget.run(list(map(int,costs)))
    info.update(table=data_hash(tab(scores).encode()),schedule=data_hash(tab(result).encode()),
         verified_frames=frames,sources={p:digest(HERE/p) for p in ('quick_capture.py','staged.py',
            'm0/quick_edge.c','capture_budget.py','evidence/staged.json','evidence/alignment.json')})
    save(EVIDENCE/'quick.csv',tab(scores),record)
    save(EVIDENCE/'quick-budget.csv',tab(result),record)
    save(EVIDENCE/'quick.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
