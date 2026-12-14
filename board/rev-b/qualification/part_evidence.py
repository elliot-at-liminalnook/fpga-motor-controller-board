"""Join independent manufacturer expectations to the observed B assembly.

Reading an order code or a pin label out of KiCad does not establish its
meaning. Only use the observed attributes to select a manufacturer record.
Missing or conflicting expected data must remain visible.
"""
from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path
import re
from inventory import BOARD,ROOT,DESIGN,OUT,PADS,digest,index,rows

VERIFIED='verified within scope'
PARTIAL='partial'
MISSING='unverified'
PROBLEM='discrepancy'
NA='N/A'
LEVELS=(PROBLEM,MISSING,PARTIAL,VERIFIED,NA)
LIVE=OUT/'live'
HERE=Path(__file__).resolve().parent


def need(ok,message):
    if not ok:
        raise ValueError(message)


def unique(values,context):
    seen=set()
    for k in values:
        need(k and k not in seen,'Duplicate or empty '+context+': '+str(k))
        seen.add(k)
    return seen


def read(path):
    return json.loads(path.read_text())


def grouped(items,key):
    out=defaultdict(list)
    for item in items:
        out[item[key]].append(item)
    return out


def compact(value):
    return json.dumps(value,ensure_ascii=False,separators=(',',':'),allow_nan=False)


def natural(text):
    return tuple(int(v) if v.isdigit() else v for v in re.split('(\\d+)',text))


def combine(items):
    seen=set(items)
    need(seen and seen.issubset(LEVELS),'Invalid audit status '+str(seen))
    return next(k for k in LEVELS if k in seen)


def number(v,places=4):
    return f'{float(v):.{places}g}' if v not in (None,'') else 'unavailable'


def verify_sha(path,expected):
    need(path.is_file() and digest(path)==expected,'Missing or changed evidence '+str(path))


def sets(a,b,label):
    left,right=set(a),set(b)
    need(left==right,f'{label} coverage. Missing {sorted(left-right)[:8]}, extra {sorted(right-left)[:8]}')


def observe(live):
    """Pin one coherent board, source set and master quantity list."""
    revision=digest(BOARD)
    rec=read(live/'reconciliation.json')
    need(rec['board_sha256']==revision and not rec['mismatches'],'Unreconciled live assembly')
    source=read(live/'source.json')
    need(source[BOARD.name]==revision,'Stale parts source')
    sets(source,[p.name for p in BOARD.parent.glob('*.kicad_sch')]+[BOARD.name],'Source')
    for k,v in source.items():
        verify_sha(BOARD.parent/k,v)
    for k,v in rec['files'].items():
        home=(DESIGN/'out/physical' if k=='placement.csv' else live if k.startswith('RevB-H-')
              else DESIGN/'out/electrical')
        verify_sha(home/k,v)
    return revision,rec


def assembly(archive,live=LIVE):
    rev,rec=observe(live)
    if archive is None:
        return live,rec,None
    seal=digest(archive)
    verified=live.parent/('archive-'+seal[:12])
    info=read(verified/'archive-review.json')
    need(info['archive_sha256']==seal and info['identity']['stage']=='manufacturing-review'
         and info['board_sha256']==rev and rec['counts']==info['counts'],'Archive identity conflict')
    for f,sha in info['inventory'].items():
        verify_sha(verified/f,sha)
    for f in ['board.json','observed-pins.csv','source.json']:
        verify_sha(live/f,info['inventory'][f])
    rec=read(verified/'reconciliation.json')
    need(rec['archive'] and rec['board_sha256']==rev and not rec['mismatches'],'Unreconciled archived parts')
    return verified,rec,info


def validation(live=LIVE):
    """Explicitly bind pre-existing outputs to the board and tested upstream inputs."""
    rev,rec=observe(live)
    for k in ['ti','devices','module-check','print','toll','model-gaps','model-input',
              'chip-families','chip-circuits','logic-startup','local-rails','supply-short','permission-cuts',
              'fanout','phy-corner','phy-process','phy-layout','terminal-fit','switch-duty']:
        m=read(live/(k+'.json'))
        need(rev in [m.get(t) for t in ('sha256','board_sha256','board')],'Unmatched '+k+' study')
    for k,v in read(live/'chip-circuits.json')['inputs'].items():
        verify_sha(live/k,v)
    for k,v in read(live/'terminal-fit.json')['inputs'].items():
        verify_sha(live/(k+'.json'),v)
    for k,v in read(live/'terminal-fit.json')['files'].items():
        verify_sha(live/k,v)
    families=read(live/'chip-families.json')
    verify_sha(live/'chip-families.csv',families['csv'])
    verify_sha(live/'chip-sources.json',families['sheets'])
    sw=read(live/'switch-duty.json')
    for k,v in sw['files'].items():
        verify_sha(DESIGN/'out'/'fields'/'edges'/('fit_'+k+'.csv'),v)
    for k,v in sw['evidence'].items():
        verify_sha(live/k,v)
    need(all(not a for a in read(live/'ti.json')['failures'].values()),'Check TI failures')
    other=read(live/'devices.json')
    need(not other['wrong'] and not other['violations'],'Check device failures')
    return rec


class Sources:
    """Reference locators and local hashes. A web observation is not a byte seal."""
    def __init__(self,folder=LIVE):
        self.folder=folder
        self.parts={}
        self.items=[]
        self.checked=set()
        self.ids=defaultdict(list)
        self.ti=read(folder/'ti.json')['devices']
        self.carriers=read(HERE/'ti-carriers.json')
        sets(self.ti,self.carriers,'Carrier sources')
        self.other=read(folder/'devices.json')
        self.chips=read(folder/'chip-sources.json')
        self.family=index(rows(folder/'chip-families.csv'),'code')
        self.available=read(HERE/'order-observations.json')
        need(set(self.available)<=self.family.keys(),'Missing listed passive')
        self.sheets={r['sha256']:r for r in (q.get('land_source') for q in self.chips.values()) if r}
        from order_families import YBOOKS
        for k,(sha,url,revision) in YBOOKS.items():
            self.sheets[sha]=dict(sha256=sha,url=url,revision=revision,path='docs/datasheets/revb/yageo-'+k+'.pdf')
        sets(self.chips,self.family,'Chip order')
        unique([*self.chips,*self.ti,*self.other['devices']],'manufacturer ordering code')
        for code in self.chips:
            self.passive(code)
        for code in self.ti:
            self.texas(code)
        for code in self.other['devices']:
            self.remaining(code)
        self.changes=read(HERE/'changes.json')
        for name,item in self.changes.items():
            for code,page in item['orders'].items():
                need(code in self.parts and self.parts[code]['maker']==item['maker'],
                     'Notice has wrong supplier or suffix '+name+' '+code)
                rev=dict(item,revision=name+' dated '+item['date'])
                self.add(code,'Change notice. '+item['topic'],rev,
                         f"PDF p. {page} order row, pp. {item['pages']} change details")
                self.items[-1]['observation']=item['fact']
        unique([r['source_id'] for r in self.items],'source identifier')

    def add(self,code,typ,r,where=''):
        path=r.get('path')
        location=where or r.get('pages') or r.get('section')
        rev=r.get('revision') or 'Consulted '+r['observed']
        key=code+'#'+str(1+len(self.ids[code]))
        need(location and rev and r['url'].startswith('https://'),'Missing source locator '+key)
        if path:
            file=(ROOT/path).resolve()
            need(file.is_relative_to(ROOT),'Source outside project')
            if (file,r['sha256']) not in self.checked:
                verify_sha(file,r['sha256'])
                self.checked.add((file,r['sha256']))
            sha=r['sha256']
            fact=r.get('fact_sha256','')
            if fact:
                need(r['sha256']==r['source_sha256'] and hashlib.sha256(r['fact'].encode()).hexdigest()==fact,
                     'Document or description changed '+key)
        else:
            sha=r.get('source_sha256') or ''
            fact=r['fact_sha256']
            need(hashlib.sha256(r['fact'].encode()).hexdigest()==fact,'Changed web observation '+key)
        self.ids[code].append(key)
        self.items.append(dict(source_id=key,mpn=code,kind=typ,revision=rev,locate=location,
               url=r['url'],sha256=sha,path=path or '',provenance=r.get('provenance','Manufacturer' if path
               else 'Web observation. No source-file hash. Use only as a lead.'),
               observation_sha256=fact,observation=r.get('fact','')))

    def passive(self,k):
        spec=self.chips[k]
        fam=self.family[k]
        need(spec['code']==k and spec['maker']==fam['maker'] and spec['sha256']==fam['single_code_sha256']
             and not fam['errors'],'Unreconciled passive '+k)
        self.add(k,'Part sheet',spec)
        order=self.sheets[fam['family_sha256']]
        need(order['url']==fam['family_url'],'Unexpected family source '+k)
        self.add(k,'Ordering and dimensions',order,fam['family_pages'])
        from packing import packing_key
        _,page,where=packing_key(k)
        self.add(k,'Reel quantity and tape',order,f'{page}, {where}')
        if k in self.available:
            self.add(k,'Supplier listing',self.available[k])
        if spec.get('land_source'):
            self.add(k,'Land pattern',spec['land_source'])
            if k=='C1206C102KGRACTU':
                self.add(k,'Coating and cleaning access',spec['land_source'],'23, Application Guide')
        info=(str(spec['nominal'])+' '+spec['unit']+' ±'+spec['tolerance']+' '+str(spec['coefficient'])+
              '. Temperature °C '+str(spec['temperature_C'])+'.')
        if spec['DC_limit_V'] is not None:
            info+=f" DC voltage class {spec['DC_limit_V']} V."
        if spec['W_at_70C'] is not None:
            info+=f" Rated {spec['W_at_70C']} W at 70 °C."
        self.parts[k]=dict(kind='Chip',maker=spec['maker'],identity=fam['result'],package=spec['case'],
            order=fam['packing']+'. '+fam['outline'],limits=info,dimensions=compact(spec['dims_mm']),
            polarity=spec['polarity'],identity_action=fam['next'])

    def texas(self,k):
        d=self.ti[k]
        where=d['source']['pages']
        if k in ('LM5013DDAR','LM5164DDAR'):
            where+=', R-PDSO-G8 and thermal layout pp. '+('32–34' if k=='LM5013DDAR' else '31–33')
        if k=='TPD4E05U06DQAR':
            where+=', alternate DQA0010B pp. 31–33'
        self.add(k,'Package, ordering, pins and limits',d['source'],where)
        self.add(k,'Carrier and tape orientation',self.carriers[k])
        for row in d['extra']:
            self.add(k,'Supplement',row)
        info=f"Order temperature °C {d['order_table_C']}. Moisture level {d['msl']}, floor life {d['floor_life']}. Peak reflow {d['reflow_peak_C']} °C."
        dim=dict(d['dimensions'])
        if d['thermal_pad_xy_mm']:
            dim['exposed_pad_mm']=d['thermal_pad_xy_mm']
        self.parts[k]=dict(kind='TI',maker='Texas Instruments',identity=VERIFIED,package=d['package'],
            order=f"Mark {d['marking']}. Addendum {d['source'].get('addendum','see order table')}. "+d['notes'],
            limits=info,dimensions=compact(dim),polarity='Top assembly view. Orient pad 1 and check exposed pads against the package drawing.',
            identity_action='Verify actual ground construction and stencil.' if k=='TPD4E05U06DQAR' else 'Check reel labels and revision before release.')

    def remaining(self,k):
        spec=self.other['devices'][k]
        for name,data in read(HERE/'step-sources.json').items():
            if name in spec['sources']:
                need(self.other['files'].get(name)==data,'Different dimensional evidence '+k)
        need(spec['mpn']==k,'Order identity changed')
        for pos,source in enumerate(spec['sources']):
            row=self.other['files'][source]
            locator=spec['pages'] if not pos else ''
            if k=='B40910A0107M100' and not pos:
                locator+=', 10 polarity marking and tape'
            self.add(k,'Device sheet' if not pos else 'Supplement',row,locator)
        for web in spec['web']:
            row=self.other['online'][web]
            need(row==read(HERE/'maker-online.json')[web],'Superseded document '+web)
            self.add(k,'Current product check',row)
        from other_packing import register,TOLL,BRAKE,BAT,CAN
        item=register()[k]
        docs=read(HERE/'packing-sources.json')
        source={BAT:'bat-carrier',CAN:'b40910-current','7499010121A':'we-current'}.get(k)
        if source:
            record=self.other['online'][source]
            need(record==read(HERE/'maker-online.json')[source],'Updated packing sheet '+k)
            self.add(k,'Packaging reference',record,item.location)
        elif k!=TOLL:
            name='hirose' if k=='DF40C-60DS-0.4V(51)' else spec['sources'][0]
            self.add(k,'Packaging reference',self.other['files'][name],item.location)
        if k==TOLL:
            self.add(k,'Power switch tape',docs['toll'])
            self.add(k,'Power switch reel size',docs['switch-reel'])
        if k==BRAKE:
            self.add(k,'Low-side driver quantity',docs['brake-reel'])
        pending=spec['partial_identity']
        if k=='BAT54H,115':
            for which,title in [('order','Dated order and plating'),('notice','Grade change notice'),
                                ('cross','Product change table')]:
                self.add(k,title,docs[which])
        self.parts[k]=dict(kind='Device',maker=spec['maker'],identity=PARTIAL if pending else VERIFIED,
            order=spec['order_key'],package=spec['package'],limits=spec['ratings'],
            dimensions=compact(dict(envelope_mm=spec['envelope_mm'],offset_mm=spec['center_offset_mm'],
                                     basis=spec['envelope_scope'])),
            polarity='Top assembly view. See pin comparison, contact roles and package view.',
            identity_action='The dated order and tin declaration matches. Archive the original order report and confirm delivered reel and finish.' if pending else
                'Check packing and markings against the order code.')

    def reconcile(self,board):
        used={(r['maker'],r['mpn']) for r in board.values() if r['mpn'] and r['mpn'] not in PADS}
        sets(used,[(v['maker'],k) for k,v in self.parts.items()],'Manufacturer and full ordering code')
        sets(self.parts,self.ids,'Source register')

def socket_label(module):
    """Translate Sipeed and Gowin pin aliases to the project's label convention."""
    name=module['schematic_alias']
    if module['ball']:
        tag=module['ball']+'_B'+str(module['bank'])
        if module['direction']=='no_connect':
            return tag+'_RSV'
        return tag+'_'+name if name in ('READY','DONE','TCK','TMS','TDO','TDI') else tag
    if name.startswith('M0_'):
        return 'MIPI_'+name[3:-1]+'_'+name[-1]
    return 'VDD_5V0' if name=='VCC_5V' else name


def terminal_expectations(folder):
    """Expand independent connector, logic and passive expectations one contact at a time."""
    want=defaultdict(list)
    for row in rows(folder/'chip-circuits.csv'):
        for key in ['1','2']:
            want[row['ref'],key].append((row['code'],row['function'],'nonpolar end '+key,key,
                                           row['expected'+key],row['configuration']==VERIFIED and not row['errors']))
    for r in rows(folder/'ti-connections.csv'):
        want[r['ref'],r['pin']].append((r['mpn'],r['use'],r['manufacturer_role'],r['accepted_label'],
             r['expected_net'],r['label_ok']=='True' and r['connection_ok']=='True' and r['observed_net']==r['expected_net']))
    from device_connections import requirements,SOCKET
    module=rows(folder/'module-check.csv')
    sockets={(m['ref'],m['pin']):socket_label(m) for m in module}
    uses=requirements([{**m,'pin':int(m['pin'])} for m in module])
    for r in rows(folder/'device-connections.csv'):
        code,pins=uses[r['function']]
        found={(role,net) for n,role,net in pins if n==r['pin']}
        need(len(found)==1,'Unresolved terminal assignment '+str(found))
        alias,expected=next(iter(found))
        if code==SOCKET:
            alias=sockets[r['ref'],r['pin']]
        want[r['ref'],r['pin']].append((code,r['function'],r['role'],alias,expected,
             not r['error'] and code==r['mpn'] and expected==r['expected']==r['observed']))
    return want


def pin_review(board,observed,want,counts):
    """SH on J2401 is one schematic pin and two leads. Preserve both centres."""
    keys=unique(((r['ref'],r['pin']) for r in observed),'symbol pin')
    parts={k for k,p in board.items() if p['mpn'] and p['mpn'] not in PADS}
    sets({k for k in keys if k[0] in parts},want,'Device pin plan')
    byref=defaultdict(list)
    for row in observed:
        ref,pin=row['ref'],row['pin']
        key=ref,pin
        code=row['mpn']
        part=board[ref]
        pads=[p for p in part['pads'] if p['pin']==pin]
        label=row['observed']
        need(len(pads)==int(row['physical_pad_count']) and
             (code,row['manufacturer'],row['use'])==(part['mpn'],part['maker'],part['function']),
             'Bad pad count or identity '+str(key))
        opened=row['intentional_open']=='True'
        net='-' if opened else row['net']
        need(opened==row['net'].startswith('unconnected-'),'Unexpected NC '+str(key))
        need(all(p['net']==row['net'] and p['signal']==label for p in pads),'Pad readback conflict '+str(key))
        if ref in parts:
            plan=want[key]
            need(len(plan)==len(pads) and len(set(plan))==1,'Check contact multiplicity '+str(key))
            mpn,use,role,alias,expected,ok=plan[0]
            match=ok and (code,row['use'],label,net)==(mpn,use,alias,expected)
            status=VERIFIED if match else PROBLEM
        else:
            need(code in PADS,'Unclassified terminal '+ref)
            role,alias,expected,status='PCB feature','',None,NA
        centers=' / '.join(f"{p['x']:.6g},{p['y']:.6g}" for p in pads)
        byref[ref].append(dict(ref=ref,maker=row['manufacturer'],code=code,use=row['use'],pin=pin,
           role=role,accepted_label=alias,schematic=label,expected_net=expected,actual_net=net,raw_net=row['net'],
           open=opened,pads=len(pads),centers_mm=centers,status=status))
    need(counts['symbol_pins']==len(keys)
         and counts['connected_or_named_pads']==sum(int(r['physical_pad_count']) for r in observed)
         and counts['intentional_open']==sum(r['intentional_open']=='True' for r in observed),
         'Pin totals changed')
    return byref


def geometry(folder,board):
    """Keep physical copper, drills and the plotted paste openings separate."""
    result=[]
    for ref,p in sorted(board.items(),key=lambda it:natural(it[0])):
        for ordinal,r in enumerate(p['pads'],1):
            u,v,w,h=r['xywh']
            mask=r.get('mask_margin_mm')
            paste=r.get('paste_margin_mm') or [None,None]
            result.append(dict(ref=ref,maker=p['maker'],code=p['mpn'],function=p['function'],
                footprint=p['footprint'],side=p['side'],rotation_deg=p['deg'],ordinal=ordinal,pin=r['pin'],
                net=r['net'],shape=r['shape'],layers=' '.join(r['layers']),x_mm=r['x'],y_mm=r['y'],
                local_x_mm=u,local_y_mm=v,local_w_mm=w,local_h_mm=h,corner_mm=r.get('corner_mm'),
                drill_x_mm=r['drill'][0],drill_y_mm=r['drill'][1],mask_override_mm=mask,
                paste_delta_x_mm=paste[0],paste_delta_y_mm=paste[1]))
    return result


class Evidence:
    def __init__(self,archive=None,folder=LIVE):
        self.folder=folder
        validation(folder)
        self.base,self.record,self.info=assembly(archive,folder)
        self.rev=self.record['board_sha256']
        self.board=read(self.base/'board.json')
        self.counts=self.record['counts']
        self.sources=Sources(folder)
        self.sources.reconcile(self.board)
        self.pins=pin_review(self.board,rows(self.base/'observed-pins.csv'),
                            terminal_expectations(folder),self.counts)
        self.pads=geometry(folder,self.board)
        self.parts={k:v for k,v in self.board.items() if v['mpn'] and v['mpn'] not in PADS}
        self.features={k:v for k,v in self.board.items() if k not in self.parts}
        sets(self.features,[*self.record['mechanical'],*self.record['features']],'Feature')
        for what,n in [('footprints',len(self.board)),('orderable',len(self.parts)),
                       ('component_codes',len(self.sources.parts)),('schematic',len(self.pins)),
                       ('dnp',sum(p['dnp'] for p in self.parts.values()))]:
            need(self.counts[what]==n,'Unreconciled count '+what)
        def table(k):
            return rows(folder/(k+'.csv'))
        def by_ref(name):
            return index(table(name),'ref')
        self.passive=by_ref('chip-circuits')
        self.bias=by_ref('bias')
        self.rails=grouped(table('local-rails'),'reference')
        self.sw=by_ref('switch-load')
        self.gates=by_ref('gate-inspection')
        self.lands=index([r for k in ['chip-lands','ti-geometry','device-lands'] for r in table(k)],'ref')
        self.bodies=index([r for r in table('body-clearance') if r['kind']=='component'],'id')
        self.stencil=by_ref('print')
        self.apertures=grouped(table('apertures'),'ref')
        self.windows=grouped(table('terminal-fit'),'ref')
        self.skips=grouped(table('terminal-skips'),'ref')
        sets(self.parts,self.lands,'Nominal drawing')
        sets(self.parts,self.bodies,'Envelope')
        sets(self.parts,list(self.stencil)+['R2304','J2401'],'Stencil')
        sets(self.stencil,self.apertures,'Paste')
        sets(self.parts,set(self.windows)|set(self.skips),'Tolerance')
        need(set(self.parts)>=(set(self.passive)|set(self.bias)|set(self.rails)|set(self.sw)|set(self.gates)),
             'Part evidence contains an unrecognized reference')
        for ref,p in self.parts.items():
            for x in [self.lands[ref],self.bodies[ref],self.stencil.get(ref),self.passive.get(ref),
                      self.bias.get(ref),self.sw.get(ref),self.gates.get(ref),*self.rails.get(ref,[])]:
                if x:
                    need(x.get('mpn',x.get('code'))==p['mpn'],'Contradictory ordering code '+ref)
            seen=Counter(r['pin'] for r in p['pads'] if r['pin'])
            missed=Counter(r['pin'] for r in self.skips.get(ref,[]))
            trials=self.windows.get(ref,[])
            for trial in ['center','tight','study','loose']:
                got=Counter(t['pin'] for t in trials if t['trial']==trial)
                need(seen==got+missed,'Missing or duplicate placement scenario '+ref)
            if ref in self.stencil:
                need(int(self.stencil[ref]['openings'])==len(self.apertures[ref]),'Aperture count '+ref)
            need(self.bodies[ref]['optional']==str(p['dnp']),'Body population '+ref)
