"""Bind the audit to the actual drawings, placement exports and simulations."""
import csv
import hashlib
import io
import math
import sys
from zipfile import ZipFile

from part_evidence import (ROOT,DESIGN,HERE,need,sets,unique,index,grouped,read,
                           digest,rows,verify_sha)


def placement(ref,p,row):
    """KiCad's position export uses positive Y up. Rotation is not negated."""
    f=p['footprint'].split(':',1)[-1]
    need(row['Ref']==ref and row['Side']==p['side'] and row['Package']==f and
         row['Val']==p['value'] and abs(float(row['PosX'])-p['x'])<=1.e-6
         and abs(float(row['PosY'])+p['y'])<=1.e-6 and
         abs(math.remainder(float(row['Rot'])-p['deg'],360.))<=1.e-6,'Placement mismatch '+ref)


def verify_groups(items,expected):
    used=set()
    for g in items:
        names=g['References'].split()
        need(len(names)==int(g['Quantity']) and names,'Quantity mismatch '+g['Manufacturer_PN'])
        for ref in names:
            need(ref not in used and ref in expected,'Duplicated or unexpected population '+ref)
            p=expected[ref]
            need((g['Manufacturer'],g['Manufacturer_PN'],g['Value'],g['Footprint'],g['Fit'])==
                 (p['maker'],p['mpn'],p['value'],p['footprint'],'DNP' if p['dnp'] else 'Fit'),
                 'Wrong suffix, package, value or variant '+ref)
            used.add(ref)
    sets(expected,used,'Parts list')


def action(part):
    if part['board_only']:
        return 'mount'
    return {'TEST_PAD':'test','WIRE_6MM2':'wire'}.get(part['mpn'],'omit' if part['dnp'] else 'fit')


def read_index(items,board):
    table=index(items,'ref')
    sets(board,table,'Drawing index')
    for ref,p in board.items():
        line=table[ref]
        need([p[k] for k in ['side','maker','mpn','function','value','footprint']]+[action(p)]==
             [line[k] for k in ['side','maker','code','function','value','footprint','action']],
             'Drawing population or code mismatch '+ref)
        pad1=[a for a in p['pads'] if a['pin']=='1']
        if pad1:
            need(len(pad1)==1 and math.dist([float(line['pin1_x_mm']),float(line['pin1_y_mm'])],
                [pad1[0]['x'],pad1[0]['y']])<.000002 and line['pin1_net']==pad1[0]['net'],
                'Wrong drawing pin 1 '+ref)
        need(abs(float(line['degrees'])-p['deg'])<=1.e-6 and
             abs(float(line['x_mm'])-p['x'])<=1.e-6 and abs(float(line['y_mm'])-p['y'])<=1.e-6,
             'Wrong drawing position '+ref)
    return table


def verify_placement(e,archive):
    if archive is None:
        positions=rows(e.folder/'RevB-H-all.csv')
        loaded=rows(e.folder/'RevB-H-fitted.csv')
        drawings={}
    else:
        with ZipFile(archive) as z:
            unique(z.namelist(),'archive name')
            need(e.info['assembly_labels']==len(e.board),'Missing assembly labels')
            need((e.info.get('module_contacts'),e.info.get('scan_bits'),e.info.get('power_origins'))==(120,40,27),
                 'Use a ZIP reviewed with all interface checks')
            def table(k):
                f=io.StringIO(z.read(k).decode('utf-8-sig'),newline='')
                return list(csv.DictReader(f,strict=True))
            for k,h in e.record['files'].items():
                need(hashlib.sha256(z.read('assembly/'+k)).hexdigest()==h,'Assembly file changed '+k)
            for name in ('power-origin.csv','module-pins.csv','scan-order.csv'):
                need(table('assembly/'+name)==rows(DESIGN/'out/electrical'/name),'Changed interface file '+name)
            drawings=read_index(table('drawings/index.csv'),e.board)
            verify_groups(table('assembly/component-bom.csv'),e.parts)
            verify_groups(table('assembly/lands-only.csv'),{ref:p for ref,p in e.features.items() if not p['board_only']})
            positions=table('assembly/RevB-H-all.csv')
            loaded=table('assembly/RevB-H-fitted.csv')
            for k in ['gate-inspection.csv','body-clearance.csv']:
                need(hashlib.sha256(z.read('assembly/'+k)).hexdigest()==digest(e.folder/k),'Changed drawing study '+k)
    all_parts=index(positions,'Ref')
    fitted=index(loaded,'Ref')
    sets(e.parts,all_parts,'Placement')
    sets([r for r,p in e.parts.items() if not p['dnp']],fitted,'Fitted placement')
    for ref,p in e.parts.items():
        placement(ref,p,all_parts[ref])
        if ref in fitted:
            placement(ref,p,fitted[ref])
    return drawings,all_parts


def fab_record(e,archive):
    if archive is None:
        return dict(status='skipped',reason='Live design only. No manufacturing archive supplied.')
    sys.path.insert(0,str(DESIGN/'independent'))
    from evidence import latest
    result=latest('fab',archive)
    if result['status']!='pass':
        return dict(status=result['status'],reason=' '.join(r['detail'] for r in result['cases'] if r['status']!='pass'))
    need(result['archive_sha256']==e.info['archive_sha256'] and result['board_sha256']==e.rev
         and result['cases'] and all(item['status']=='pass' for item in result['cases']),'Invalid fabrication comparison')
    return dict(status=result['status'],tool=result['tool'],pin=result['pin'],method=result['method'],
                results=result['cases'],archive_sha256=result['archive_sha256'],board_sha256=e.rev,
                evidence_sha256=digest(DESIGN/'out/independent/results/fab.json'))


def validate_studies(e):
    extra={}
    for name in ['bank-study','bank-moving','brake-options','isolated','bank-spectrum','bank-mix','socket-pattern','socket-power','headers',
                 'socket-limits','socket-options','ti-outline','carriers','dda','bank-choices','mold',
                 'shunt','phase-limits','sod-margin','jack-fit','flex-fit','trim-temperature','phase-trim','switch-sites','shield','packing','other-packing','socket-seating','switch-contact','notices','receiver','startup','ethernet-lands','lead-positions','lead-poses','lead-options','adjacent','adjacent-poses','adjacent-other']:
        data=read(e.folder/(name+'.json'))
        need(data['board_sha256']==e.rev,'Changed board '+name)
        for key,sha in data.get('inputs',data.get('sources',{})).items():
            choices=([ROOT/key] if name in ('headers','socket-limits','socket-options','ti-outline','carriers','dda','bank-choices','mold',
                 'shunt','phase-limits','sod-margin','jack-fit','flex-fit','trim-temperature','phase-trim','switch-sites','shield','packing','other-packing','socket-seating','switch-contact','notices','receiver','startup','ethernet-lands','lead-positions','lead-poses','lead-options','adjacent','adjacent-poses','adjacent-other') else
                     [e.folder/key,HERE/key,DESIGN/'fields'/key,ROOT/'revb'/key,DESIGN/key])
            files=[p for p in choices if p.is_file() and digest(p)==sha]
            need(len(files)==1,'Wrong study input '+key+' for '+name)
            extra[str(files[0].relative_to(ROOT))]=sha
        for key,sha in data['files'].items():
            verify_sha(e.folder/key,sha)
    return extra


def verify_centers(e,sites,nearby,patches,deposits):
    from thermal_pad import SOURCES,EXAMPLES,check_features,volumes
    e.centers=index(sites,'ref')
    expected={ref for ref,p in e.parts.items() if p['mpn'] in SOURCES}
    for table in [sites,nearby,patches,deposits]:
        sets(expected,{r['ref'] for r in table},'Regulator heat pads')
    e.deposits={}
    for ref in sorted(expected):
        site=e.centers[ref]
        k=e.parts[ref]['mpn']
        _,old,current=SOURCES[k]
        check_features(e.parts[ref])
        g=[r for r in nearby if r['ref']==ref and r['net']=='GND']
        need(site['mpn']==k and len(g)==int(site['ground_vias_8x8']) and g and
             min(float(r['gap_mm']) for r in g)==float(site['nearest_ground_drill_mm'])
             and int(site['drills_in_window'])==0,'Ground paths '+ref)
        nominal={**site,'print_area_mm2':float(site['print_area_mm2']),'lead_area_mm2':float(site['lead_area_mm2'])}
        for drawing,start in zip(EXAMPLES,(old,current),strict=True):
            cells=[r for r in patches if r['drawing']==drawing and r['ref']==ref]
            need(len(cells)==8 and sum(int(r['scenarios']) for r in cells)==50 and
                 all(r['mpn']==k and 0.<float(r['metal_with_print_pct'])<=100. for r in cells),'Overlay '+ref)
            entries=[r for r in deposits if r['ref']==ref and r['drawing']==drawing]
            check=list(volumes(nominal,drawing,EXAMPLES[drawing],f'{start}–{start+2}'))
            need(entries==[{key:str(v) for key,v in r.items()} for r in check],'Wrong foil table '+ref)
            for r in check:
                e.deposits[ref,drawing,r['foil_um']]=r


def verify_carriers(e,places,reels,numbers):
    from carriers import position
    e.tape=index(places,'ref')
    e.reels=grouped(reels,'mpn')
    e.outlines=grouped(numbers,'mpn')
    expected={k:p for k,p in e.parts.items() if p['maker']=='Texas Instruments'}
    sets(expected,e.tape,'Positions on TI reels')
    sets(e.sources.ti,e.reels,'Carrier list')
    sets(e.sources.ti,e.outlines,'TI measurements')
    for code,dev in e.sources.ti.items():
        bounds=dict(dev['dimensions'])
        if dev['thermal_pad_xy_mm']:
            bounds['thermal_x_mm'],bounds['thermal_y_mm']=dev['thermal_pad_xy_mm']
        by=index(e.outlines[code],'field')
        sets(bounds,by,'Dimension coverage '+code)
        for field,value in bounds.items():
            found=by[field]
            need(found['match']=='True' and found['package']==dev['package'] and
                 [float(t) for t in found['results_mm'].split()]==(value if isinstance(value,list) else [value]),
                 'Different package reading '+code+' '+field)
    for ref,p in expected.items():
        k=p['mpn']
        selected=[]
        for line in e.reels[k]:
            need(line['review_nominal'] in ('True','False'),'Expected pocket check '+ref)
            clean={field:(float(v) if field.startswith('spare_') else v) for field,v in line.items()}
            clean['review_nominal']=line['review_nominal']=='True'
            selected.append(clean)
        calculated=position(p,e.sources.ti[k],selected)
        need(e.tape[ref]=={k:str(v) for k,v in calculated.items()},'Carrier or orientation mismatch '+ref)


def verify_spectrum(e,bulk):
    """Compare the independently replayed sites and AC current against the cycle study."""
    sets(bulk,e.spectrum,'Spectral bank')
    for ref,records in e.spectrum.items():
        base={(v['label'],float(v['regen_A'])):float(v['ac_A']) for v in e.bank[ref]}
        required=set(base)|{(case,amps) for case in ('aged_matched','mixed_life','mixed_life_low',
                'mixed_life_fast') for amps in (30.,90.)}
        need(len(records)==len(required)==44,'Missing capacitor waveform '+ref)
        for x in records:
            k=x['label'],float(x['regen_A'])
            need(k in required and x['mpn']==e.parts[ref]['mpn'] and x['port']==e.parts[ref]['function'],
                 'Wrong spectral location or repeated trial '+ref)
            required.remove(k)
            ac=float(x['ac_A'])
            bands=math.hypot(*(float(x[v]) for v in ('below10k_A','from10k_to100k_A','at_or_above100k_A')))
            need(math.isclose(ac,bands,abs_tol=1.e-9) and
                 (k not in base or math.isclose(ac,base[k],abs_tol=1.e-8)) and
                 x['ac_above_100k_point']==str(ac>3.2),'Changed ripple current at '+ref)


def verify_socket(e,pattern,runs,maxima,contacts):
    RAILS=('5V','3V3','GND')
    LIMIT=.300
    original=rows(e.folder/'module-check.csv')
    pins={t['ref']+'.'+t['pin']:t['required'] for t in original if t['required'] in RAILS}
    need([sum(v==k for v in pins.values()) for k in RAILS]==[5,6,17],'Check actual module ratings')
    for id_,net in pins.items():
        ref,n=id_.split('.')
        pad,=[q for q in e.board[ref]['pads'] if q['pin']==n]
        need(pad['net']==net,'Socket supply no longer agrees with the module')
    e.sockets={}
    expected={(r,str(i)) for r in ('J2501','J2502') for i in range(1,61)}
    need(len(pattern)==len(expected)==120,'Lost socket inspection')
    for a in pattern:
        k=a['ref'],a['pin']
        need(k in expected and a['conflict']=='False' and float(a['clearance_mm'])>0.,'Wrong socket strip')
        expected.remove(k)
        rec=next(q for q in e.board[a['ref']]['pads'] if q['pin']==a['pin'])
        need(a['net']==rec['net'],'Signal changed on socket')
    report=read(e.folder/'socket-pattern.json')
    need(report['conflicts']==0 and report['checked']==120 and
         report['guideline']['two_rigid_pairs']=='discrepancy','Mounting review required')
    verify_sha(DESIGN/'out/fields/metal.zip',report['metal'])
    verify_sha(ROOT/'docs/datasheets/hirose_df40.pdf',report['source'])
    power=read(e.folder/'socket-power.json')
    need(power['mesh_mm']==[.07,.05] and power['limit_per_pin_A']==LIMIT,'Contact comparison changed')
    tags=('equal','higher','low','open')
    choices={('equal',None,r,r,module) for r in (5.,20.,45.,90.) for module in (0.,20.,50.)}
    for pin in pins:
        choices.update({('higher',pin,20.,90.,0.),('low',pin,45.,5.,0.),('low',pin,45.,5.,20.),
                        ('open',pin,20.,None,0.),('open',pin,90.,None,0.)})
    for matrix in power['transfer'].values():
        for k in RAILS:
            sets(matrix[k]['pins'],[p for p in pins if pins[p]==k],'Resistance matrix '+k)
    groups=grouped(runs,'case')
    need(set(groups)=={'study','high'} and len(runs)==38*len(choices),'Lost load comparison')
    for mode,v in groups.items():
        by=grouped(v,'event')
        need(len(by)==19,'Missing switching state')
        for event,rows_ in by.items():
            found={(q['distribution'],q['changed'] or None,float(q['contact_mOhm']),
                   float(q['exceptional_mOhm']) if q['exceptional_mOhm'] else None,
                   float(q['module_series_mOhm'])) for q in rows_}
            need(found==choices,'Lost resistance comparison')
    for tag in tags:
        sub=[q for q in runs if q['distribution']==tag]
        need(sum(int(t['excess_contacts'])>0 for t in sub)==power['cases'][tag]['over'],
             'Changed excess current count')
    for table in (maxima,contacts):
        need(set(pins)=={t['pin'] for t in table} and all(t['net']==pins[t['pin']] for t in table),
             'Socket power pin reassignment')
        need(all(math.isfinite(float(t['current_A'])) for t in table),'Nonfinite contact current')
    need(len(contacts)==38*28*4,'Missing contact detail')
    for group in grouped(contacts,'pin').values():
        need(len(group)==38*4,'Contact detail count')
    for ref in ('J2501','J2502'):
        sites=[a for a in pattern if a['ref']==ref]
        g=[v for v in maxima if v['pin'].split('.')[0]==ref]
        record={'strips':len(sites),'min_um':min(1.e3*float(v['clearance_mm']) for v in sites)}
        for tag in tags:
            cand=[v for v in g if v['distribution']==tag]
            need({v['pin'] for v in cand}=={k for k in pins if k.startswith(ref+'.')},'Missing pin peak')
            worst=max(cand,key=lambda q:abs(float(q['current_A'])))
            record[tag]=dict(pin=worst['pin'],current=abs(float(worst['current_A'])),event=worst['event'],
                distribution=worst['distribution'],net=worst['net'],exceeded=abs(float(worst['current_A']))>LIMIT+1.e-9)
        e.sockets[ref]=record
        if ref in e.shapes:
            e.shapes[ref]['restricted']=[[a['pin'],float(a['x0_mm'])+.10,float(a['y0_mm'])+.22,
                    .20,.44,round(1.e3*float(a['clearance_mm']),2)] for a in sites]
    e.socket_power=power['cases']
    e.socket_limits=read(e.folder/'socket-limits.json')
    vectors=rows(e.folder/'socket-common.csv')
    need(len(vectors)==34 and len(e.socket_limits['changed'])==power['classification_changes'],
         'Missing mesh-sensitive cases')
    scenarios=rows(e.folder/'socket-options.csv')
    need(len(scenarios)==288 and all(int(a['patterns'])==(80 if a['one_open']=='True' else 32)
         for a in scenarios),'Check added-resistor cases')
    e.socket_common=[q for q in vectors if q['h_mm']=='0.05']
    need(len(e.socket_common)==17,'Missing equal contact cases')


def verify_headers(e,data):
    e.headers=grouped(data,'ref')
    refs={r for r,v in e.parts.items() if v['mpn'].startswith('BM') and 'GHS-TBT' in v['mpn']}
    sets(refs,e.headers,'JST header population')
    need(len(refs)==10 and len(data)==98*8,'Incomplete JST coverage')
    for ref,records in e.headers.items():
        p=e.parts[ref]
        allowed={(pin['pin'],pin['net'],trial,case) for pin in p['pads']
                for trial in ('center','tight','study','loose') for case in ('illustrative','half')}
        need(all(q['mpn']==p['mpn'] for q in records) and len(allowed)==len(records)
             and {(q['pin'],q['net'],q['trial'],q['case']) for q in records}==allowed,
             'Missing or duplicate header contact '+ref)
        if ref in e.shapes:
            e.shapes[ref]['tails']=[[q['pin'],*[float(q[k]) for k in
                   ('terminal_x_mm','terminal_y_mm','width_mm','depth_mm')]] for q in records
                   if q['trial']=='center' and q['case']=='illustrative']


def verify_mix(e,bulk,table):
    """Every placement must be tried as the exceptional part as well as a neighbor."""
    cases={(label,i,r) for label in ('mixed_esr','stacked','mixed_life','mixed_life_fast')
           for i in (30.,90.) for r in bulk}
    e.mix=grouped(table,'ref')
    sets(bulk,e.mix,'Mixed-age bank')
    for ref,items in e.mix.items():
        need(len(items)==128 and cases=={(q['label'],float(q['regen_A']),q['changed_ref']) for q in items},
             'Missing outlier contact at '+ref)
        for q in items:
            need(q['port']==e.parts[ref]['function'] and
                 q['changed_port']==e.parts[q['changed_ref']]['function'] and
                 math.isfinite(float(q['ac_A'])),'Wrong outlier phase')


def verify_shunts(e,gains,windows):
    from phase_limits import LEGS,DIRECTIONS,MPN,USES,REFS,FITTED,feasibility
    e.reference_window=list(feasibility(windows))
    for a,b in zip(rows(e.folder/'phase-reference.csv'),e.reference_window,strict=True):
        need(a=={k:str(v) for k,v in b.items()},'Reference resistance calculation changed')
    meta=read(e.folder/'shunt.json')
    limits=read(e.folder/'phase-limits.json')
    trials={r['label'] for r in meta['assumptions']}
    need(meta['refinement_ok'] and len(trials)==14 and meta['paths_per_trial']==16
         and meta['changes']['mesh_change_uOhm']<=1. and meta['changes']['mesh_change_A']<=.20
         and limits['uses']==USES and limits['fitted_ohm']==FITTED and tuple(limits['steps'])==REFS,
         'Check shunt study conditions')
    e.shunt=grouped(gains,'ref')
    e.phase={}
    sets({r for r,p in e.parts.items() if p['mpn']==MPN},e.shunt,'Shunt contacts')
    need(len(e.shunt)==7,'One sensor per phase and shared branch')
    blocks=grouped(windows,'SH')
    for ref,group in e.shunt.items():
        key=e.parts[ref]['function'].split('.')[0]
        branch=key=='IN'
        paths=('far','middle','near','single') if branch else ('upper','lower')
        expected={(t,p) for t in trials for p in paths}
        need(len(group)==len(expected) and expected=={(g['trial'],g['path']) for g in group},'Joint test coverage '+ref)
        for g in group:
            extra=float(g['added_uOhm'])
            need(g['key']==key and g['mpn']==MPN and float(g['h_mm'])==meta['meshes'][-1] and
                 abs(500.+extra-float(g['effective_uOhm']))<1.e-6 and
                 abs(float(g['apparent_at_60_A'])-(500.+extra)*.12)<1.e-6 and
                 0.<float(g['joint_60_mW']) and float(g['positive_A'])>0.>float(g['negative_A']),
                 'Shunt coverage or conversion '+ref)
        if branch:
            continue
        sample=blocks[ref]
        needed={(t,p,d,r) for t,p in expected|{('ideal','both')} for d in DIRECTIONS for r in REFS}
        need(len(sample)==len(needed) and
             {(a['trial'],a['path'],a['direction'],float(a['r_ohm'])) for a in sample}==needed,
             'Missing phase comparator case '+ref)
        fitted=[t for t in sample if t['fitted']=='True']
        for a in sample:
            need(a['leg']==key and (a['fitted']=='True')==(float(a['r_ohm'])==FITTED)
                 and 0.<float(a['earliest_A'])<float(a['nominal_A'])<float(a['latest_A']),
                 'Comparator thresholds '+ref)
            for name,mpn in USES.items():
                p=e.parts[a[name]]
                need(p['function']==key+'.'+name and p['mpn']==mpn and not p['dnp'],'Wrong phase use '+ref)
        for name in USES:
            e.phase[fitted[0][name]]=fitted
    need(len(e.phase)==len(LEGS)*len(USES) and len(blocks)==len(LEGS),'Phase threshold coverage')


def collect(e,archive,*,secondary=True):
    e.drawings,e.placed=verify_placement(e,archive)
    e.more=validate_studies(e)
    from adjacent_review import compare
    compare(e)
    from lead_review import reconcile as check_frames
    check_frames(e)
    from startup_review import inspect as start_checks
    start_checks(e)
    from pickup_review import inspect as pickup_checks
    pickup_checks(e)
    from notices import validate
    e.changes=validate(e)
    e.receiver=read(e.folder/'receiver.json')
    need(not e.receiver['fpga_decoder_connected'] and
         len(rows(e.folder/'input-paths.csv'))==e.receiver['provisional']['routes']==8 and
         len(rows(e.folder/'receiver-cases.csv'))==e.receiver['provisional']['cases']==30,
         'Review updated encoder coverage')
    e.notice_counts=read(e.folder/'notices.json')['counts']
    from thermal_review import thermal_sites
    e.thermal=thermal_sites(e)
    from plotted import inspect
    inspect(e,archive)
    from ethernet_lands import checks,validate as validate_tvs
    validate_tvs(e.parts['U2402'])
    e.ethernet_source=rows(e.folder/'ethernet-lands.csv')
    checks(e.ethernet_source)
    e.tvs=e.ethernet_plot if archive else e.ethernet_source
    e.leader=read(e.folder/'ethernet-lands.json')['datum']
    need(e.leader['origin']=='body','Recheck the corner dimension leaders')
    e.printing=read(e.folder/'print.json')
    e.jack=read(e.folder/'model-gaps.json')['jack']
    import shield_contact as shield
    shield.assignments(e.parts)
    from packing import check_bat
    e.diode=read(e.folder/'packing.json')['diode']
    need(check_bat([])==e.diode,'Changed diode packing check')
    e.packing=index(rows(e.folder/'chip-packing.csv'),'code')
    sets(e.packing,e.sources.chips,'Unmatched passive packing list')
    for k,details in e.packing.items():
        positions=[r for r in e.parts.values() if r['mpn']==k]
        need(details['exact_file_sha256']==e.sources.chips[k]['sha256'] and
             len(positions)==int(details['placements']) and
             sum(not r['dnp'] for r in positions)==int(details['fit']),'Missing packing assignments '+k)
    from other_packing import register,orient,cross,ORIENTATION
    e.carried=index(rows(e.folder/'other-carriers.csv'),'mpn')
    packs=register()
    sets(e.carried,packs,'Carrier list')
    for code,pack in packs.items():
        positions=[v for v in e.parts.values() if v['mpn']==code]
        row=cross(code,e.sources.other['devices'][code],pack,positions)
        need(e.carried[code]=={k:'' if v is None else str(v) for k,v in row.items()},'Reel mismatch '+code)
    e.directions=index(rows(e.folder/'other-orientations.csv'),'ref')
    sets(e.directions,{k for k,v in e.parts.items() if v['mpn'] in ORIENTATION},'Carrier orientations')
    for ref,record in e.directions.items():
        need(record=={k:str(v) for k,v in orient(e.parts[ref]).items()},'Feeder angle changed '+ref)
    e.shield=read(e.folder/'shield.json')
    need(e.shield['first']['net']=='GND' and e.shield['status']=='unverified installation',
         'Recheck shield clearance and application')
    e.fab=fab_record(e,archive) if secondary else dict(status='skipped',reason='Fixture')
    def table(k):
        return rows(e.folder/(k+'.csv'))
    from switch_contact import TOLL,TERMINALS,scene,surface,lead_checks
    body,raised,stats=surface(scene())
    floors=read(e.folder/'switch-contact.json')
    need(all(stats[k]==floors[k] for k in stats),'Changed STEP or registration')
    for old,new in zip(table('switch-foot'),lead_checks(body),strict=True):
        need(old=={k:str(v) for k,v in new.items()},'Incorrect metal at switch lead')
    e.footprints=grouped(table('switch-contacts'),'ref')
    sets(e.footprints,{r for r,p in e.parts.items() if p['mpn']==TOLL},'Power switch contacts')
    openings=grouped(table('switch-apertures'),'ref')
    sets(e.footprints,openings,'Power switch positions')
    for ref,r in e.footprints.items():
        need([v['terminal'] for v in r]==list(TERMINALS),'Missing face '+ref)
        for t,n in zip(r,[1,7,42],strict=True):
            matched=[v for v in openings[ref] if v['terminal']==t['terminal']]
            need([int(v['hole']) for v in matched]==list(range(1,n+1)) and
                 float(t['floor_mm2'])==body[t['terminal']].area and
                 float(t['projected_mm2'])==sum(float(u['projected_mm2']) for u in matched)
                 and int(t['qty'])==n and float(t['rotation_deg'])==e.parts[ref]['deg'],
                 'Wrong paste coverage '+ref)
    from socket_seating import generate
    from types import SimpleNamespace
    baseline=generate(e.parts)
    for label,items in baseline.items():
        actual=table(label)
        expect=[{k:'' if v is None else str(v) for k,v in row.items()} for row in items]
        need(actual==expect,'Stale assembly trial '+label)
    e.seat=SimpleNamespace(windows=baseline['foot-window'],miss=baseline['foot-witness'],
                           pairs=baseline['rigid-pair'])
    import flex_fit
    chips=read(e.folder/'chip-sources.json')
    all_flex=grouped(table('flex-sites'),'ref')
    sets(all_flex,{r for r,t in e.parts.items() if t['mpn'] in flex_fit.CASES},'Wrong flexible capacitor set')
    e.flex={}
    for ref,items in all_flex.items():
        f=e.parts[ref]
        need(len(items)==4,'Missing land variant '+ref)
        for a,b in zip(items,flex_fit.site(f,chips[f['mpn']]['dims_mm']),strict=True):
            need(all(a[k]==str(v) for k,v in b.items()),'Stale KEMET geometry '+ref)
        e.flex[ref]=items[-1]
        need(float(e.flex[ref]['patch_mm2'])>0.,'Check capacitor overlap '+ref)
    from jack_fit import compare,vectors,lateral,ORDER,SOURCE
    jack_pdf=read(HERE/'maker-sources.json')[SOURCE]
    jack_footprint=e.parts['J2401']
    need(jack_footprint['mpn']==ORDER,'Wrong Ethernet order')
    verify_sha(ROOT/jack_pdf['path'],jack_pdf['sha256'])
    e.bores=compare(jack_footprint,vectors(ROOT/jack_pdf['path']))
    for row,entry in zip(table('jack-holes'),e.bores,strict=True):
        need(row=={k:str(v) for k,v in entry.items()},'Wrong Ethernet drill claim')
    e.cutout=[]
    for entry in table('jack-panel'):
        expected=lateral(*(float(entry[q]) for q in ('yaw_deg','offset_mm','cutout_mm')))
        need(all(abs(float(entry[k])-v)<1.e-9 for k,v in expected.items()),'Stale cutout input')
        e.cutout.append(expected)
    sets({(w['cutout_mm'],w['yaw_deg'],w['offset_mm']) for w in e.cutout},
         {(a,t,y) for a in (16.6,16.8) for t in (0.,.10,.25,.50,1.) for y in (0.,.025,.05,.10)},'Cutout grid')
    need(len(e.cutout)==40,'Duplicate panel cases')
    verify_shunts(e,table('shunt-gain'),table('phase-limits'))
    from application_review import repeat_trim,verify_switching
    repeat_trim(e)
    verify_switching(e)
    e.sod=grouped(table('sod-margins'),'ref')
    sets(e.sod,{r for r,p in e.parts.items() if p['mpn']=='BAT54H,115'},'Diode mask coverage')
    e.sod_drawing=read(e.folder/'sod-margin.json')['drawing']
    for ref,parts in e.sod.items():
        wanted={(pin,a) for pin in ('1','2') for a in (.025,.05,.075,.1)}
        pads={q['pin']:q for q in e.parts[ref]['pads'] if q['pin']}
        need(len(parts)==8 and {(t['pin'],float(t['trial_mm'])) for t in parts}==wanted,
             'Missing diode mask alternatives '+ref)
        for v in parts:
            pad=pads[v['pin']]
            need(v['net']==pad['net'] and (v['actual']=='True')==(float(v['trial_mm'])==pad['mask_margin_mm'])
                 and math.dist([float(v['center_x_mm']),float(v['center_y_mm'])],[pad['x'],pad['y']])<1.e-6,
                 'Diode mask no longer aligns '+ref)
    e.mold=index(table('mold'),'mpn')
    sets(e.mold,{*read(e.folder/'ti.json')['devices'],'BAT54H,115','2EDN8534FXTMA1'},'Mold note coverage')
    for ref,p in e.parts.items():
        if p['mpn'] not in e.mold:
            continue
        shape=e.mold[p['mpn']]
        w,h=[float(shape[s]) for s in ('width_mm','length_mm')]
        if p['deg']%180.:
            w,h=h,w
        need([float(e.bodies[ref][s]) for s in ('w','h','dz')]==[w,h,float(shape['height_mm'])],
             'Stale mechanical envelope '+ref)
    verify_centers(e,table('dda-sites'),table('dda-vias'),table('dda-patches'),table('dda-print'))
    verify_carriers(e,table('carrier-placements'),table('carriers'),table('ti-outline'))
    verify_headers(e,table('headers'))
    verify_socket(e,table('socket-pattern'),table('socket-power'),table('socket-maxima'),table('socket-pins'))
    e.bank=grouped(table('bank-parts'),'ref')
    e.moving=grouped(table('bank-moving-parts'),'ref')
    bulk={r for r,p in e.parts.items() if p['mpn']=='B40910A0107M100'}
    e.stripe=index(table('bank-polarity'),'ref')
    sets(bulk,e.stripe,'Capacitor stripe')
    for ref in bulk:
        p=e.parts[ref]
        r=e.stripe[ref]
        positive,=[i for i in p['pads'] if i['pin']=='1']
        negative,=[i for i in p['pads'] if i['pin']=='2']
        sign='left' if negative['x']<positive['x'] else 'right'
        need(negative['net']=='GND' and positive['net']=='LINK' and
             (r['mpn'],r['negative_mark'],r['voltage_mark'])==(p['mpn'],sign,'K') and
             float(r['drawing_ccw_deg'])=={'left':90.,'right':270.}[sign] and
             all(float(r[n+'_'+axis+'_mm'])==site[axis] for n,site in [('negative',negative),('positive',positive)]
                 for axis in ('x','y')),'TDK polarity '+ref)
    e.spectrum=grouped(table('bank-spectrum'),'ref')
    verify_spectrum(e,bulk)
    verify_mix(e,bulk,table('bank-mix-sites'))
    sets(bulk,e.bank,'Installed link bank')
    sets(bulk,e.moving,'Moving link bank')
    for r in bulk:
        need(all(p['mpn']==e.parts[r]['mpn'] and p['key']==e.parts[r]['function'] for p in e.bank[r]),
             'Wrong capacitor '+r)
        need(len(e.moving[r])==15 and len(e.bank[r])==len(table('bank-cycles')),'Incomplete bank history '+r)
    e.floating={}
    for m in table('isolated-map'):
        for typ,r in m.items():
            if typ=='leg':
                continue
            need(r in e.parts and r not in e.floating and e.parts[r]['function']==m['leg']+'.'+typ,
                 'Wrong floating supply map '+r)
            e.floating[r]=typ
    e.short=table('sensor-short')
    e.charge=table('sensor-charge')
    e.iso=table('isolated-supply')
    need(len(e.floating)==72 and len(e.short)==36 and len(e.iso)==216 and len(e.charge)==24,'Floating supply coverage')
    return e
