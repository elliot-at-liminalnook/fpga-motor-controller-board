"""Price the actual signals used by the simulation, including missing allowances."""
import math,csv
from . import HERE
from dataclasses import replace
from .team.econ import cost
from .integrate import check


def quote(dynamic=False,batch=8,robot=24,life=80,minutes=70.,labor=45.,shear=True):
    # Hold the team's 24-axis assumptions fixed unless explicitly varied.
    rates=replace(cost.FULL,batch=batch,robot=robot,station_units=life,hour=labor,
                  station="dynamic" if dynamic else "dead_weight",calib_min=10 if dynamic else 6.2)
    original=cost.design("n20_capstan_cell",rates)
    starts=original["starts"]
    # Recalculate using the exact purchase quantities. Shared converters
    # use one additional board channel per side transducer.
    cb=original["boards"]
    count=2 if shear else 1
    cells=cost.line(cost.prices()["load_3132"],starts*count,rates)[0]/batch
    existing=next(x["per_hinge"] for x in original["lines"] if x["key"]=="load_3132")
    extra_adc=(cost.line(cost.prices()["ads131m08"],cb*count,rates)[0]-
               cost.line(cost.prices()["ads131m08"],cb,rates)[0])/robot
    amps=8*cb*count
    with (HERE/"prices.csv").open() as f:
        breaks=next(r["usd_breaks"] for r in csv.DictReader(f) if r["key"]=="pre")
    preamp=min(float(b.split(":")[1]) for b in breaks.split() if int(b.split(":")[0])<=amps)
    # The original ten or 6.2 minutes covers one channel. Allocate
    # five minutes for pad work and eight for a second mount and check.
    spent=minutes+rates.calib_min+5+8*shear
    parts=dict(local=original["parts_local"],board=original["board_share"],
          robot=original["robot_share"],integration=original["infra_labor"],
          labor=spent*starts/batch*labor/60.,station=original["station"],
          second_channel=cells-existing+extra_adc,
          shear_mount=3.*starts/batch*shear,
          preamplifiers=amps*(preamp+.50)/robot,
          supply=math.ceil(robot/2)*27.95/robot,
          current_limit_and_measurement=2.50)
    total=sum(parts.values())
    return dict(parts=parts,total=total,team=original["total"],minutes=spent,
                saving_minutes=(total-150)*60*batch/(starts*labor) if labor else None,
                service=original["maintenance_per_year"])


def prices():
    gain=cost.design("n20_capstan_cell",replace(cost.FULL,station="gain",calib_min=5))
    check(gain["station"]==1105/80,"station arithmetic")
    return {"static":quote(),"dynamic":quote(True),"pressure":quote(shear=False),
            "eight_shared":quote(robot=8,life=8),"fleet":quote(batch=80,life=800),
            "shared_parts":quote(labor=0),"gain":gain["station"]}


def personal(n):
    """Conservative single-item prices with all eight board channels fitted."""
    base=cost.diy("n20_capstan_cell",n=n)
    boards=math.ceil(n/8)
    extra=(base["starts"]*(6.+3.)+boards*(4.4135+8*2*(3.84+.50)+8*2.50)
           +math.ceil(n/2)*27.95+cost.DIY_SHIPPING)
    return dict(accepted=n,starts=base["starts"],original=base["cash"],extra=extra,
                checkout=base["cash"]+extra,each=(base["cash"]+extra)/n,
                hours=base["personal_hours"]+base["starts"]*(5+8+6.2-10)/60.)
