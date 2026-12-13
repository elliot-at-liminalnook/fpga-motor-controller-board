"""Recompute comparative evidence from recorded trials. No fresh routing or SPICE."""
from contextlib import redirect_stdout
from io import StringIO
import csv,json,hashlib
from cases import ROOT,check
import pack_grants
import settling,diode_storage,early,projection,projected,response
import reset_race,trip_hold,consume,receiver
import idle,snubber_heat,storage_trip
import engagement,diode_bridge,snubber,damping_lead
import shared_dump
import thermal_loss,heat_reserve,hold_budget
import transfer,source_study,source_trip,manual_veto,short_veto
import gate_corners,shutdown,fault_loop,fast_trip,sense_budget,motor,startup,range_check,ripple,wide

E=ROOT/'evidence'

def rows(name):
    with (E/name).open() as f:return list(csv.DictReader(f))

def capture(function,*args,**kwargs):
    b=StringIO()
    with redirect_stdout(b):function(*args,**kwargs)
    return b.getvalue()

def compare(filename,fn,*args,**kwargs):
    check((E/filename).read_text()==capture(fn,*args,**kwargs),filename+' differs')

def run():
    try:trip_hold.verify(rows('hold-initial.csv'))
    except AssertionError as err:check(str(err)=='hold time','initial extension failure')
    else:raise AssertionError('lost pulse duration negative control')
    trip_hold.verify(rows('hold-refined.csv'))
    consume.verify(rows('consume.csv'))
    receiver.verify(rows("receiver.csv"))
    receiver.verify_guard(rows("receiver-guard.csv"))
    compare("receiver-drive.csv",receiver.tradeoff)
    initial=rows('entry-initial.csv')
    fine=rows('entry-fine.csv')
    consume.verify_entry(fine)
    check(all(tuple(a.values())[:4]==tuple(b.values())[:4] and a['fine']==b['fine']
              for a,b in zip(initial,fine,strict=True)) and
          sum(x['coarse']!=x['fine'] for x in initial)==3 and
          sum(x['fine']=='enabled' for x in fine)==21,'first-clear negative controls')
    compare('hold-budget.csv',hold_budget.run)
    hold_budget.verify(rows('hold-loaded.csv'))
    compare('heat-reserve.csv',heat_reserve.run)
    for r in rows('heat-reserve.csv'):
        check(r['status']==('over' if r['policy']=='open_loop' else 'modeled'),'reserve versus fixed duty')
    for name,shift in [('grid',0),('mid',.125)]:
        compare('gain-'+name+'-summary.csv',response.compare,E/('gain-'+name+'.csv'),
                response.SHORTLIST,response.RATIOS,shift)
    compare('response-linear.csv',response.screen)
    compare('response-summary.csv',response.compare,E/'response.csv')
    model=rows('response-linear.csv')
    check(len(model)==192 and not any(int(r['pass_model']) for r in model if r['delay']=='2'),
          'late step negative controls')
    for pair in response.GAINS:
        gains=response.gains(*pair)
        count=sum(int(r['pass_model']) for r in model if r['delay']=='1' and
                  (int(r['kp']),int(r['ki']))==gains)
        check((count==6)==(pair in response.SHORTLIST[:-1]) and
              (pair!=(1,1) or count==5),'gain downselection')
    compare('mid-summary.csv',projection.midpoints,E/'mid-original.csv',E/'mid-projected.csv')
    projected_timing=json.loads((E/'projected-timing.json').read_text())['H']
    check(projected_timing['calibrated_routes']>=10 and projected_timing['achieved_MHz']>=43.2
          and len(projected_timing['multiplier_ns'])==2
          and all(0<t*43.2<1000 for t in projected_timing['multiplier_ns']),'projected timing')
    compare('projection-summary.csv',projection.compare,E/'projection.csv')
    check(capture(projected.render)==(ROOT/'rtl/projected.sv').read_text(),'projected ROM')
    capture(projected.verify,E/'projection.csv',E/'projected.csv',0)
    compare('early-summary.csv',early.compare,E/'early.csv')
    worst,=[r for r in rows('early-summary.csv') if r['profile']=='H' and r['transition']=='reverse']
    check(float(worst['early_peak_A'])>1.64 and worst['second_ms_pass']=='0','initial reversal')
    check(ripple.evaluate(E/'intersample.csv')==json.loads((E/'ripple.json').read_text()),'ripple')
    for name in ['motor','tuning']:
        compare(name+'-summary.csv',motor.run,E/(name+'.csv'),tuned=name=='tuning')
    compare('startup.csv',startup.sweep)
    compare("transfer.csv",transfer.sweep)
    compare("grants.csv",pack_grants.run)
    compare("settling.csv",settling.run)
    compare("engagement.csv",engagement.run)
    page=(ROOT.parent/'docs/rev-b/review.html').read_text()
    table=json.loads(page.split('const travel=',1)[1].split(';',1)[0])
    expected={','.join((r['balance_Nm'],r['gravity_Nm'],str(int(float(r['delay_ms']))))):
              [round(float(r[k]),5) for k in ('rest_deg','at_1_deg','at_12_deg')]
              for r in rows('engagement.csv') if float(r['rise_ms'])==10 and float(r['play_deg'])==.25}
    check(len(table)==24 and table==expected,'power loss display')
    compare('rc-summary.csv',snubber.compare,E/'rc.csv')
    compare('rc-retry.csv',snubber.compare,*(E/f'{f}.csv' for f in ('rc','rc2','rcdc')))
    for name,failed in [('rc',60),('rc2',72),('rcdc',63)]:
        check(sum(bool(x['error']) for x in rows(name+'.csv'))==failed,'damping solver failures')
    check(sum(x['status']=='missing' for x in rows('rc-retry.csv'))==23
          and sum(x['status']=='disagreement' for x in rows('rc-retry.csv'))==1,
          'damping negative controls')
    relative=['anode','cathode','cathode5']
    compare('relative5.csv',snubber.compare,*(E/f'{f}.csv' for f in relative),relative=True)
    for name,failed in zip(relative,[24,17,31],strict=True):
        check(sum(bool(x['error']) for x in rows(name+'.csv'))==failed,'relative failures')
    trial=rows('relative5.csv')
    check({(int(x['gate']),int(x['amps']),float(x['nF'])) for x in trial
           if x['status']=='missing'}==snubber.RETRY,'retry identity')
    check(sum(x['status']=='consistent' for x in trial)==20,'relative comparison')
    for name,failures in [('cathode3',5),('cathode9',10),('anode5',11),('hint',0)]:
        cases=rows(name+'.csv')
        for x in cases:
            group=(int(x['gate']),int(x['amps']),float(x['nF']))
            selected=group in snubber.RETRY and (name!='hint' or group[1]==-30)
            check(selected==(x['error']!='not_selected'),'recovery selection')
        check(sum(x['error'] not in ('','not_selected') for x in cases)==failures,
              'recovery trials')
        relative.append(name)
    for file,inputs,count in [('relative-all.csv',relative[:-1],21),('relative-final.csv',relative,24)]:
        compare(file,snubber.compare,*(E/f'{f}.csv' for f in inputs),relative=True)
        groups=rows(file)
        check(sum(x['status']=='consistent' for x in groups)==count,'snubber coverage')
    check(all((float(x['peak_V'])>=150)==(x['nF']=='0' and
              (x['gate']=='10' or abs(int(x['amps']))==60)) for x in groups),'drain screening')
    compare('idle-summary.csv',idle.compare,E/'idle-anode.csv',E/'idle-cathode.csv')
    for name,failed in [('anode',4),('cathode',3)]:
        attempts=rows('idle-'+name+'.csv')
        check(sum(bool(x['error']) for x in attempts)==failed,'idle failures')
        for x in attempts:
            if x['error']:continue
            over=max(float(x['off_V'])-float(x['threshold_V']),0)
            check(abs(float(x['idle_A'])-50*(over/1.9)**2)<.001,'idle channel peak')
    for x in rows('idle-summary.csv'):
        check(x['status']=='consistent','threshold solver')
        if x['threshold_V']=='3.5' and x['clamp_nH']=='1':
            base,=[r for r in groups if r['gate']==x['gate'] and r['amps']==x['amps']
                   and r['nF']=='2.2']
            check(abs(float(base['peak_V'])-float(x['peak_V']))<.2,'nominal overlap')
    compare('tap-summary.csv',idle.compare,E/'tap-anode.csv',E/'tap-cathode.csv',mode='tap')
    for x in rows('tap-summary.csv'):
        status=('disagreement' if x['common_nH']=='1.5' else
                'missing' if (x['gate'],x['amps'],x['common_nH'])==('15','-60','0.5')
                else 'consistent')
        check(x['status']==status,'shared source sensitivity')
        if status=='consistent':
            check(float(x['idle_A'])>10,'unintended channel current')
        if status=='disagreement':check(float(x['di'])>.2,'tap disagreement')
    compare('bias-summary.csv',idle.compare,E/'bias-anode.csv',E/'bias-cathode.csv',mode='bias')
    for x in rows('bias-summary.csv'):
        missing=x['gate']=='10' and x['amps']=='-60' and x['idle_bias_V']=='-2' and x['common_nH']!='0.25'
        check(x['status']==('missing' if missing else 'consistent'),'bias solver')
        if not missing:
            quiet=x['idle_bias_V']=='-2' and float(x['common_nH'])<=.5
            check((float(x['idle_A'])==0)==quiet,'off drive sensitivity')
    trip=[E/f'trip-{s}.csv' for s in ('anode','cathode','anode5','hint')]
    for file,paths,count in [('trip-summary.csv',trip[:2],3),('trip-full.csv',trip,6)]:
        compare(file,storage_trip.compare,*paths)
        valid=[r for r in rows(file) if r['status']=='consistent']
        check(len(valid)==count and all(r['bus']=='50.4' and float(r['peak_A'])>80
              and float(r['peak_V'])>float(r['fault_V']) and float(r['tail_A'])>25
              for r in valid),'late shutdown with storage')
    dual=[E/f'dual-{s}.csv' for s in ('anode','cathode','hint')]
    for file,paths in [('dual-summary.csv',dual[:2]),('dual-full.csv',dual)]:
        compare(file,idle.compare,*paths,mode='dual')
        valid=[r for r in rows(file) if r['status']=='consistent']
        slow=[r for r in valid if r['gate']=='15']
        check(len(valid)==11 and len(slow)==6 and max(float(r['peak_V']) for r in valid)>156
              and max(float(r['peak_V']) for r in slow)<139
              and all(float(r['idle_A'])==0 for r in slow),'dual supply stress')
    for name,files,fn,failures in [('dual',dual,idle.compare,9),('trip',trip,storage_trip.compare,10)]:
        extra=[f'{name}-{factor}.csv' for factor in ('0.1','0.01')]
        check(sum(bool(r['error']) for f in extra for r in rows(f))==failures,'charge retries')
        compare(name+'-reduced.csv',fn,*files,*(E/f for f in extra),
                **({'mode':'dual'} if name=='dual' else {}))
        matched=[r for r in rows(name+'-reduced.csv') if r['status']=='consistent']
        slow=[r for r in matched if r['gate']=='15']
        check(len(matched)==(14 if name=='dual' else 16) and len(slow)==8 and
              all(float(r['idle_A'])==0 and float(r['peak_V'])<139 for r in slow) and
              sum(float(r['peak_V'])>156 for r in matched)==2,'reduced charge stress')
        if name=='trip':
            check(all(float(r['peak_V'])>float(r['fault_V']) and float(r['tail_A'])>25
                      and float(r['peak_A'])>80 for r in matched)
                  and 96.44<max(float(r['peak_A']) for r in slow)<96.45
                  and 164.28<max(float(r['fault_uJ']) for r in slow)<164.29,'branch transfer')
    gaps=[E/f'dual-gap-{k}.csv' for k in ('cathode','hint','small','mid')]
    compare('dual-gaps.csv',idle.compare,*dual,E/'dual-0.1.csv',E/'dual-0.01.csv',
            mode='dual',retries=gaps)
    check(sum(bool(r['error']) for f in gaps for r in rows(f.name))==7 and
          sum(r['status']=='consistent' for r in rows('dual-gaps.csv'))==15,'dual retries')
    compare('lead-summary.csv',damping_lead.compare,E/'lead.csv')
    compare('lead-full.csv',damping_lead.compare,E/'lead.csv',
            *(E/f'lead-{r}.csv' for r in ('retry','retry2','retry3')))
    check(sum(r['status']=='consistent' for r in rows('lead-summary.csv'))==18,'lead baseline')
    lead=rows('lead-full.csv')
    check(len(lead)==24 and all(r['status']=='consistent' for r in lead)
          and 148.99<max(float(r['peak_V']) for r in lead)<149
          and sum(bool(r['error']) for name in ('lead','lead-retry','lead-retry2','lead-retry3')
                  for r in rows(name+'.csv'))==12,'damping lead sensitivity')
    control=[list(r.values())[6:] for r in rows('dual-0.1.csv')
             if r['gate']=='15' and r['common_nH']=='0.25']
    check(len(control)==12 and control==[list(r.values())[6:] for r in rows('lead.csv')
          if r['nF']=='2.2' and r['lead_nH']=='1'],'lead control traces')
    light=[E/f'light-{s}.csv' for s in ('anode','cathode','cathode3','anode5')]
    for file,paths,converged in [('light-summary.csv',light[:2],6),('light-full.csv',light,8)]:
        compare(file,idle.compare,*paths,mode='light')
        check(sum(x['status']=='consistent' for x in rows(file))==converged,'light coverage')
    compare('phase-heat.csv',snubber_heat.phases)
    compare("diode-summary.csv",diode_bridge.compare,E/'diode.csv')
    check(sum(bool(x['error']) for x in rows('diode.csv'))==41,'bridge failures')
    for tau,complete,high in [('0',32,0),('30',17,2),('48',14,10)]:
        group=[x for x in rows('diode-summary.csv') if x['TT_ns']==tau and x['status']!='missing']
        check(len(group)==complete and sum(float(x['peak_V'])>=150 for x in group)==high
              and all((x['status']=='consistent')==(tau=='0') for x in group),
              'storage sensitivity')
        if tau!='0':
            check(all(float(x['dq'])>max(1,.01*float(x['recovery_nC'])) for x in group),
                  'unresolved recovery charge')
    targets=[(.5,220,44),(.5,440,88),(1.,410,40),(1.,820,80)]
    for r,(s,q,t) in zip(rows('storage.csv'),targets,strict=True):
        tau=diode_storage.fit(s,q)
        x=diode_storage.crossing(s,tau)
        check(tuple(map(float,list(r.values())[:3]))==(s,q,t)
              and abs(float(r['tau_ns'])-tau)<1e-8 and abs(float(r['analytic_ns'])-x)<1e-8
              and abs(float(r['simulated_nC'])-q)<.01*q and 0<=float(r['delta_nC'])<.005*q
              and abs(float(r['zero_V_ns'])-x)<.11 and abs(float(r['reverse_A'])-s*x)<.11,
              'diode calibration')
    compare("dump.csv",shared_dump.run)
    compare("heat-loss.csv",thermal_loss.run)
    compare("snubber-heat.csv",snubber_heat.run)
    compare('source-all.csv',source_study.compare,E/'source.csv',E/'source-dc.csv',E/'source-ramp.csv')
    compare('source-checked.csv',source_study.compare,
            *(E/f'source{k}.csv' for k in ('','-dc','-ramp','-reverse2','-reverse5')))
    compare('source-trip-paired.csv',source_trip.compare,E/'source-trip.csv',E/'source-trip2.csv')
    compare('split-summary.csv',source_trip.compare,E/'split.csv',split=True)
    compare('normal-summary.csv',source_study.compare,E/'normal.csv',split=True)
    normal=rows('normal-summary.csv')
    check(len(normal)==64 and all(r['status']=='consistent' and float(r['idle_A'])==0
          for r in normal),'ordinary source tap')
    for a,b in zip(normal[:32],normal[32:],strict=True):
        check(all(a[k]==b[k] for k in ('geometry','amps','nH','return'))
              and float(a['heat_uJ'])<float(b['heat_uJ'])
              and float(a['peak_V'])>float(b['peak_V']),'nominal resistor tradeoff')
    split=rows('split-summary.csv')
    check(len(split)==48 and all(x['status']=='consistent' and float(x['peak_A'])>80
          and float(x['idle_A'])==0 for x in split),'tapped return results')
    check(sum(float(x['fault_V'])>=150 for x in split)==4,'tapped overvoltage')
    fault_rows=rows('source-trip-paired.csv')
    check([sum(r['status']==x for r in fault_rows) for x in ('consistent','missing','disagreement')]
          ==[30,10,2],'fault returns')
    check(max(float(r['fault_V']) for r in fault_rows if r['status']=='consistent')>246,
          'overvoltage counterexample')
    for r,vector in zip(rows('manual-veto.csv'),manual_veto.combinations(),strict=True):
        case,path,rc=vector
        check((r['case'],r['broken'],int(r['qualify_ns']))==vector,'reset vector')
        manual_veto.verify(case,rc,r['outcome'])
        if r['outcome'] in ('missed','startup_enabled') or case=='startup_high':
            check(not r['coarse_ns'] and not r['refined_ns'],'missing trip classification')
        else:
            a,b=float(r['coarse_ns']),float(r['refined_ns'])
            check(abs(a-b)<1 and 10<b<12,'trip RC check')
    for suffix,factor in [('',1),('8',8)]:
        reset_race.verify(rows(f'reset-race{suffix}.csv'),factor)
        for r,vector in zip(rows(f'short-veto{suffix}.csv'),short_veto.vectors(),strict=True):
            case,path,shunt=vector
            check((r['case'],r['broken'],int(r['ohms']))==vector,'short pulse identity')
            delay=float(r['refined_ns']) if r['refined_ns'] else None
            short_veto.validate(case,shunt,r['outcome'],delay)
            check((delay is None and not r['coarse_ns']) or
                  abs(float(r['coarse_ns'])-delay)<.3,'short capture steps')
    compare('source-full.csv',source_study.compare,
            *(E/f'source{k}.csv' for k in ('','-dc','-ramp','-reverse2','-reverse5','-long')))
    compare('source-trip-full.csv',source_trip.compare,E/'source-trip.csv',E/'source-trip2.csv',
            E/'source-trip-long.csv')
    for name,counts in [('source-full.csv',[55,1,0]),('source-trip-full.csv',[33,7,2])]:
        check([sum(r['status']==x for r in rows(name)) for x in ('consistent','missing','disagreement')]
              ==counts,'longer initialization')
    paths=rows('source-all.csv')
    check(sum(r['status']=='consistent' for r in paths)==55,'initial return coverage')
    shared=[r for r in paths if r['nH']=='5' and r['return']=='shared']
    check(len(shared)==8 and all(float(r['idle_A'])>0 for r in shared),'idle conduction')
    thermal=rows('thermal-policy.csv')
    check(len(thermal)==216 and sum(x['status']=='over' for x in thermal)==59
          and sum(x['status']=='support_required' for x in thermal)==9,'thermal cases')
    reserve=[x for x in thermal if x['policy']=='reserve']
    check(len(reserve)==72 and all(x['status']=='modeled' and float(x['peak_C'])<=110
          and float(x['min_A'])>=15.625 for x in reserve),'holding reserve')
    isolated=rows('isolated.csv')
    check(len(isolated)==96 and sum(x['result']=='high_link' for x in isolated)==48
          and sum(x['fallback']=='work_exceeded' for x in isolated)==2,'isolated losses')
    for policy,total in [('fixed',3),('taper',9)]:
        check(sum(x['result']=='rest_and_wait' and x['policy']==policy for x in isolated)==total,
              'transfer outcomes '+policy)
    check(all(x['status']=='consistent' for x in gate_corners.summarize(E/'gate-corners.csv')),'gate')
    compare('shutdown-summary.csv',shutdown.compare,E/'shutdown.csv')
    compare('loop-combined.csv',fault_loop.compare,E/'loop.csv',E/'loop-two.csv')
    check(sum(bool(x['error']) for x in rows('loop-extra.csv'))==1,'failed normalization retained')
    for name,sim,failed in [('sense',sense_budget,1),('fast',fast_trip,2)]:
        summary=name+'-summary.csv'
        compare(summary,fault_loop.compare,E/(name+'.csv'),grid=sim.grid,count=48)
        check(sum(r['status']=='missing' for r in rows(summary))==failed,name)
        check(all(r['status'] in ('missing','consistent') for r in rows(summary)),name)
        repeats=[E/f'{name}-q{n}.csv' for n in (2,10,5)]
        compare(name+'-combined.csv',fault_loop.compare,E/(name+'.csv'),repeats,grid=sim.grid,count=48)
        check(all(r['status']=='consistent' for r in rows(name+'-combined.csv')),name+' overlap')
        for scale in (2,10,5):
            attempts=rows(f'{name}-q{scale}.csv')
            check(sum(bool(r['error']) for r in attempts)==(failed if scale==10 else 0),'solver history')
    for name in ['shutdown-summary.csv','loop-combined.csv']:
        check(all(r['status']=='consistent' for r in rows(name)),name)
    for r in rows('loop-combined.csv'):
        # Sensor-span crossings are retained counterexamples, never an operating limit.
        expect=r['uH']=='0.5' or (r['uH']=='2' and r['route']=='passive')
        check((float(r['peak_A'])>=80)==expect,'branch fault result')
    compare('range.csv',range_check.run)
    compare('range-complete.csv',range_check.run,True)
    check(capture(wide.evaluate,E/'wide.csv').splitlines()==[
        'ideal80 574 576 0.248664 1.10016e-12',
        'candidate165 574 576 0.248664 1.10016e-12'],'wide plant')
    for prefix,axis,accepted in [('wide-loaded','H',{1,2,3,4}),('wide','H',{3,4}),('combined','H',{2,3,4}),('precision','P',{1,4,5})]:
        attempts=rows(prefix+'-routes.csv')
        check(len(attempts)==5 and {int(r['seed']) for r in attempts}==set(range(1,6)),prefix)
        for row in attempts:
            check((row['result']=='passed')==(int(row['seed']) in accepted),prefix+' seeds')
            if row['result']=='passed':
                facts=json.loads((E/(prefix+'-seed'+row['seed']+'.json')).read_text())[axis]
                check(int(row['calibration_segments'])==facts['calibrated_routes']>=10
                      and float(row['achieved_MHz'])==facts['achieved_MHz']>=43.2
                      and max(facts['multiplier_ns'])*43.2<1000,prefix+' timing')
            else:
                check(row['result']=='wire calibration' and int(row['calibration_segments'])<10,
                      'rejected placement')
    for axis,counts in [('P',[7,8,7,8,7]),('H',[9,9,8,8,8])]:
        for r,seed,pieces in zip(rows(f'handoff-{axis}-routes.csv'),[2,1,3,4,5],counts,strict=True):
            check(int(r['seed'])==seed and int(r['calibration_segments'])==pieces<10
                  and int(r['warnings'])==30 and r['result']=='wire calibration',
                  'nominal correction calibration')
    loaded=json.loads((E/'loaded-timing.json').read_text())['H']
    check(loaded['calibrated_routes']>=10 and loaded['achieved_MHz']>=43.2
          and len(loaded['multiplier_ns'])==2 and all(0<x*43.2<1000 for x in loaded['multiplier_ns'])
          and loaded['utilization']['IOB']['used']==43,'support timing')
    for build,axes in [('proof-default','PH'),('proof-correction','PH'),('proof-wide','H'),
                       ('proof-combined','H'),('handoff-default','PH'),('handoff-wide','H'),
                       ('handoff-combined','H')]:
        data=json.loads((E/f'{build}.json').read_text())
        check(set(data)==set(axes),build+' stop inputs')
        for f in data.values():
            paths=f['multiplier_ns']
            check(f['calibrated_routes']>=10 and f['achieved_MHz']>=43.2
                  and len(paths)==2 and all(0<t*43.2<1000 for t in paths),build+' timing')
    replay=json.loads((E/'sensor-replay.json').read_text())
    jobs='lint test support loaded event range wide plant study validate compensate intersample motor tuning'.split()
    check(replay['steps']==[f'{s} {t}' for t in jobs for s in ('begin','pass')],'replay steps')
    check(set(replay['tables'])=={t+'.csv' for t in jobs[6:]+['early']},'table set')
    for name,item in replay['tables'].items():
        data=(E/name).read_bytes()
        check(data.count(b'\n')-1==item['records'] and hashlib.sha256(data).hexdigest()==item['sha256'],
              'sensor replay '+name)
    fixtures=json.loads((E/'sensor-routes.json').read_text())
    check(set(fixtures)=={'default','loaded','wide','combined','correction'},'sensor fixtures')
    for name,profiles in fixtures.items():
        check(set(profiles)==set('PH' if name in ('default','correction') else 'H'),'sensor axes')
        for axis,f in profiles.items():
            if (name,axis)==('correction','H'):
                check(f['result']=='fail' and f['calibrated_routes']==7 and 'multiplier_ns' not in f,
                      'retained calibration failure')
            else:
                check(f['result']=='pass' and f['calibrated_routes']>=10 and f['achieved_MHz']>=43.2
                      and len(f['multiplier_ns'])==2 and all(0<t*43.2<1000 for t in f['multiplier_ns']),
                      'post-interlock timing')
    print('Verified follow-up evidence including retained negative controls. HOLD.')

if __name__=='__main__':run()
