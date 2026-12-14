"""Cross-check the TI tolerance tables and their affected component positions."""
from collections import Counter,defaultdict

from lead_position import LIMIT,observations,summarize
from lead_pose import TRIALS,MODES,worst,risk_sites
from part_evidence import read,rows,sets,need,index,grouped


def same(expected,actual,key):
    for r,t in zip(expected,actual,strict=True):
        converted={k:('' if v is None else str(v)) for k,v in r.items()}
        need(t==converted,'Recompute '+key)


def frames(ti,items):
    result={}
    for rec in items:
        mpn=rec['mpn']
        pkg=rec['package']
        need(mpn not in result and pkg==ti[mpn]['package'] and
             rec['drawing']==LIMIT[pkg][0] and float(rec['position_mm'])==LIMIT[pkg][2],
             'Wrong lead-position drawing or value')
        spec={k:float(v) if k.endswith('_mm') else v for k,v in rec.items()}
        need([spec['min_width_mm'],spec['max_width_mm']]==ti[mpn]['dimensions']['terminal_width_mm'],
             'Width does not agree with manufacturer')
        result[mpn]=spec
    sets(ti,result,'TI frame coverage')
    return result


def reconcile(e):
    def tab(k):
        return rows(e.folder/(k+'.csv'))
    ti=read(e.folder/'ti.json')['devices']
    calls=frames(ti,tab('lead-frames'))
    positions=tab('lead-positions')
    raw=read(e.folder/'board.json')
    expected=[r for ref,p in raw.items() if p['mpn'] in calls for r in observations(e.parts[ref],calls[p['mpn']])]
    same(expected,positions,'lead contact projection')
    sites=tab('lead-sites')
    same(summarize(expected),sites,'lead site margins')
    primary=tab('lead-poses')
    need(len(primary)==11264 and len(positions)==8405,'Position study coverage')
    for v in primary:
        t=TRIALS[v['trial']]
        order=e.parts[v['ref']]['mpn']
        pin,=[p for p in e.parts[v['ref']]['pads'] if p['pin']==v['pin']]
        need(v['model'] in MODES and pin['net']==v['net'] and order==v['mpn'] and
             float(v['edge_mm'])==t.edge and float(v['paste_mm'])==t.paste and
             float(v['mask_mm'])==t.mask,'Stale minimum-width test')
    combined=tab('lead-worst')
    # Signed counts and picked poses carry physical units in the CSV.
    scored=[]
    for r in primary:
        scored.append({k:(v if k in ('ref','mpn','package','pin','net','trial','model','row_axis')
                       else float(v)) for k,v in r.items()})
        scored[-1]['pin']=int(scored[-1]['pin'])
    same(worst(scored),combined,'lead pose summary')
    need(len(tab('lead-options'))==35 and len(tab('lead-metal'))==224,'Incomplete alternatives')
    e.frames=calls
    e.leads={r:{p['trial']:p for p in group} for r,group in grouped(sites,'ref').items()}
    e.lead_cases=defaultdict(dict)
    for r in risk_sites(positions):
        e.lead_cases[r['ref']][int(r['pin'])]=r
    e.lead_worst=grouped([v for v in combined if v['model']=='primary' and v['trial']=='study'
                     and v['package']==calls[v['mpn']]['package']],'ref')
    e.lead_stats=dict(total=sum(int(q['center']['pins']) for q in e.leads.values()),
          origins=Counter(r['basis'] for r in positions if r['trial']=='center'),
          blocked=sum(int(v['common_misses'])>0 for group in e.lead_worst.values() for v in group),
          reviewed=sum(len(v) for v in e.lead_worst.values()))
    need(e.lead_stats['total']==1681 and e.lead_stats['reviewed']==56,'Check narrowed contact group')


def comment(e,ref):
    r=e.leads[ref]['study']
    frame=e.frames[r['mpn']]
    s=(f" TI {frame['drawing']} p. {frame['pdf_page']} gives a primary position zone of "
       f"{frame['position_mm']*1000:.0f} µm. At minimum ordinary lead width the trial allows "
       f"{frame['narrow_shift_mm']*1000:.1f} µm sideways. The 50 µm placement case has "
       f"{r['own_open']} inconclusive lower bounds and {r['other_open']} adjacent warnings with the primary drawing.")
    if ref in e.lead_worst:
        g=e.lead_worst[ref]
        n=sum(int(w['common_misses'])>0 for w in g)
        s+=f" Specific poses have no common overlap on {n} of {len(g)} tested ordinary leads."
        if ref in e.narrow:
            count=sum(q['changes'] for q in e.narrow[ref])
            s+=f" The actual archive replay changed {int(count)} overlap classifications."
    return s
