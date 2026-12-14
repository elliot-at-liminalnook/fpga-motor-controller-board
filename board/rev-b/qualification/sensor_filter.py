"""An unfitted second-stage candidate. Charge, heat and startup budgets only.

No TPS709 transient or protection behavior is inferred from its DC table.
All component voltages use the local floating sensor return. V, A, Ω, µs, µC.
"""
from itertools import product
from pathlib import Path

import numpy as np

from inventory import OUT,BOARD,DESIGN,table,digest,write
from part_evidence import need,read
from isolated import verify,LEGS,LOW,HIGH,divider
from rail_caps import integrate

PDF='8ac3e060d3902febc8f87c9bdd4ce8948f3d18d9d0a9ef723b343802cce67163'
URL='https://www.ti.com/lit/ds/symlink/tps709.pdf'
STAGE='TPS70933DBVR'  # SBVS186H pp3-5,13-15. EN open. DBV 1 IN 2 GND 3 EN 4 NC 5 OUT.
PRE='CC0603KRX7R8BB105'      # Added at second IN
LOCAL='CC0603KRX7R9BB104'    # Move the existing modulator bypass to second OUT
CAPS=['CC0805KKX7R8BB225','CC0805KKX7R6BB475','CC0805KKX7R7BB106']
LOAD=.0085                    # AMC1306M05, SBAS734D p9 at AVDD 3.0 to 3.6 V
GROUND=.000350                # Comparison at 150 mA. No interpolation guarantee
BAND=.01*3.3+.010+.050        # Accuracy, line, load allowance. See distinct conditions p5
TEMP=.85
TOL=.90
AGING=.90                     # Assumption, separate from initial tolerance
SCALE=TEMP*TOL*AGING
CODES=['RC0603FR-0722RL','RC0603FR-0733RL','RC0603FR-0747RL']


def window(a,b,mpns,curves,parts):
    """C(V) minimum and charge with typical maker curves."""
    if not 0.<=a<b:
        raise ValueError('Voltage interval')
    x=np.unique([0.,a,b]+[t for k in mpns for t in curves[k]['x_V'] if a<t<b])
    c=np.zeros_like(x)
    for k in mpns:
        spec=parts[k]
        line=curves[k]
        need(spec['coefficient']=='X7R' and spec['tolerance']=='10%' and
             min(line['x_V'][-1],spec['DC_limit_V'])>=b,k+' check source and voltage')
        c+=spec['nominal']*1.e6*np.interp(x,line['x_V'],line['fraction'])
    idx=(x>=a)
    q,_=integrate(x[idx]-a,c[idx])
    return float(c[idx].min()),q


def budget(r,vmax,vin,vo,local_q,spare_q):
    """Earliest charge bound at a hard step, ignoring loads and loop action.

    Permit instant transfer of the local input capacitor's charge down to
    vo. All further charge must pass through r or an unmodeled feed path.
    Assume no inductive boost and no input fall below vo while charging.
    """
    if min(r,vo,spare_q)<=0. or not vmax>vin>=vo or local_q<0.:
        raise ValueError('Check hard-step envelope')
    source=(vmax-vo)/r
    return source,max(spare_q-local_q,0.)/source


def transient(r,vs,codes,curves,parts,vout=3.3+BAND):
    _,q=window(vout,HIGH,[PRE],curves,parts)
    q*=1.10*1.15
    out=[*codes,LOCAL]
    _,qo=window(vout,5.5,out,curves,parts)
    _,qa=window(vout,6.5,out,curves,parts)
    current,do=budget(r*.98,vs,HIGH,vout,q,qo*SCALE)
    _,da=budget(r*.98,vs,HIGH,vout,q,qa*SCALE)
    return dict(step_V=vs,initial_V=vout,feed_bound_A=current,cin_surplus_uC=q,
                to55_uC=qo*SCALE,to65_uC=qa*SCALE,to55_us=do,to65_us=da)


def static(r,cap_code,curves,parts):
    out=[cap_code,LOCAL]
    cmin,_=window(3.3-BAND,3.3+BAND,out,curves,parts)
    _,q=window(0.,3.3+BAND,out,curves,parts)
    _,qpre=window(0.,HIGH,[PRE],curves,parts)
    # Even the p5 line-regulation input and load-regulation test inputs
    # differ. Keep both margins. Do not extrapolate p5 above +85 ambient.
    inp_current=LOAD+GROUND
    low=LOW-1.02*r*inp_current
    high=HIGH
    fault=divider(125.,1)[0]+divider(125.,1)[1]
    def heat(supply):
        return supply*inp_current-(3.3-BAND)*LOAD
    # No assumed load sharing with the first stage. Upper comparison for
    # a cold capacitor seeing a stiff instant 5.25 V rail through R.
    peak=HIGH/(.98*r)
    return dict(cap=cap_code,ohm=r,input_low_V=low,input_high_V=high,
        line_margin_mV=1000.*(low-4.3),load_test_delta_V=low-4.8,
        c_min_uF=cmin,c_corner_uF=cmin*SCALE,c_gap_uF=cmin*SCALE-1.5,
        c_total_max_uF=1.15*1.10*sum(parts[k]['nominal']*1.e6 for k in out),
        normal_mW=heat(HIGH)*1.e3,fault_V=fault,fault_mW=heat(fault)*1.e3,
        detector_high_side_mW=fault*4.3,short2_resistor_mW=1.02*r*.0098**2*1000.,
        short2_min_V=LOW-1.02*r*.0098,short2_max_V=HIGH,short2_V_at_7m2A=5.-.0072*r,
        fault_ambient_at125_C=125.-212.1*heat(fault),fault_Tj_at85_C=85.+212.1*heat(fault),
        resistor_mW=r*1.02*inp_current**2*1000.,sudden_step_mA=peak*1.e3,
        cold_total_uC=(q+qpre)*1.10*1.15,minimum_ramp_at100mA_us=(q+qpre)*1.10*1.15/(.100-.0043-inp_current),
        vout_low_V=3.3-BAND,vout_high_V=3.3+BAND)


def run(folder,dest):
    sheet=DESIGN/'out/sheets/recheck/tps709.pdf'
    need(digest(sheet)==PDF,'Expected TPS709 revision H and exact addendum')
    inputs=[Path(__file__),sheet,Path(__file__).with_name('isolated.py'),
        Path(__file__).with_name('rail_caps.py')]+[folder/(k+'.json') for k in
               ['board','ti','bias-curves','chip-sources','isolated']]
    hashes={p.name:digest(p) for p in inputs}
    board=read(folder/'board.json')
    rev=digest(BOARD)
    need(rev==read(folder/'isolated.json')['board_sha256'],'Outdated phase checks')
    items={v['function']:v for v in board.values() if v['function']}
    for leg in LEGS:
        verify(leg,items)
    curves=read(folder/'bias-curves.json')
    parts=read(folder/'chip-sources.json')
    used={p['mpn'] for p in board.values() if not p['dnp']}
    need(set(CODES+CAPS+[PRE,LOCAL])<=used and STAGE not in used,'Proposed or installed parts changed')
    trials=[]
    charge=[]
    for code,cap in product(CODES,CAPS):
        r=parts[code]['nominal']
        need(parts[code]['tolerance']=='1%' and '100 ppm' in parts[code]['coefficient'],'Check resistor corners')
        t=static(r,cap,curves,parts)
        trials.append(dict(series=code,**t))
        for initial,target in product([3.3-BAND,3.3,3.3+BAND],[t['fault_V'],25.]):
            charge.append(dict(series=code,cap=cap,**transient(r,target,[cap],curves,parts,initial)))
        print(code,cap,'effective µF, line mV, abrupt mA, operating µs, absolute µs',
            np.round([t['c_corner_uF'],t['line_margin_mV'],t['sudden_step_mA'],
                      charge[-2]['to55_us'],charge[-2]['to65_us']],4))
    dest.mkdir(parents=True,exist_ok=True)
    rows={'static.csv':trials,'charge.csv':charge}
    for name,data in rows.items():
        table(dest/name,data)
    need(digest(BOARD)==rev and hashes=={p.name:digest(p) for p in inputs},'Inputs changed')
    write(dest/'proposal.json',dict(board_sha256=rev,fitted=False,device=STAGE,local_cap=LOCAL,
        input_cap=PRE,source=URL,reference='SBVS186H pp. 3–5, 13–15 and Addendum-Page 4',
        inputs=hashes,files={k:digest(dest/k) for k in rows}))


if __name__=='__main__':
    run(OUT/'live',OUT/'sensor-option')
