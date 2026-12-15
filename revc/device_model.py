"""Read the manufacturer's local numerical data without executing its deck.

Efficient Power Conversion Corporation, EPC2361 TSPICE model 1.00.
Do not distribute the source or an expanded subcircuit with the tests.
The adapter recognizes only this pinned model, and restricts the grammar
even after verification. No device commands or file directives are imported.
"""
import ast
import math
import operator
import re
from .held import ROOT,need,data_hash

MODEL=ROOT/'docs/datasheets/revc/epc2361-v0.sp'
SHA='68e6e88af5ddf57a27140b1d12817cae78aa9a5984c40266789f92d256dd1d9c'
LINES='d0a349cb3c8b20eb02b040f5a605a846c1478196a6b38f95a0a779e503398b99'
LINK='https://epc-co.com/epc/documents/spice-files/TSPICE/EPC2361_V0_TSPICE.sp'
NODES={'sourcein','drainin','gatein','drain','gate','source'}
OPS={ast.Add:('+',operator.add),ast.Sub:('-',operator.sub),
     ast.Mult:('*',operator.mul),ast.Div:('/',operator.truediv),
     ast.Lt:('<',operator.lt),ast.Gt:('>',operator.gt)}


def checked(raw):
    need(isinstance(raw,bytes) and len(raw)<16384 and
         data_hash(b''.join(raw.split()))==SHA,'Unverified device data')
    need(data_hash(b'\n'.join(b' '.join(r.split()) for r in raw.splitlines() if r.strip()))==LINES,
         'Unverified record order or tokens')
    lines=[]
    for s in raw.decode('ascii').lower().splitlines():
        x=s.strip()
        if not x or x[0]=='*':continue
        if x[0]=='+':lines[-1]+=' '+x[1:].strip()
        else:lines.append(x)
    need(' '.join(lines[0].split())=='.subckt epc2361 gatein drainin sourcein' and
         lines[-1]=='.ends','Device interface')
    return lines[1:-1]


def parse(expr):
    return ast.parse(re.sub(r'\bif\s*\(','choose(',expr.lower().strip()
                       .replace('{','(').replace('}',')').replace('meg','e6')),mode='eval').body


def walk(t,lookup,pins=None,dialect=''):
    # No eval. Only arithmetic, four named functions and node differences.
    def inner(x):return walk(x,lookup,pins,dialect)
    if isinstance(t,ast.Constant) and type(t.value) in (int,float):
        v=float(t.value)
        need(math.isfinite(v),'Constant')
        return v
    if isinstance(t,ast.Name):return lookup(t.id)
    if isinstance(t,ast.UnaryOp) and isinstance(t.op,ast.USub):
        a=inner(t.operand)
        return f'(-({a}))' if isinstance(a,str) else -a
    if isinstance(t,ast.Compare):
        need(len(t.ops)==1 and type(t.ops[0]) in (ast.Lt,ast.Gt),'Comparison')
        op,x,y=type(t.ops[0]),inner(t.left),inner(t.comparators[0])
    elif isinstance(t,ast.BinOp):
        op,x,y=type(t.op),inner(t.left),inner(t.right)
    elif isinstance(t,ast.Call) and isinstance(t.func,ast.Name) and not t.keywords:
        name=t.func.id
        args=t.args
        if name=='v':
            need(len(args)==2 and all(isinstance(v,ast.Name) and v.id in NODES for v in args),
                 'Node reference')
            a,b=(v.id for v in args)
            if dialect:return f'V({a},{b})'
            need(pins is not None,'Voltage not a constant')
            return pins[a]-pins[b]
        if name=='choose':
            need(len(args)==3,'Selection')
            part=inner(args[0])
            if not isinstance(part,str):return inner(args[1 if part else 2])
            a,b=inner(args[1]),inner(args[2])
            if dialect=='xyce':return f'IF({part},{a},{b})'
            return f'(({part}) ? ({a}) : ({b}))'
        need(name in ('log','exp') and len(args)==1,'Unknown numeric function')
        a=inner(args[0])
        if not isinstance(a,str):return math.log(a) if name=='log' else math.exp(a)
        return ('ln' if name=='log' else 'exp')+'('+a+')'
    else:raise ValueError('Unsupported expression in device model')
    need(op in OPS,'Unknown operation')
    symbol,action=OPS[op]
    if isinstance(x,str) or isinstance(y,str):
        return f'(({x}){symbol}({y}))'
    return action(x,y)


class Model:
    def __init__(self,celsius=25.,source=MODEL):
        need(0.<=celsius<=150.,'Temperature range')
        self.temp=float(celsius)
        self.source=source
        self.fixed={'temp':self.temp}
        self.defs={}
        self.parts={}
        self.nodes={}
        self.branches={}
        items=checked(source.read_bytes())
        for item in items:
            if item.startswith('.param '):
                for pair in item.split()[1:]:
                    k,body=pair.split('=')
                    need(re.fullmatch(r'[a-z0-9_]+',k) and k not in self.defs,'Parameter')
                    self.defs[k]=parse(body)
                continue
            name,p,n,body=item.split(None,3)
            need(name not in self.nodes and p in NODES and n in NODES and
                 re.fullmatch('[rcg][a-z0-9]+',name),'Device element')
            self.nodes[name]=(p,n)
            if name[0] in 'rc':self.parts[name]=parse(body)
            else:
                kind,expr=body.split('=',1)
                need(kind in ('chg','cur') and expr[0]==expr[-1]=="'",'Source kind')
                self.branches[name]=(kind,parse(expr[1:-1]))
        need(len(self.parts)==9 and len(self.branches)==6,'Element count')
        for k in self.defs:self.get(k)
        self.passives={k:float(walk(expr,self.get)) for k,expr in self.parts.items()}
        need(all(math.isfinite(x) and x>0. for x in self.passives.values()),'Passive sign')

    def get(self,name):
        if name not in self.fixed:
            need(name in self.defs,'Unknown parameter '+name)
            x=walk(self.defs[name],self.get)
            need(type(x) is float and math.isfinite(x),'Parameter '+name)
            self.fixed[name]=x
        return self.fixed[name]

    def values(self,gate,drain,source=0.):
        pins=dict(gate=gate,drain=drain,source=source)
        return {key:walk(t,self.get,pins) for key,(_,t) in self.branches.items()}

    def deck(self,xyce):
        # Evaluate static parameters first, then use the solver's native
        # charge expressions. Each capacitor receives the signed Q(V)
        # for the same two terminals as the original behavioral source.
        nodes=self.nodes
        model=['.subckt studied gatein drainin sourcein']
        for name,value in self.passives.items():
            p,n=nodes[name]
            model.append(f'{name} {p} {n} {value:.14g}')
        for i,(name,(kind,t)) in enumerate(self.branches.items()):
            p,n=nodes[name]
            x=walk(t,self.get,dialect='xyce' if xyce else 'ng')
            if kind=='cur':
                model.append(f'Bi{i} {p} {n} I={{ {x} }}')
            else:
                body='{'+x+'}' if xyce else "'"+x+"'"
                model.append(f'Cq{i} {p} {n} Q={body}')
        return '\n'.join([*model,'.ends studied'])
