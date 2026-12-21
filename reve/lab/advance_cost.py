"""Move only work independent of the final pulse and upcoming sensor data."""
import argparse
from . import short_cost as m,short as d,coast_compare as cc
from .records import receipt

INPUTS=[*m.INPUTS,m.__file__,'reve/controller/advance.h','reve/lab/book4.c','reve/lab/book7.c',__file__]


def run(record=False):
    plans=[d.Plan('early',0)]
    systems={};tables=[];frames=[];cases=[]
    for cpu in ('m7','m4'):
        headers=[*m.HEADERS,'reve/controller/advance.h']
        program='reve/lab/book'+cpu[-1]+'.c'
        lib=lambda:d.library(high=cpu=='m7',early=True)
        rows,tasks,data,info=m.measure(lib,program,headers,d.API,plans,d.connect,'book_'+cpu,cpu=cpu)
        systems[cpu]=info
        summary=[]
        for tags,group in cc.group(rows,['task','slot']):
            summary.append(dict(**tags,**{key:max(r[key] for r in group)
                             for key in ('optimistic','table','busy','instructions','divides')}))
        for dest,values in ((tables,summary),(frames,data),(cases,rows)):
            dest.extend(dict(cpu=cpu,**r) for r in values)
    files=cc.write('ahead',[('tasks',tables,False),('frames',frames,False),('calls',cases,True)],record)
    receipt('ahead',INPUTS,systems,record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
