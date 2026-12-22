"""Independently removable motors, common services and whole-robot purchasing estimates."""
import csv
from . import shopping as sh
from .shopping import Board,BASE,check,replace,s,EVIDENCE,ceil
from . import coast_compare as cc
from .offers import argparse,receipt
MOTORS=s.REFERENCE/'motors.psv'
DRIVES=s.REFERENCE/'drives.csv'
BUDGET='revc/reference/install-budgets.csv'
INPUTS=[*sh.INPUTS,sh.__file__,cc.__file__,__file__,MOTORS,DRIVES,BUDGET,EVIDENCE/'catalog.json',
        EVIDENCE/'systems-sources.json',EVIDENCE/'region-sources.json',
        EVIDENCE/'crossing.json',EVIDENCE/'replacement.json',EVIDENCE/'fifth.json']
QTY=(1,2,8,24,48,100)


def by_path(file,label):
    with open(file)as stream:return {r[label]:r for r in csv.DictReader(stream)}


OLD=by_path(BUDGET,'item')
PRODUCTS=by_path(DRIVES,'id')
MOTOR={v['key']:v for v in sh.a.load('key',MOTORS)}
INLET='2*entry float bias fly clamp 4*damp 2*pulse block hall busref buck 2*voltage'
STAGE={'G':'6*gan 3*gate 3*pump','S':'6*fet drive','I':'3*int','L':'light',
       'ST':'6*fet','B':'brush 2*coil'}
CPUS={'hybrid':'h7 logic boot','single':'h7 check','tmc':'g4 tmc logic boot',
      'spin':'spin logic boot','wider':'h7 wide boot','cheap':'g4 logic boot','pair':'2*h7 wide boot',
      'reduced':'g4 check','companion':'g4 logic boot'}
# Prices can compare partial candidates. Neither an allowance nor an
# unavailable offer satisfies a safety or procurement gate.
VARIANTS={
    # label: task, power or vendor, local engine, communication, sensors, capacitor count, open question
    'full':('joint','G','hybrid','star','kits',4,'gate supply and interruption'),
    'reserve':('joint','G','hybrid','star','kits',5,'fifth capacitor adds discharge energy'),
    'disc':('joint','G','hybrid','star','disc',4,'custom wheel and index needed'),
    'optical':('joint','G','hybrid','star','twin',4,'two heads share a disk'),
    'economy':('joint','G','hybrid','star','magnet',4,'different position evidence'),
    'arm_only':('joint','G','single','star','kits',4,'no demonstrated independent frame or gate check'),
    'large_fpga':('joint','G','wider','star','kits',4,'port memory and timing to larger fabric'),
    'shared':('joint','G','pair','star','kits',4,'shared board veto and requalification'),
    'can':('joint','G','hybrid','can','kits',4,'packed diagnostic mode and host interfaces'),
    'industrial':('joint','G','hybrid','industrial','kits',4,'mapping and delayed logs'),
    'integrated':('joint','I','hybrid','star','kits',4,'thermal and current duty'),
    'silicon':('joint','S','hybrid','star','kits',4,'thermal and gate timing'),
    'spin':('joint','ST','spin','star','kits',4,'two sample converters and no measured response'),
    'fixed_engine':('joint','S','tmc','star','kits',4,'dedicated current engine untested'),
    'kit_s1':('joint','s1','companion','star','kits',4,'veto and 20 A bare continuous'),
    'kit_pro':('joint','pro','companion','star','kits',4,'independent veto'),
    'kit_x1':('joint','x1','companion','star','kits',4,'veto cooling and protocol'),
    'kit_n1':('joint','n1','companion','star','kits',4,'veto and 26 A managed'),
    'kit_vesc':('joint','mkvi','companion','star','kits',4,'veto cooling and current convention'),
    'rim':('wheel','L','hybrid','star','rim',0,'no actual timing with light integrated stage'),
    'rim_drive':('wheel','I','hybrid','star','rim',0,'rail and sensor integration'),
    'rim_m4':('wheel','L','cheap','star','rim',0,'timing does not transfer from M7'),
    'fingers':('finger','B','cheap','star','distal',0,'stall regulation pulse and heating'),
    'fingers_basic':('finger','B','reduced','can','distal',0,'monitor and synchronization untested'),
}


def drive(n,case):
    work,stage,engine,link,sensors,cells,note=case
    axes=2 if engine=='pair' else 1
    count=ceil(n/axes)
    heavy=work=='joint'
    vendor=stage in PRODUCTS
    base='core supervised'
    each='common'
    per=[('connector','can' if link=='can' or vendor else '')]
    if heavy:
        each+=' inlet spill phase adc'
        per.extend([('power entry',INLET),('capacitor',str(cells)+'*bank'),
                    ('independent cutoff','3*hall 3*window selector'),
                    ('feedback','wire abz gain bridge')])
        if vendor:
            # Retain phase acquisition on the adapter. It measures on the
            # conductors and cannot see the bought drive's internal gates.
            each+=' adapter'
        else:each+=' compact' if stage=='I' else ' power'
        per.append(('measurement','3*sense 3*strong'))
    elif work=='wheel':
        each+=' mini phase compact'
        per.extend([('independent cutoff','3*fine 3*window'),
                    ('measurement','3*sense 3*small'),('feedback','abz')])
    else:
        each+=' mini mini_phase cheap'
        per.extend([('independent cutoff','veto'),('measurement','sense small gain')])
    if not vendor:per.append(('bridge',STAGE[stage]))
    lines=(('compute',CPUS[engine]),*per*axes)
    # Both members of the pair get rails, independent current protection,
    # branch trips and connector circuitry. Only the wide logic is common.
    return Board('drive',count,lines,' '.join([base]*axes+[each]*axes),
                 .24 if heavy else .12,5. if heavy else 2.,3.*axes)


def gateway(n,link):
    if link=='can':return None
    net='phy' if link=='star' else 'ether'
    return Board('gateway',ceil(n/4),(('backbone','h7 '+net+' fanout check'),),
                 'gateway' if link=='star' else 'line',.13,4.,3.)


def bought(stage,n):
    if stage not in PRODUCTS:return (0.,0.,0.)
    z=PRODUCTS[stage]
    unit=next(float(z['USD'+str(q)])for q in (100,40,10,1)if n>=q and z['USD'+str(q)])
    return unit,float(z['option_USD'] or 0.),float(z['bare_g'] or 0.)


def build(variant,n,budget=BASE):
    check(type(n) is int and n in QTY and variant in VARIANTS,'installation')
    case=VARIANTS[variant]
    work,stage,engine,link,sensors,cells,note=case
    lead=dict(design=variant,axes=n,scenario=budget.label)
    assemblies=[];parts=[];extra=[]
    reserve={}
    for module in (drive(n,case),gateway(n,link)):
        if module:
            money,stock=module.build(budget,reserve)
            assemblies.append(dict(lead,**money))
            parts.extend(dict(lead,**r)for r in stock)
    def add(group,item,quantity,price,mass,origin='proposal',estimated=True):
        scale=budget.unknown if estimated else 1.
        extra.append(dict(lead,group=group,item=item,quantity=quantity,
                     unit=price*scale,cost=quantity*price*scale,grams=quantity*mass,origin=origin,
                     allowance=int(estimated)))
    def old(group,name,q):
        a=OLD[name]
        add(group,name,q,float(a['USD']),float(a['grams']),'C allowance')
    def sensor(item,units=1):
        rec=sh.line(item,units*n,budget,reserve)
        parts.append(dict(lead,module='remote',group='sensor',per_copy=units,**rec))
        add('sensing',rec['mpn'],rec['order'],rec['unit'],float(sh.ASSORTMENT[item]['grams']),
            rec['offer'],False)
    def labor(group,name,minutes):
        add(group,name,n*minutes/60.,budget.labor,0.,'hours',False)
    def sum_cash(group):
        return sum(v['cost'] for v in extra if v['group']==group)
    def mass(group):
        return sum(v['grams'] for v in extra if v['group']==group)
    heavy=work=='joint'
    small=work=='finger'
    wheel=work=='wheel'
    groups=ceil(n/4)
    local=ceil(n/2)
    islands=groups if heavy else ceil(n/8)
    commercial=stage in PRODUCTS
    # Published options shown separately. A plate still needs a path out.
    price,option,weight=bought(stage,n)
    if commercial:
        add('vendor',stage,n,price,weight,'drive listing',False)
        add('vendor','selected cooling option',n,option,0.,'drive listing',False)
        add('assembly','purchased drive inbound lot',1,25.*budget.freight,0.,'freight',False)
    if heavy:
        if sensors=='magnet':
            sensor('mag')
            add('sensing','magnet and sensing carrier',n,10.,9.)
        else:
            sensor('primary')
        if sensors=='kits':
            sensor('secondary')
            add('sensing','two kit mount and coupling',n,8.,16.)
        else:
            sensor('optic',2 if sensors=='twin' else 1)
            add('sensing','indexed wheel alignment mount and pickup card',n,
                21. if sensors=='twin' else 15.,7.)
        old('sensing','load H',n)
        old('sensing','position',n)  # output channel allowance, replacement for C's two-head allowance
        old('attachment','plate H',n)
        old('attachment','attachment',n)
        add('attachment','forced air or frame heat transport',n,20.,90.)
        old('support','motor brake H',n)
        old('support','release converter',n)
        add('support','independent load support placeholder',n,80.,250.)
        for item,scale in (('DC pair',1),('motor pair',1),('sensor loom',.65),
                ('coil lead',.65),('signal ends',1),('safety pair',.5)):
            old('harness',item,n*scale)
        add('harness','power copper and strain relief',n,14.,95.)
        motor='M83'
        add('mechanism','10 to 1 gearbox and joint allowance',n,230.,960.)
        labor('assembly','mount, harness, align',38.)
        labor('assembly','commission and verify',12.)
        add('tooling','reusable force and angle fixture',1,450.,0.)
        add('shared','brake and load per pair',local,101.,185.,'ODrive clamp and plate budget')
        old('shared','main control',islands)
        old('shared','battery',islands)
        old('shared','main ends',islands)
    elif wheel:
        sensor('wheel',2)
        add('sensing','retained independent ring carrier and two sensors mount',n,13.,25.)
        add('sensing','inertial sensor module and power',n,17.,7.)
        add('attachment','cooling and bracket',n,12.,60.)
        add('harness','wheel power signal and stop harness',n,19.,85.)
        add('support','anti-tip support allowance',local,45.,230.)
        motor='BW'
        add('mechanism','frame per wheel',n,18.,220.)
        labor('assembly','mount, align, test',32.)
        add('tooling','support and angle fixture',1,90.,0.)
        add('shared','24 V source energy management and stop',islands,240.,1830.)
    else:
        add('sensing','load cell support and calibration point',n,9.,10.)
        add('sensing','tangential and distal readout module',n,18.,7.)
        add('attachment','controller bracket',n,3.,9.)
        add('harness','motor sensing and stop harness',n,6.,17.)
        motor='N20Q'
        add('mechanism','printed drive flexure and tendon',n,15.,65.)
        labor('assembly','cartridge assembly and calibration',26.)
        add('tooling','reference station',1,160.,0.)
        add('shared','6 V feed return protection and stop',islands,86.,420.)
    m=MOTOR[motor]
    check(m['currency']=='USD','currency')
    # The BotWheel price is for two. Compare a one-wheel checkout with the full pair.
    add('motor',m['order'],ceil(n/int(m['pack'])),float(m['price']),
        float(m['mass_g'])*int(m['pack']),m['source'],False)
    add('assembly','motor and external parts delivery',1,(34.+3*n)*budget.freight,0.,'freight',False)
    old('common','supply supervision',1)
    old('common','host',1)
    old('network','authority port',groups)
    if link=='can':
        # Price one interface per dual link. This reduces the log format.
        add('network','independent host CAN FD interface',local,36.,35.)
        old('network','motion pair',local)
    else:
        old('network','logic carrier',groups)
        old('network','industrial patch',groups)
        old('network','data ends',groups)
        if link=='star' and groups>1:
            old('network','switch fixed',1)
            old('network','switch port',groups+1)
        if link=='industrial':old('network','line port',1)
    def total(k):
        return sum(z[k]for z in assemblies)
    blocks=total('total')
    on_board=assemblies[0]
    local_cost=on_board['total']+sum_cash('vendor')
    allocated=blocks+sum(x['cost'] for x in extra)
    mechanism=sum_cash('motor')+sum_cash('mechanism')
    # Controller installation includes independent power handling and support.
    # Only the mechanism, reference equipment and host are broken out.
    infrastructure=sum_cash('shared')+sum_cash('network')+sum_cash('common')+blocks-on_board['total']
    field=allocated-mechanism-sum_cash('tooling')-300.*budget.unknown
    extra_kg=sum(a['grams']for a in extra)*.001
    board_kg=sum(z['requested']*z['grams_each']for z in assemblies)*.001
    # Return one working assembly of the same design. A replacement built
    # in the production order uses the average built-module budget.
    service=on_board['per_built']+price+option+budget.labor*(40. if heavy else 22.)/60.+18.*budget.freight
    spares=on_board['built']-on_board['requested']
    annual=budget.rate*on_board['requested']*service
    unavailable=[r['item']for r in parts if r['status'] in ('short','excluded')]
    unverified=[r['item']for r in parts if r['status']=='unknown']
    missing=[r['item'] for r in parts if r['channel']!='assembly' and not r['outside']]
    result=dict(lead,task=work,stage=stage,engine=engine,link=link,readers=sensors,bank=cells,
            purchased_unit=price+option,mechanism=mechanism/n,sensing=sum_cash('sensing')/n,
            assembled_drive=local_cost/n,used_drive=on_board['per_built']*on_board['requested']/n+price+option,
            board_labor=total('labor')/n,board_parts=total('parts')/n,extra_parts=total('extra')/n,
            engineering=total('allowance')/n,board_service=total('service')/n,fab=total('pcb')/n,
            delivery=total('delivery')/n,local_mass_g=on_board['grams_each']*on_board['requested']/n+weight,
            attachment=sum_cash('attachment')/n,connection=sum_cash('harness')/n,support=sum_cash('support')/n,
            integration=sum_cash('assembly')/n,common=infrastructure/n,
            host=300.*budget.unknown/n,tools=sum_cash('tooling')/n,installed=field/n,
            system=allocated/n,system_total=allocated,spare_modules=spares,repair_unit=service,
            expected_service=annual/n,hardware_kg=board_kg,total_estimate_kg=board_kg+extra_kg,
            short_lines=len(unavailable),short=' '.join(unavailable),unknown_lines=len(unverified),
            unknown=' '.join(unverified),nonlibrary=len(missing),remote=' '.join(missing),
            gate='hold',open=note)
    check(abs(result['installed']+result['host']+result['mechanism']+result['tools']-result['system'])<1.e-6,'rollup')
    return result,assemblies,parts,extra


def run(record=False):
    comparison=[];batches=[];boms=[];services=[]
    for name in VARIANTS:
        for n in QTY:
            for ticket in sh.CHANGES:
                cost,modules,parts,fixed=build(name,n,ticket)
                comparison.append(cost)
                if ticket==BASE:
                    batches+=modules
                    boms+=parts
                    services+=fixed
    files=cc.write('installed',[('costs',comparison,True),('modules',batches,False),
                       ('offers',boms,True),('extras',services,True)],record)
    receipt('installed',INPUTS,dict(configurations=len(VARIANTS),counts=QTY,scenarios=len(sh.CHANGES),
            cases=len(comparison),lots=len(batches),materials=len(boms),budgets=len(services)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
