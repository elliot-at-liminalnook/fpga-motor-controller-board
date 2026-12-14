"""Proposed bulk-resistance and port transformations. Unexecuted and unverified."""
import re


def recenter(text):
    """Move both H detector voltages to a local datum, reflecting every load.

    For an isolated input branch a-b, E copies v(a,b) to x-0. The E
    branch current is minus the internal load. The F source therefore has
    gain -1. Sum of the powers taken by E and F is identically zero.
    Observations use the local datum. The ideal current probes are retained.
    """
    old='XocH senseH sw pinONH desH guardH'
    probe='v(desH,sw) v(xocH.sense,sw)'
    final='i(v.xocL.vsink)\nquit'
    if (text.count(old)!=1 or text.count(probe)!=1 or text.count(final)!=1 or
            text.count('desH')!=2 or any(q.lower() in text.lower() for q in ('copydr','copydrv','Idet','Igateport'))):
        raise ValueError('Unknown detector ports or additional load')
    block='\n'.join(['Ecopydr detdr 0 senseH sw 1','FIdet senseH sw Ecopydr -1',
                    'Ecopydrv detout 0 pinONH sw 1','FIgateport pinONH sw Ecopydrv -1',
                    'XocH detdr 0 detout desH guardH'])
    return text.replace(old,block).replace(probe,'v(desH) v(xocH.sense)').replace(
          final,'i(v.xocL.vsink) v(detdr) v(detout) i(Ecopydr) i(Ecopydrv)\nquit')


def externalize(text):
    """Put each native detector diode series resistance into an explicit R.

    Same 27 °C model, AREA=1, no scaling, no resistance temperature
    coefficients or noise study. Capacitance remains at the outer terminal.
    """
    if any(test in text.lower() for test in ('_extr','trs1=','trs2=','rbulk_','area=','.temp ')):
        raise ValueError('Unsupported device scaling')
    for name,model in [('neg','clamp'),('zener','positive'),('sense','fast')]:
        card=r'(?m)^D'+name+r' (\S+) (\S+) '+model+r'\n(\.model '+model+r' D\([^\n()]*?) rs=([0-9.]+)( [^()\n]*tnom=27\))$'
        def insert(m):
            u,v,start,r,end=m.groups()
            if not 0.<float(r)<1.e3:
                raise ValueError('Invalid diode resistance')
            return (f'D{name} {u} {name}_extr {model}\nRbulk_{name} {name}_extr {v} {r}\n'
                    +start+' rs=0'+end)
        text,count=re.subn(card,insert,text)
        if count!=2:
            raise ValueError('Expected two identical detector types for '+name)
    return text
