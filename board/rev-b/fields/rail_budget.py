"""Representative converter and board loads, never a measurement or a rating.

Currents in A. Every load has explicit positive and return contacts so
the plane gradient can be applied to the two ends of a measurement.
"""
from collections import defaultdict
from dataclasses import dataclass,field
import math

from metal import FOLDER,LEGS,table
from loads import ref,model
from buck import number


@dataclass(frozen=True)
class Stage:
    source:str
    control:str
    ctl_pin:int
    top:str
    low:str
    ref_V:float
    inlet:str
    inlet_pin:int
    efficiency:tuple

    @property
    def ratio(self):
        return number(model().parts[self.top].value)/number(model().parts[self.low].value)

    @property
    def volts(self):
        return (1.+self.ratio)*self.ref_V

    @property
    def input(self):
        return model().parts[self.inlet].net(self.inlet_pin)

    def absolute(self,g,b,*,vref=None):
        """Positive rail at feedback pick-up, mV relative to battery return."""
        return self.ratio*(g-b)+g+(self.ref_V if vref is None else vref)*1000*(1.+self.ratio)


stages={
    '3V3':Stage('DC.L3','DC.U3',2,'DC.FT','DC.FB',.50,'DC.U3',1,(.90,.83)),
    '5V':Stage('DC.L','DC.U5',4,'DC.TOP','DC.BOT',.8,'DC.U5',3,(.91,.84)),
    'DRV15':Stage('DRV.L','DRV.REG',1,'DRV.TOP','DRV.BOT',1.20,'DRV.REG',2,(.88,.8)),
    'SAFE12':Stage('SAFE.L','SAFE.REG',1,'SAFE.TOP','SAFE.BOT',1.20,'SAFE.REG',2,(.75,.60))}


def high(case):
    """Phase gate and local sensing estimates. Deliberately vary efficiency."""
    assert case in (0,1)
    def pick(x,y):
        return (x,y)[case]
    def val(tag):
        return number(model().parts['AU.'+tag].value)
    bias=2.5*(1+val('FB1')/val('FB2'))
    line=stages['DRV15'].volts
    mod=pick(.0072,.0098)
    trip=pick(.0032,.0043)
    reg=pick(.002,.005)
    sensor=mod+trip+reg
    r=val('LIM')
    input_V=bias-sensor*r
    local_out=pick(5.,4.75)
    ldo=input_V*sensor-local_out*(mod+trip)
    bias_feedback=bias/(val('FB1')+val('FB2'))
    freq=pick(20.e3,40.e3)
    # Intrinsic and extra gate charge are separate. Use the actual
    # bias on each side. The higher case also includes +5% on GX.
    q=pick(110.e-9,175.e-9)
    gx=val('GXH')*pick(1.,1.05)
    assert val('GXH')==val('GXL')
    gate_avg=(q+gx*bias)*freq
    low_gate=(q+gx*line)*freq
    iq=pick(.004,.0059)
    # Half the period high on each side. 10 kΩ static discharge path.
    # Allow a further 0.5 to 1 mA for the desaturation circuit and
    # unmodeled drive load. Do not assume that all of it is chip heat.
    drive=iq+gate_avg+pick(.0005,.001)
    # OUTH feeds the anode when on. Use a 0 V anode at 50% duty,
    # and test an individual continuously asserted side at -0.5 V
    # and -1% resistance as a deliberately simultaneous rail stress.
    assert val('AUXH')==val('AUXL')==3900.
    def auxiliary(v):
        return pick(.5*v,(v+.5)/.99)/val('AUXH')
    upper=drive+.5*bias/val('GSH')+auxiliary(bias)
    lower=drive-gate_avg+low_gate+.5*line/val('GSL')+auxiliary(line)
    demand=upper+sensor+bias_feedback
    output=bias*demand
    eta=pick(.30,.22)
    source=output/eta
    losses=sensor**2*r+ldo+local_out*(mod+trip)+upper*bias+bias_feedback*bias
    assert math.isclose(losses,output,abs_tol=1.e-12)
    return dict(bias_V=bias,mod_A=mod,comp_A=trip,reg_ground_A=reg,load_A=sensor,
                reg_input_V=input_V,reg_W=ldo,limit_W=r*sensor**2,gate_A=gate_avg,
                low_gate_A=low_gate,upper_A=upper,lower_A=lower,local_A=demand,bias_W=output,
                input_W=source,input_A=source/line,converter_W=source-output,
                charge_H_A=auxiliary(bias),charge_L_A=auxiliary(line))


@dataclass
class Demand:
    case:int
    # (component-key, pin) -> current drawn from the rail, positive for loads
    ports:dict=field(default_factory=lambda:defaultdict(lambda:defaultdict(float)))
    totals:dict=field(default_factory=dict)

    def load(self,rail,contact,ground,a,ground_pin=None):
        assert a>=0.
        k,n=contact
        assert model().parts[k].net(n)==rail,(k,n,rail)
        self.ports[rail][contact]+=a
        if ground_pin is not None:
            ground=(ground,ground_pin)
        if ground is not None:
            assert model().parts[ground[0]].net(ground[1])=='GND',ground
            self.ports['GND'][ground]-=a

    def chip(self,key,pos,neg,x,y):
        net=model().parts[key].net(pos)
        assert net in stages
        self.load(net,(key,pos),key,(x,y)[self.case]*.001,neg)

    def all_loads(self):
        def pick(x,y):
            return (x,y)[self.case]
        h=high(self.case)
        # Logic supply monitor with reset released. SBVS050N p6 gives 6 µA
        # at 6.5 V. Try 10 µA. logic_supply.py adds 1 mA for startup,
        # including the pull-up load when reset is asserted.
        self.chip('DC.SEQ',6,2,.006,.010)
        self.load('5V',('DC.UT',1),('DC.UB',2),stages['5V'].volts/13830.)
        self.load('5V',('DC.PU',1),('DC.ENL',2),stages['5V'].volts/30000.)
        self.load('3V3',('DC.FT',1),('DC.FB',2),stages['3V3'].volts/66400.)
        # One source pin per chip for the applied loads. Other supply pins
        # remain connected by their actual copper, no package shortcuts.
        for k in LEGS:
            self.load('DRV15',(k+'.BIAS',7),(k+'.BIAS',8),h['input_A'])
            self.load('DRV15',(k+'.DRVL',5),(k+'.DRVL',3),h['lower_A'])
            for side in 'HL':
                self.chip(k+'.DRV'+side,15,9,2.6,4.)
            self.chip(k+'.MOD',8,5,3.3,4.8)
            self.chip(k+'.OC',8,5,1.8,2.2)
            # Masks, safety pulls and the active-low bias PG indicator
            self.chip(k+'.AND',14,7,1.,2.)
            self.chip(k+'.OR',14,7,1.,2.)
            self.load('3V3',(k+'.PGB',1),(k+'.BIAS',1),.0007)
        # Signed branch power and its auxiliary reference.
        self.chip('IN.CUR',5,4,2.,3.)
        self.load('3V3',('IN.ZH',1),('IN.ZL',2),stages['3V3'].volts/600.)
        # Lump the pullups by page. The light case represents active
        # control and both differential encoder links on both axes.
        for k in ['PROOF.WDA','PROOF.WDB']:
            self.chip(k,8,4,3.,6.)
        for x in 'AB':
            k='SENS'+x
            self.chip(k+'.RX',16,8,12.,25.)
            self.chip(k+'.ADC',7,9,1.,2.5)
            self.chip(k+'.ADC',10,17,.5,2.)
            for p in ('ROTOR','OUTPUT'):
                self.load('5V',(k+'.PWR',1),(k+'.'+p,2),pick(.075,.2))
            self.chip('PERMIT'+x+'.MON1',14,7,9.,19.)
        # Reference bias, enable and ADC charge. Pin 2 senses return.
        self.chip('SENSB.REF',4,1,.080,.110)
        self.chip('SENS.AMP',4,11,3.,5.)
        self.chip('SENS.EE',8,4,2.,6.)
        self.chip('SENS.TX',16,8,72.,110.)
        self.chip('CLK.CLK',20,10,26.,42.)
        self.chip('CAN.CAN',1,2,4.,8.)
        self.chip('ETH.PHY',19,21,12.,22.)
        self.load('3V3',('ETH.BEAD',1),('ETH.PHY',25),pick(.06,.09))
        self.chip('ETH.XO',4,2,8.,17.)
        self.chip('IO.BUF',20,10,14.,28.)
        self.chip('SCAN.SR0',16,8,4.,10.)
        # Socket currents are design assumptions. Split at each contact
        # rather than shorting the ground planes through the module.
        for n,g in [(52,47),(54,53),(56,59),(58,53),(60,59)]:
            self.chip('SOM.J2',n,g,100.,200.)
        for key,pin,g in [('J1',24,27),('J1',26,27),('J1',29,28),('J1',31,28),('J2',2,1),('J2',4,1)]:
            self.chip('SOM.'+key,pin,g,10.,30.)
        for k in ('D1','D2'):
            self.chip(k+'.DRV',6,3,4.,10.)
            self.chip(k+'.CMP',8,4,3.,5.)
        for k in ('D1','D2','LIMIT'):
            current=(stages['SAFE12'].volts-2.5)/number(model().parts[k+'.ZB'].value)
            self.load('SAFE12',(k+'.ZB',1),(k+'.REF',2),current)
        for k in ['LIMIT.DC','LIMIT.LINK','LIMIT.AMPS','T.PAIR0','T.PAIR1','T.PAIR2']:
            # SLCS006Z p8 gives 0.8 mA at 5 V, 1.0 mA at 36 V typical
            # and 1.6 mA maximum at 36 V over temperature, per package.
            assert model().parts[k].mpn=='LM2901BIPWR'
            self.chip(k,3,12,1.,1.6)
        self.load('3V3',('IN.CUR',5),('LIMIT.FAIL',2),pick(32.e-6,67.e-6))
        ladder=sum(number(model().parts['LIMIT.'+key].value) for key in ('UP','MID','LOW'))
        self.load('3V3',('LIMIT.UP',1),('LIMIT.LOW',2),stages['3V3'].volts/ladder)
        # Nominal resistance at 25 °C or 100 °C from TDK curve 8509.
        for leg in LEGS:
            current=stages['3V3'].volts/(1.e4*(1.+pick(1.,.097381)))
            self.load('3V3',('T.P'+leg,1),(leg+'.TEMP',2),current)
        for stem in ('T.HOT','T.BAD'):
            current=stages['3V3'].volts/sum(number(model().parts[stem+k].value) for k in ('UP','DN'))
            self.load('3V3',(stem+'UP',1),(stem+'DN',2),current)
        self.load('LINK',('IN.BLEED0',1),('IN.BLEED3',2),48./4840.)
        self.load('LINK',('IN.V1',1),('IN.V3',2),48./21000.)
        # Assemble the power tree from its leaves. Converter return current
        # equals Iout-Iin. For the external freewheel diode its anode carries
        # most of that difference, so put 85% there.
        for name,stage in stages.items():
            output=sum(self.ports[name].values())
            in_v=48. if stage.input=='LINK' else stages[stage.input].volts
            watts=output*stage.volts
            loss=watts*(1/stage.efficiency[self.case]-1.)
            current=(watts+loss)/in_v
            self.totals[name]=(output,current,watts,loss)
            self.ports[name][(stage.source,2)]-=output
            self.load(stage.input,(stage.inlet,stage.inlet_pin),None,current)
            fraction=.85 if name=='DRV15' else 0.
            if fraction:
                for n in (1,2):
                    self.ports['GND'][('DRV.D',n)]+=.5*fraction*(output-current)
            self.ports['GND'][(stage.control,stage.ctl_pin)]+=(1.-fraction)*(output-current)
        source=sum(self.ports['LINK'].values())
        self.ports['LINK'][('IN.SH',2)]-=source
        # Auxiliary loads draw from the connector, independent of any
        # specified phase currents. The battery return closes externally.
        self.ports['GND'][('branch',0)]+=source
        for rail,contacts in self.ports.items():
            assert abs(sum(contacts.values()))<1.e-12,(rail,contacts)
        self.totals['LINK']=(source,source,48.*source,0.)
        return self


def hand():
    # Ideal 0.5 V reference at a 20 mV regulator ground, 19 mV divider.
    # The 56.2/10.2 pair multiplies the bottom mismatch by 5.509804.
    s=stages['3V3']
    assert math.isclose(s.absolute(20.,19.),3280.4117647058824,rel_tol=0.,abs_tol=1.e-10)
    # 110 nC plus 3.3 nF at 15.275 V, then 20 kHz. Also test the
    # intrinsic charge alone and 12.4 mA into 68 Ω as before.
    h=high(0)
    assert math.isclose(h['charge_H_A'],.00195833333333,abs_tol=1.e-12)
    assert math.isclose(h['gate_A'],.00320815,abs_tol=1.e-12)
    assert math.isclose(h['gate_A']-3.3e-9*h['bias_V']*20000,.0022,abs_tol=1.e-12)
    assert math.isclose(high(1)['gate_A'],.009117115,abs_tol=1.e-12)
    assert math.isclose(h['reg_input_V'],14.4318,abs_tol=1.e-10)
    assert math.isclose(h['reg_W'],.12695432,abs_tol=1.e-10)
    for c in (0,1):
        d=Demand(c).all_loads()
        # Count all converter inputs once. Cross-check the whole 48 V
        # input power against every terminal load plus conversion losses.
        watts=0.
        upstream={(s.inlet,s.inlet_pin) for s in stages.values()}
        for rail,pins in d.ports.items():
            if rail=='GND':
                continue
            v=48. if rail=='LINK' else stages[rail].volts
            watts+=v*sum(i for p,i in pins.items() if i>0 and p not in upstream)
            watts+=d.totals[rail][3]
        assert math.isclose(watts,d.totals['LINK'][2],abs_tol=1.e-10)


def report():
    hand()
    summary=[]
    detail=[]
    bias=[]
    for case in (0,1):
        d=Demand(case).all_loads()
        name=('study','high')[case]
        h=high(case)
        bias.append([name,*h.values()])
        print(name,'high bias', {k:round(v,5) for k,v in h.items()})
        for rail,(a,b,w,heat) in d.totals.items():
            v=stages[rail].volts if rail in stages else 48.
            summary.append([name,rail,v,a,b,w,heat])
            print(name,rail,[round(x,5) for x in (v,a,b,w,heat)])
        for rail,ports in d.ports.items():
            for (k,n),a in ports.items():
                detail.append([name,rail,k,n,a])
    table(FOLDER/'rail-budget.csv','Load Rail Voltage_V Output_A Input_A Output_W Loss_W',summary)
    table(FOLDER/'rail-contacts.csv','Load Rail Key Pin Draw_A',detail)
    table(FOLDER/'local-bias.csv','Load '+' '.join(h.keys()),bias)


if __name__=='__main__':
    report()
