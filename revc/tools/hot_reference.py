"""Extract only numerical thermal parameters from authenticated MPAT source bytes."""
import argparse
import json
from hashlib import sha1,sha256
from pathlib import Path
import re
from revc.held import canonical,need
from revc.tools.reference import LOC,OUT,REV,data

NETWORK=OUT.parent/'heat.json'


def values(folder):
    # The loss table, firmware model and upstream license must match too.
    need(data(folder)==OUT.read_text(),'Reference inputs no longer match')
    src=(folder/'mj-mpat.html').read_text()
    result={'commit':REV,'models':{},'firmware':{}}
    blobs={f['path']:f['sha'] for f in json.loads((folder/'moteus-tree.json').read_text())['tree']}
    for key in ('moteus_hw.h','bldc_servo_structs.h','bldc_servo_control.h'):
        raw=(folder/('mj-'+key)).read_bytes()
        need(sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==blobs['fw/'+key],
             'Additional thermal reference '+key)
        result['firmware'][key]=sha256(raw).hexdigest()
    for model in ('C1','N1','X1'):
        body=src.split('class Moteus'+model+' extends MoteusController {')[1].split('\nclass ')[0]
        stripped=re.sub(r'//[^\n]*','',body.split('fetThermal: {')[1].split('},\n    },')[0])
        def read(key):
            s=re.search(r'\b'+key+r'\s*:\s*(\[[^\]]+\]|[.\dEe+\-]+)',stripped)
            if not s:
                need(key=='hard_switching_per_Hz','Unknown omitted data '+key)
                return 0.
            a=s[1].strip()
            return [float(k) for k in a.strip('[]').split(',') if k.strip()] if '[' in a else float(a)
        t={
            'R_junction':read('r_junction_pad_C_per_W'),
            'tau_junction':read('tau_junction_pad_s'),
            'C_solid':[read('c_pad_J_per_K')]*6+[read('c_thermistor_J_per_K'),
                      read('c_board_J_per_K'),read('c_spreader_J_per_K')],
            'tau_read':read('thermistor_lag_s'),
            'to_air':read('g_pad_ambient_W_per_K')+[read('g_thermistor_ambient_W_per_K'),
                      read('g_board_ambient_W_per_K'),read('g_spreader_ambient_W_per_K')],
            'coupling':[[k,6,g] for k,g in enumerate(read('g_pad_thermistor_W_per_K'))]+
                       [[6,7,read('g_thermistor_board_W_per_K')]]+
                       [[k,8,read('g_pad_spreader_W_per_K')] for k in range(6)]+
                       [[int(a),int(b),g] for a,b,g in zip(read('coupling_a'),read('coupling_b'),
                                read('coupling_W_per_K'),strict=True)],
            'R25':read('rds_on_25C_ohm'),'alpha':read('rds_on_tempco_per_C'),
            'R_added':[read('r_extra_ohm'),read('r_extra_ohm')+read('shunt_ohm')],
            'fixed_J_V':read('switching_energy_J_per_V'),
            'hard_s_per_Hz':read('hard_switching_per_Hz'),
            'hard_J_A2':read('switching_energy_J_per_A2'),
            'diode_Vs':read('deadtime_diode_V_s'),
            'hard_J_VA':[read('switching_energy_J_per_V_A')+
                      .5*read('switching_loss_scale')*read('gate_switch_charge_coulomb')*
                      (1/read(k+'_source_A')+1/read(k+'_sink_A')) for k in ('hs','ls')]
        }
        need(len(t['coupling'])==13+read('network_couplings'),'Edges')
        result['models'][model.lower()]=t
    return canonical(result)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--folder',type=Path,default=LOC)
    ap.add_argument('--record',action='store_true')
    args=ap.parse_args()
    text=values(args.folder)
    if args.record:
        NETWORK.write_text(text)
    else:
        need(NETWORK.read_text()==text,'Review thermal constants')
    print('Matched numerical heat inputs',REV)
