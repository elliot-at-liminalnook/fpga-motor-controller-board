"""Validate stored evidence and summarize unresolved gates without hiding failed cases."""
import csv,json,math
from cases import ROOT,check
from stress import audit
E=ROOT/'evidence'

def rows(name):
    with (E/name).open() as f:return list(csv.DictReader(f))

def study(name):
    data=rows(name)
    check(len(data)==864,'study size')
    summary=[]
    for p in ['P','H']:
        for bias in [0,600,800,900,1000,1051]:
            cases=[x for x in data if x['profile']==p and int(x['ff'])==bias]
            key={(x['angle'],x['axis'],float(x['command_A'])) for x in cases}
            check(len(key)==72,'angle and polarity')
            ratio=[float(x['mean_A'])/float(x['command_A']) for x in cases if float(x['command_A'])]
            released=max(abs(float(x['mean_A'])) for x in cases if not float(x['command_A']))
            summary.append(dict(profile=p,ff=bias,within_20pct=sum(.8<=x<=1.2 for x in ratio),
                                min_ratio=min(ratio),max_ratio=max(ratio),release_A=released,
                                max_sd_A=max(float(x['sd_A']) for x in cases)))
    return summary

def run():
    print(audit(E/'stress.csv'))
    for name,n in [('stress.csv',96),('refine.csv',92),('edge.csv',90)]:
        r=rows(name)
        check(len(r)==n,'attempts '+name)
        for x in r:
            if x['peak_high_V']:check(math.isfinite(float(x['peak_low_V'])),'spice')
            else:check(x.get('status')=='unresolved' or x.get('error'),'abort')
        print(name,n,'attempts',sum(not x['peak_high_V'] for x in r),'aborted')
    for name in ['30ms.csv','plant.csv']:
        r=rows(name)
        check(len(r)==48,'plant')
        ratios=[float(x['mean_A'])/float(x['command_A']) for x in r if x['midrail']=='2' and 0<abs(float(x['command_A']))<.1]
        check(len(ratios)==8 and all((.8<=x<=1.2)==(name=='plant.csv') for x in ratios),'settling')
    for r in study('study.csv'):
        print(r['profile'],r['ff'],r['within_20pct'],round(r['min_ratio'],3),round(r['max_ratio'],3),round(r['release_A']*1000,3))
    for name,target in [('validate.csv',[576,570]),('compensate.csv',[576,574])]:
        data=rows(name)
        check(len(data)==1728,'correction sweep')
        for p,expect in zip(['P','H'],target):
            group=[x for x in data if x['profile']==p]
            keys={(x['axis'],x['angle'],x['L_ratio'],float(x['command_A'])) for x in group}
            check(len(keys)==864,'missing case')
            nonzero=[float(x['mean_A'])/float(x['command_A']) for x in group if float(x['command_A'])]
            score=sum(.8<=r<=1.2 for r in nonzero)
            check(score==expect and len(nonzero)==576,'score changed')
            print(name,p,score,'/ 576. Peak A',max(float(x['peak_A']) for x in group))
    leg=rows('leg.csv')
    check(len(leg)==60 and sum(bool(x['abort']) for x in leg)==29,'driver attempts')
    print('HOLD')
if __name__=='__main__':run()
