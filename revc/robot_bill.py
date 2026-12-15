"""Compare controllers with the same two support mechanisms per loaded joint.

Reuse the manufacturing and cable calculations. Separate priced allowances,
known component masses and open quotation items. Nothing here credits an
independent mechanical support, qualified cooler or working cutoff.
"""
import argparse
import csv
from dataclasses import dataclass, replace
from functools import lru_cache
import math

from . import economics as e, installed_support as ins, buyer_motion, cell_curves
from .baseline import rounded, save, tab
from .held import HERE, EVIDENCE, digest, data_hash, need, canonical

w, pop, rail, ip = e.w, e.pop, ins.rail, ins.ip
LAYOUT = pop.PLANS | {'central-mcu':pop.Architecture('central', pop.PER, 'can')}
PROTECT = ins.dist.REFERENCE
CELL_USD = 7.99
CELL_G = cell_curves.SOURCES['P45B'].max_g
CELL_SOURCE = 'https://www.18650batterystore.com/products/molicel-p45b'
PRICE_STATUS = 'USD example listed out of stock, December 15 2026. No pack quote.'
PART = 'EEH-ZS1J151V'
# Input range ceilings, distinct from unverified transient survival.
INPUT_V = {'c1':51., 'n1':54., 'x1':54.}
SCOPE = ((9,12), (10,8), (10,12), (9,8))


@lru_cache(maxsize=1)
def inventory():
    with (EVIDENCE/'cutoff-inventory.csv').open() as f:
        rows = [r for r in csv.DictReader(f) if r['method']=='original' and r['part']=='ZS']
    valid = {(int(r['series']), int(r['gear']), r['case']):r for r in rows}
    need(len(valid) == len(rows) == 24, 'Capacitor scenario identity')
    return valid


@dataclass(frozen=True)
class Robot:
    name: str = 'region'
    axes: int = 24
    cells: int = 9
    gear: int = 12
    condition: str = 'slower'
    missing: int = 1
    paired: bool = True
    extra_W: float = 1.5
    default_rate: bool = True

    def __post_init__(self):
        need(self.name in LAYOUT and self.axes in (24,48) and (self.cells,self.gear) in SCOPE and
             self.condition in ('earlier','slower','forced','tight','external') and
             self.missing in (0,1) and 0. <= self.extra_W <= 20., 'Cost scenario')
        need(self.stock['status']=='within screen', 'Unsupported storage combination')

    bank = 'ZS'
    length = 1.35

    @property
    def purchased_limit(self):
        return min((INPUT_V[m] for m in self.plan.engines if m in INPUT_V),default=None)

    @property
    def stock(self):
        return inventory()[self.cells,self.gear,self.condition]

    @property
    def profile(self):
        return rail.LIMITS[str(self.cells)]

    @property
    def plan(self):
        return LAYOUT[self.name]

    @property
    def wire(self):
        return rail.Span(axes=self.axes, gear=self.gear, cells=self.cells, profile=self.profile,
                         length=self.length, fixed_hz=self.rate('H'))

    @property
    def brakes(self):
        return 'both' if self.paired else 'motor'

    @property
    def extra(self):
        return 'both' if self.paired else 'none'

    def pair(self, k):
        # Preserve the exact two mechanisms and older single-mechanism alternative.
        return ins.Installation('region', self.axes, self.profile, self.gear, extra=self.extra).pair(k)

    def brake(self, k):
        if k=='P':
            return None
        ans = {name:sum(ins.support.BRAKES[i][name] for i in self.pair(k))
               for name in ('mass_g','open_W','pull_W')}
        # The extra controller is an input load, not additional coil power.
        # The branch model divides its input by coil efficiency.
        if self.paired:
            for key in ('open_W','pull_W'):
                ans[key] += PROTECT.coil_efficiency*self.extra_W
        return ans

    def store(self, k):
        count = int(self.stock[{'P':'light','arm':'arm','H':'heavy'}[k]])
        return {'part':PART, 'installed':count+self.missing}

    def reduction(self, k):
        return self.gear if k=='H' else pop.shop.PROF[k]['gear']

    def rate(self, k):
        engine = self.plan.engine(k)
        if engine in ('m4','ecp'):
            return 60000
        if self.default_rate:
            return buyer_motion.face.FAMILY[engine][1]
        return 17000 if self.cells==10 and k=='H' and self.gear==8 else 15000

    def cooler(self, k):
        return pop.System.cooler(self, k)


@lru_cache(maxsize=256)
def wiring(s):
    return ip.sized(s, PROTECT)


@lru_cache(maxsize=256)
def metrics(s):
    cable = wiring(s)
    low = s.profile.low
    floor = low*(1.-cable.setting.drop_target)
    minimum = math.inf
    for b in ip.loads(s, cable.phases, 'help', PROTECT, cable.setting):
        axis = b.motor
        if b.bought:
            axis = replace(axis, util=buyer_motion.usable(b.model,b.hz))
        minimum = min(minimum, floor-axis.vbus(b.i,b.speed))
    steady = ip.solve(s, *cable.paths(), 'run', low, PROTECT)[0]
    hold = ip.solve(s, *cable.paths(), 'hold', low, PROTECT)[0]
    reserved = rail.booked(s, cable, 60., low)
    available = 142.5*s.axes/24.
    sample = ip.solve(s, *cable.paths(), 'help', low, PROTECT)[0]
    need(sample['source_A']<=reserved+1.e-5 and
         max(cable.drop)<=low*cable.setting.drop_target+1.e-9, 'Insufficient feed')
    return dict(supply_V=low, drive_floor_V=floor, booked_A=reserved, free_A=available-reserved,
                assist_V=rail.first_floor(s, cable, available), low_assist_room_V=minimum,
                run_W=steady['source_W'], hold_W=hold['source_W'], output_W=steady['joint_output_W'],
                efficiency_pct=steady['joint_eff_pct'], wire_g=cable.grams, wire_USD=cable.usd)


@lru_cache(maxsize=36)
def second_electronics(units, robots, process):
    """Illustrative extra coil card. No qualification or independence assumed."""
    u = (w.Use('watch','MSPM0G3507SPTR'), w.Use('link','TCAN1042HGVDRQ1'))
    board = w.Board('coil card', units, ('watch','services','brake'), u)
    meta = board.estimate(process)
    starts = w.budget(units*robots+process.spare_kits, process, 1)
    named = sum(w.piece(x.part, starts, process)[1] for x in u)
    each = (named + meta['missing_USD'] + process.board_per_cm2*meta['area_cm2'] +
            process.labor_hour*meta['test_minutes']/60.)
    assembly = sum(sum(w.assembly(meta, lot, process.side_count).values()) for lot in w.lots(starts))
    return (each*starts+assembly)/robots, units*meta['installed_g']


def item(name):
    x = e.INSTALL[name]
    return float(x['USD']), float(x['grams'])


def extra_costs(s, robots, process):
    n = s.axes*2//3
    card, grams = second_electronics(n, robots, process)
    # A separate channel at each supported joint, on the same service route.
    length = wiring(s).phases[0].length
    add = [('release converter',n),('signal ends',n),('attachment',n),('coil lead',length*n)]
    usd = sum(item(k)[0]*q for k,q in add)+4.*n*process.service_scale*process.labor_hour/60.
    g = sum(item(k)[1]*q for k,q in add)
    return card, grams, usd, g


@lru_cache(maxsize=400)
def price(s, robots=1, process=e.SETTING):
    need(s.paired, 'Bundle the extra paths explicitly')
    # Reuse all non-coil services. Reverse the legacy single-brake wire
    # charge before adding the actual paired and protected feeder.
    old = replace(s, paired=False, extra_W=0.)
    basic = e.install(old, robots, process)
    before = e.cabling(old)
    after = wiring(s)
    need(abs(before[0]-wiring(old).usd)<1.e-8 and abs(before[1]-wiring(old).grams)<1.e-8,
         'Legacy wire charge')
    main = basic['installed_USD']-before[0]+after.usd
    mass = basic['installed_g']-before[1]+after.grams
    card, cg, other, og = extra_costs(s, robots, process)
    drives = main+card+other
    drive_g = mass+cg+og
    brake_g = sum(ins.support.BRAKES[i]['mass_g'] for k in pop.JOBS for i in s.pair(k))*s.axes//3
    sensors, sensor_g = basic['instrument_USD'],basic['instrument_g']
    # The old illustration charges an entire unspecified pack. Replace it
    # with bare cell bodies here, keeping the pack hardware outside the sum.
    multiple = s.axes//24
    cells = 5*s.cells*multiple
    motor_host = basic['other_USD']-multiple*item('battery')[0]
    motor_g = basic['other_g']-multiple*item('battery')[1]
    priced = drives+sensors+motor_host+CELL_USD*cells
    g = drive_g+sensor_g+motor_g+brake_g+CELL_G*cells
    locks = s.axes*4//3
    need(brake_g == 17360*multiple and abs(basic['support_g']-6240.*multiple)<1.e-7,
         'Check support identity')
    return dict(controllers_USD=basic['drives_USD'],adapter_USD=basic['adapter_USD'],
         cooling_mount_USD=basic['mount_USD'],primary_USD=main, primary_g=mass,
         secondary_board_USD=card, secondary_board_g=cg, secondary_services_USD=other,
         secondary_services_g=og, drive_USD=drives,drive_g=drive_g,
         sensors_USD=sensors,sensors_g=sensor_g, brakes=locks, brake_g=brake_g,
         motors_host_USD=motor_host, motors_host_g=motor_g, cells=cells, cell_USD=CELL_USD*cells,
         cell_g=CELL_G*cells, priced_USD=priced, subtotal_g=g, cans=sum(s.store(k)['installed'] for k in pop.JOBS)*s.axes//3,
         with_proxy_USD=priced+130.*locks)


def identity(s):
    ceiling = s.purchased_limit
    budget = float(s.stock['budget_V'])
    return dict(name=s.name, axes=s.axes, series=s.cells, gear=s.gear,
                scene=s.condition, allowance=s.missing, extra_W=s.extra_W,
                comparison_V=budget, published_V=ceiling,
                outside_input_range=None if ceiling is None else int(budget>ceiling))


def check_old():
    """Keep the control case on the older energy assumptions exactly."""
    with (EVIDENCE/'installed-support-motion.csv').open() as f:
        for row in csv.DictReader(f):
            cells, gear = int(row['window']), int(row['reduction'])
            if (cells,gear) not in SCOPE or row['arrangement']!='both' or int(row['axes'])!=24:
                continue
            s = Robot(row['implementation'], 24, cells, gear, 'earlier', 0, True, 0., False)
            # The earlier installation inventory used 5 us, plus a nominal
            # capacitor life allowance. Do not silently change that assumption.
            for k in pop.JOBS:
                need(s.store(k)['installed']==ins.counts()[str(cells),k,s.reduction(k)],
                     'Legacy count')
            m = metrics(s)
            for here, old in [('run_W','run_W'),('hold_W','hold_W'),('wire_g','wire_g'),
                               ('booked_A','booked_help_A')]:
                need(abs(m[here]-float(row[old])) < .0001, 'Legacy service '+here)
            yield rounded(dict(**identity(s), run_W=m['run_W'], wire_g=m['wire_g'], booked_A=m['booked_A']))


def candidates():
    for name in LAYOUT:
        for cells, gear in ((9,12),(10,8)):
            yield Robot(name, 24, cells, gear)
    for name in ('region','local','buy'):
        for cells,gear in ((9,8),(10,12)):
            yield Robot(name,24,cells,gear)
    for name in ('region','local','buy','pair','central-mcu'):
        yield Robot(name,48)


def compare(s, n, process=e.SETTING):
    custom = price(s, n, process)
    purchase = price(replace(s,name='buy'), n, process)
    less = purchase['drive_USD']-purchase['adapter_USD']
    for key in ('sensors_USD','cell_USD','brakes','motors_host_USD','brake_g'):
        need(abs(custom[key]-purchase[key])<1.e-6, 'Comparison scope '+key)
    saving = purchase['drive_USD']-custom['drive_USD']
    return dict(robot_saving_USD=saving, batch_saving_USD=n*saving,
                compare_buyer_outside=int(float(s.stock['budget_V']) > INPUT_V['c1']),
                buy_without_adapter_USD=less, purchase_adapter_each=purchase['adapter_USD']/s.axes,
                tie_adapter_each=(custom['drive_USD']-less)/s.axes,
                buy_extra_g=purchase['drive_g']-custom['drive_g'])


def sensitivity():
    for name in ('region','buy'):
        for s in (Robot(name,condition='earlier',missing=0), Robot(name,missing=0), Robot(name),
                  Robot(name,condition='forced'), Robot(name,condition='tight'),
                  Robot(name,extra_W=0.),Robot(name,extra_W=3.),Robot(name,extra_W=6.),
                  Robot(name,cells=10,gear=8,condition='tight'),Robot(name,cells=10,gear=12,condition='tight')):
            yield rounded(dict(**identity(s), **metrics(s), **price(s)))


def development():
    s = Robot()
    for n in range(1, 101):
        row = compare(s,n)
        target = 100000.
        required = row['tie_adapter_each']+target/(s.axes*n)
        yield rounded(dict(robots=n, **row, assumed_development_USD=target,
                     required_adapter_each=required,
                     program_net_USD=row['batch_saving_USD']-target))


def verify(record=False):
    legacy = list(check_old())
    units = list(candidates())
    products = [rounded(dict(**identity(s), orders=orders, **price(s,orders),
                             **compare(s,orders))) for s in units for orders in (1,10,100)]
    power = [rounded(dict(**identity(s), **metrics(s))) for s in units]
    probes = list(sensitivity())
    project = list(development())
    need(len(legacy)==8 and len(products)==111 and len(power)==37 and len(probes)==20
         and len(project)==100, 'Robot cost coverage')
    doc = dict(inputs={},tables={},cell_URL=CELL_SOURCE,cell_max_g=CELL_G,
               cell_USD=CELL_USD, price_status=PRICE_STATUS, secondary_ctrl_each_W=1.5,
               purchased_max_V=INPUT_V, models={k:'https://mjbots.com/products/moteus-'+k for k in INPUT_V},
               estimate_excludes=['pack hardware','brake quotation, second transmission and mounting',
                    'structures and mechanical interface','additional active cooling',
                    'development, integration and proof of independence'])
    for key in ('robot_bill.py','economics.py','workshop.py','installed_support.py','installed_power.py',
                'buyer_motion.py','rail_choice.py','cell_curves.py','population.py','harness.py',
                'reference/brakes.csv','reference/assembly-counts.csv','reference/install-budgets.csv',
                'reference/cost-blocks.csv','reference/catalog.csv','evidence/installed-support-motion.csv',
                'evidence/cutoff-inventory.csv','evidence/cell-curves.json','evidence/economics.json'):
        doc['inputs']['revc/'+key] = digest(HERE/key)
    for name, rows in [('legacy',legacy), ('cases', products), ('power',power),
                       ('sensitivity',probes),('development',project)]:
        body = tab(rows)
        save(EVIDENCE/('robot-bill-'+name+'.csv'), body, record)
        doc['tables'][name] = data_hash(body.encode())
        print(name,len(rows))
    save(EVIDENCE/'robot-bill.json',canonical(doc),record)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
