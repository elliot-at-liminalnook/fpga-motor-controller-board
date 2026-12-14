"""Inputs for the local B signal checks. All are screening assumptions."""
from provenance import save

MDI=['MDI_TP','MDI_TN','MDI_RP','MDI_RN']
FAST=['CLK50','SAMPLE_CLK','MON_CLK','SCAN_CLK','A_SSI','B_SSI']+[
      f'{axis}{phase}_{name}' for axis in 'AB' for phase in 'UVW' for name in ('MCLK','SD')]
SOURCE={'kind':'assumption','note':'H board study only. See microstrip.py and clock_audit.py.'}


def configure(work,pair=MDI,single=FAST):
    conf=work/'test.kisi.json'
    spec=dict(kisi_config=1,board='RevB-H.kicad_pcb',variant='default',
              stackup=dict(solder_mask=dict(epsilon_r=3.6,thickness=.010,source=SOURCE)),
              net_classes=dict(Ethernet=dict(target_ohm=100.,diff=True,nets=pair,source=SOURCE),
                               Logic=dict(target_ohm=50.,diff=False,nets=single,source=SOURCE)))
    save(conf,spec)
    return ['--config','/work/'+conf.name]


def coupon(source,path):
    """A 30 mm straight line in each class, and two deliberately bad controls.

    Keep the stack from the PCB. Two adjacent layers without lower planes
    isolate the single-reference microstrip model used by microstrip.py.
    """
    header=source.read_text().split('(pad_to_mask_clearance ',1)[0]
    if '(dielectric_constraints no)' not in header or header.count('(type "copper")')!=6:
        raise ValueError('Unrecognized board stack')
    lines=[('D_P',5.,.150),('D_N',5.6,.150),('SIG',0.,.160),('WIDE',10.,.320),('VOID',20.,.160)]
    records=[header+'\n\t)','(net 0 "")','(net 1 "GND")']
    for index,(name,y,w) in enumerate(lines,2):
        records.extend([f'(net {index} "{name}")',f'(segment (start 0 {y}) (end 30 {y}) '
                        f'(width {w}) (layer "F.Cu") (net {index}))'])
    records.append('(zone (net 1) (net_name "GND") (layer "In1.Cu") '
                   '(filled_polygon (layer "In1.Cu") (pts (xy -5 -5) (xy 35 -5) (xy 35 15) (xy -5 15))))')
    path.write_text('\n'.join(records)+'\n)\n')
    return configure(path.parent,['D_P','D_N'],['SIG','WIDE','VOID'])


ANALOG=[f'{axis}{phase}_{name}' for axis in 'AB' for phase in 'UVW'
        for name in ('AINP','AINN','SENSE_I','TRIP_REF','TEMP')]+[
        'A_LOAD_IN','B_LOAD_IN','A_LOAD_BUF','B_LOAD_BUF','SENSB_REF25','D1_REF','D2_REF']
