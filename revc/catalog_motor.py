"""Direct catalog torque and speed checks. No assumed controller current convention."""
import argparse
import csv
import math
from .actuator import Axis, TARGETS, HERE, EVIDENCE, need, rounded, digest, tab, canonical, save

SOURCE=HERE/'reference/motors.csv'
MOTORS={r['model']:r for r in csv.DictReader(SOURCE.read_text().splitlines())}
FOLDER=HERE.parent/'docs/datasheets/revc'


def catalog(name,gear,eta,voltage,job='H'):
    entry=MOTORS[name]
    val=lambda key:float(entry[key])
    paired=entry['terminals']=='integrated'
    need(gear>=1 and 0<eta<=1 and (not paired or (gear==eta==1.)),
         'Use published output torque and speed for integrated drive')
    a=Axis(job)
    rpm=a.base['speed']*60/math.tau
    rpm_limit=entry['rpm'+str(voltage)]
    # A rated speed is a reference, not an independent peak-power guarantee.
    w=gear*rpm
    ratio=max(a.original(point)/val(col)/eta for point,col in
              (('continuous','torque_Nm'),('peak','peak_Nm')))
    rmax=float(rpm_limit)/rpm if rpm_limit else ''
    tau=val('L_uH')/val('R_mohm')
    r=val('torque_Nm')*gear*eta
    p=val('peak_Nm')*gear*eta
    if r<a.original('continuous') or p<a.original('peak'):
        screen='below torque'
    elif not rpm_limit:
        screen='speed unknown'
    elif w>float(rpm_limit):
        screen='above rated speed'
    else:
        screen='inside separate catalog values'
    return rounded(dict(model=name,job=job,test_V=voltage,external_gear_ratio=gear,eff=eta,
        min_gear_torque=ratio,max_gear_rated_speed=rmax,nominal_output_Nm=r,peak_output_Nm=p,
        margin_cont_Nm=r-a.original('continuous'),margin_peak_Nm=p-a.original('peak'),
        required_motor_or_module_rpm=w,catalog_rpm=rpm_limit,
        electrical_Hz=val('poles')*w*(9 if paired else 1)/60,
        motor_reflected_kgm2='' if paired else val('rotor_g_cm2')*1e-7*gear**2,
        mechanical_result=screen,computed_L_R_ms=tau,printed_ms=val('tau_ms'),
        electrical_time_ratio=tau/val('tau_ms'),
        backdrive_per_fine_step=val('back_drive_Nm')/(a.torque_per_A*TARGETS[job]) if paired else '',
        price_low_usd=val('price_low_usd'),price_high_usd=val('price_high_usd'),weight_g=val('weight_g')))


def cases():
    for job in ('H','arm'):
        for name,entry in MOTORS.items():
            if entry['terminals']=='integrated':
                yield catalog(name,1,1.,48,job)
                continue
            for voltage in [24,48]:
                for g in (4,6,8,10,12,14,16):
                    for eta in (.8,.9,.95):
                        yield catalog(name,g,eta,voltage,job)


def verify(record=False,local=False):
    for name,entry in MOTORS.items():
        if local:
            need(digest(FOLDER/(name+'.pdf'))==entry['sha256'],'Document hash mismatch '+name)
    x=catalog('RI100-KV105',12,.9,48)
    need(abs(x['nominal_output_Nm']-19.008)<1.e-8 and
         abs(x['motor_reflected_kgm2']-.0031032)<1.e-10,'Torque and inertia')
    need(2.9<x['computed_L_R_ms']<2.92,'L/R time units')
    rows=list(cases())
    need(len(rows)==338,'Catalog coverage')
    save(EVIDENCE/'motors.csv',tab(rows),record)
    save(EVIDENCE/'motors.json',canonical(dict(scope='Independent torque, speed, time units and sizing only',
        sources={p.name:digest(p) for p in [SOURCE,HERE/'catalog_motor.py',HERE/'actuator.py',
                                        HERE.parent/'revb/profiles.json']})),record)
    print(len(rows),'mechanical screens.','Document hashes matched.' if local else
          'Printed values used. Use --local for optional PDF hashes.')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--local',action='store_true')
    args=ap.parse_args()
    verify(args.record,args.local)
