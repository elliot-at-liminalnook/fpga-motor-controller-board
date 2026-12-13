"""Review-only single leg. Offline netlist test. No board, no physical interfaces assigned."""
from cases import ROOT,check
import json,sys,subprocess
from xml.etree import ElementTree as ET
sys.path.insert(0,str(ROOT.parent/'board/channel'))
import schlib as lib

OUT=ROOT.parent/'board/rev-b/out/coupon'
U='https://www.ti.com/lit/ds/symlink/ucc21520.pdf#page=4'
F='https://www.infineon.com/assets/row/public/documents/24/49/infineon-ipb029n15nm6-datasheet-en.pdf#page=1'
def draw(out):
    sheet=lib.Sheet('H bridge study',paper='A3')
    expected={}
    def place(ref,sym,x,y,nets,value,src=''):
        group,name=sym.split(':')
        pins={str(i):net for i,net in enumerate(nets,1)}
        expected[ref]=pins
        sheet.place(ref,sym,lib.library_symbol(group,name),x*lib.G,y*lib.G,pins,value,'',src)
    sheet.note(16*lib.G,14*lib.G,'REV B    /    ONE HEAVY HALF BRIDGE    /    ENGINEERING HOLD',3)
    sheet.note(16*lib.G,22*lib.G,'Review connections only. No protection, supply design, footprints or release. Never build or energize.',1.8)
    sheet.note(16*lib.G,38*lib.G,'01   External signals and floating supplies')
    sheet.note(111*lib.G,38*lib.G,'02   Driver and timing')
    sheet.note(211*lib.G,38*lib.G,'03   Switches and local damping')
    place('J1','Connector_Generic:Conn_01x10',42,68,
          ['PWM_H','PWM_L','DIS','VCCI','DGND','BIAS_H','PH','BIAS_L','NEG','LINK'],'MODEL PORTS')
    place('U1','Driver_FET:UCC21520DW',140,68,
          ['PWM_H','PWM_L','VCCI','DGND','DIS','DT',None,'VCCI','NEG','DRV_L','BIAS_L',None,None,'PH','DRV_H','BIAS_H'],'UCC21520DW',U)
    for i,(x,y,nets,value) in enumerate([
        (42,107,['VCCI','DIS'],'2k2'),(42,138,['PWM_H','DGND'],'10k'),
        (42,169,['PWM_L','DGND'],'10k'),(114,107,['DT','DGND'],'68k'),
        (212,66,['DRV_H','GH'],'22R trial'),(212,110,['DRV_L','GL'],'22R trial'),
        (291,66,['GH','PH'],'10k'),(291,110,['GL','NEG'],'10k'),
        (213,162,['LINK','RC'],'0R33 trial')],1):
        place('R'+str(i),'Device:R',x,y,nets,value)
    for i,(x,y,nets,value) in enumerate([
        (163,107,['DT','DGND'],'470p'),(115,143,['VCCI','DGND'],'100n'),
        (164,143,['BIAS_H','PH'],'1u effective'),(164,175,['BIAS_L','NEG'],'1u effective'),
        (262,162,['RC','NEG'],'220n effective')],1):
        place('C'+str(i),'Device:C',x,y,nets,value)
    place('Q1','Transistor_FET:Q_NMOS_GDS',252,66,['GH','LINK','PH'],'IPB029N15NM6',F)
    place('Q2','Transistor_FET:Q_NMOS_GDS',252,110,['GL','PH','NEG'],'IPB029N15NM6',F)
    for i,net in enumerate(['VCCI','DGND','PH','NEG','BIAS_H','BIAS_L']):
        sheet.power_flag((25+i*26)*lib.G,200*lib.G,net)
    sheet.note(16*lib.G,215*lib.G,'Flags denote modeled supply boundaries. DIS requires external latch and startup proof. Values are hypotheses.',1.5)
    # Move the reference and value clear of the two tall symbols.
    for i,item in enumerate(sheet.items):
        if '(lib_id "Driver_FET:' in item or '(lib_id "Connector_Generic:' in item:
            for line in (8,10):
                item=item.replace(f' {(68-line)*lib.G:.2f} 0) (effects',f' {(61-line)*lib.G:.2f} 0) (effects')
            sheet.items[i]=item
    libraries=['Device','Driver_FET','Transistor_FET','Connector_Generic','power']
    paths=[f'(lib (name "{k}") (type "KiCad") (uri "{lib.LIBS}/{k}.kicad_sym") (options "") (descr ""))' for k in libraries]
    (out/'sym-lib-table').write_text('(sym_lib_table (version 7)' + ''.join(paths) + ')')
    sheet.save(out/'leg.kicad_sch')
    return expected

def audit():
    OUT.mkdir(exist_ok=True,parents=True)
    if not (OUT/'leg.kicad_pro').exists():(OUT/'leg.kicad_pro').write_text('{}')
    exp=draw(OUT)
    def run(*args):
        subprocess.run(['kicad-cli','sch',*args,'leg.kicad_sch'],cwd=OUT,check=True)
    run('erc','--severity-all','--format','json','-o','erc.json')
    run('export','netlist','--format','kicadxml','-o','nets.xml')
    run('export','pdf','-o','leg.pdf')
    nodes={}
    for net in ET.parse(OUT/'nets.xml').findall('.//nets/net'):
        for pin in net.findall('node'):
            key=(pin.get('ref'),pin.get('pin'))
            check(key not in nodes,'duplicate')
            nodes[key]=net.get('name')
    for ref,pins in exp.items():
        for pin,name in pins.items():
            got=nodes.get((ref,pin),'')
            check(got==name if name else not got or got.startswith('unconnected-'),(ref,pin,name,got))
    issues=[v for page in json.loads((OUT/'erc.json').read_text())['sheets'] for v in page['violations']]
    print(len(exp),'parts',len(nodes),'net endpoints',[(x['severity'],x['type']) for x in issues])
    check(not any(v['severity']=='error' for v in issues),'ERC')
    return exp
if __name__=='__main__':audit()
