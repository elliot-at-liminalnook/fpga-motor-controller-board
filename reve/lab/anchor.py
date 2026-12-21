"""What can the low-cost DC reference and independent instruments establish?"""
import argparse
import json

from revd.market.refresh import parse
from .cohort import PLAN,PATH
from .records import EVIDENCE,check,compare,csv_text,receipt,canonical
from .sources import verify,CACHED

OBS=EVIDENCE/'voltage-sources.json'
SAMPLED=EVIDENCE/'anchor-stock.json'
SHUNT=.015
BASKET={'ejl228':('INA228AIDGSR','C2887910'),
        'ejl1134':('TMUX1134PWR','C2866620'),'ejl320':('OPA320AIDBVR','C92494')}
PRICED={'epowerkit':14.95,'esdmstore':857.}


def online_offer(sheet,key):
    mpn,code=BASKET[key]
    item=dict(code=code,maker='Texas Instruments',mpn=mpn)
    result=parse((CACHED/(key+'.html')).read_bytes(),item)
    check(result['sha256']==sheet[key]['sha256'] and result['tiers'] and
          not result.get('unverified'),'refresh public data independently')
    return dict(**item,**result)


def stock(record,local):
    sheet=verify('voltage',local=local or record)['sources']
    if record or local:
        result={k:online_offer(sheet,k) for k in BASKET}
        compare(SAMPLED,canonical(result),record)
        for k,p in PRICED.items():
            check(f'${p:g}' in (CACHED/(k+'.html')).read_text(),'check store price '+k)
    data=json.loads(SAMPLED.read_text())
    for k,(mpn,code) in BASKET.items():
        check(sheet[k]['sha256']==data[k]['sha256'] and
              (data[k]['mpn'],data[k]['code'])==(mpn,code),'wrong offer')
    return data


def allowance(job,i):
    return (PLAN['signed_phase_peak_A'][job]['absolute_A']+
            PLAN['current']['relative_error']*abs(i))/4


def dmm_current(i):
    """Siglent 1 year, 100 NPLC, nominal temperature. Current ranges 2 & 10 A."""
    if i<=2:return .001*i+.00012*2
    if i<=10:return .0015*i+.00005*10
    return None


def dmm_voltage(v):
    """Use fixed 2 V range for the transducer or shunt comparison."""
    check(0<=v<=2,'DMM range')
    return .000035*v+.000006*2


def breakout(i):
    if i>10:return None
    # Selected terms only. No common-mode switching guarantee or max INL.
    lsb=78.125e-9 if i*SHUNT<.04096 else 312.5e-9
    return i*((1+.001)*(1+.0005)-1)+(1e-6+.5*lsb)/SHUNT


def flux(i,turns):
    """Danisense DS50UB-1V. 121 ppm refers to 75 A DC, not reading."""
    if i*turns>75:return None
    sens=turns*.020
    return 121e-6*75/turns+dmm_voltage(i*sens)/sens


def secondary(i,job):
    """Fluke A40B at calibrated 2 A or 20 A, 1 year, temperature within 1 C.

    Sum magnitudes, including the whole power correction even if no correction
    is applied. This mixes bounded terms with a 95% interval. It is a comparison
    budget only. Do not use the number as an uncertainty certificate.
    """
    rated,R,ppm,power=(2.,.4,9.4,26.) if job=='P' else (20.,.04,14.,78.)
    if i>rated:return None
    slope=ppm+18+4.5+power*(1-(i/rated)**2)
    return i*slope*1e-6+(100e-6+dmm_voltage(i*R))/R


def compare_terms(job,i):
    def units(k):
        return '' if k is None else round(1e3*k,7)
    # Additional turns are a mathematical sensitivity only. No acceptance
    # of any winding or multiple-pass installation on the instrument.
    turns=40 if job=='P' else 4
    return dict(job=job,abs_A=i,quarter_budget_mA=units(allowance(job,i)),
        breakout_terms_mA=units(breakout(i)),breakout_W='' if i>10 else round(i*i*SHUNT,7),
        direct_DMM_mA=units(dmm_current(i)),shunt_meter_terms_mA=units(secondary(i,job)),
        flux_meter_mA=units(flux(i,1)),turn_hypothesis=turns,turns_mA=units(flux(i,turns)))


def run(record=False,local=False):
    data=stock(record,local)
    scenarios=[compare_terms(j,float(i)) for j in ['P','H'] for i in (
        [0.,.005,.36,.48,.6,1.,1.4,2.,5.] if j=='P' else
        [0.,.05,3.6,4.8,6.,10.,14.,20.,30.,60.])]
    p=EVIDENCE/'anchor.csv'
    compare(p,csv_text(scenarios),record)
    rollup=dict(NPLC_seconds_60Hz=100/60,analog_switch_buffer_USD=round(sum(
        data[k]['initialPrice'] for k in ['ejl1134','ejl320']),5),
        shop_USD=PRICED,nominal_uA_per_code=[n/SHUNT*1e6 for n in (78.125e-9,312.5e-9)])
    receipt('anchor',[__file__,OBS,SAMPLED,'revd/market/refresh.py',PATH],
            rollup,record,[p])
    print(rollup)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--local',action='store_true')
    run(**vars(ap.parse_args()))
