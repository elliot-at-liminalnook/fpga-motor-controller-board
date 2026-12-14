"""Build the local searchable order and application review. Never authorize release."""
import argparse
from collections import Counter,defaultdict
from pathlib import Path
import shutil
import tempfile

from part_evidence import (Evidence,ROOT,HERE,BOARD,LIVE,DESIGN,OUT,VERIFIED,MISSING,PARTIAL,PROBLEM,NA,LEVELS,
                          sets,need,grouped,unique,compact,index,read,combine,verify_sha,digest,natural,rows)
from audit_scope import SCOPES,ORDER,position_risk,action,checked
from use_review import reviews
from report_inputs import collect
from inventory import table,write


def sorted_by_ref(items):
    return sorted(items,key=lambda x:natural(x['ref']))


def source_maps(e):
    loc=grouped(e.sources.items,'mpn')
    primary=[]
    for code,refs in sorted(e.by_code.items()):
        p=e.sources.parts[code]
        ranks=[position_risk(e,r) for r in refs]
        scope={k:combine(e.notes[r][k]['status'] for r in refs) for k in SCOPES}
        counts=Counter(a['status'] for r in refs for a in e.notes[r].values())
        actions=sorted({a['next'] for r in refs for a in e.notes[r].values()
                        if a['next'] and a['status'] not in (NA,VERIFIED)})
        matter=combine(scope[k] for k in SCOPES if k not in ('notices','inspection'))
        complete=all(x in (NA,VERIFIED) for x in scope.values())
        nfit=sum(not e.parts[r]['dnp'] for r in refs)
        shared=dict(manufacturer=p['maker'],mpn=code,positions=len(refs),fit=nfit,omit=len(refs)-nfit,
               risk=min(ranks,key=ORDER.index),engineering=matter,complete=complete,
               uses=len({e.parts[r]['function'] for r in refs}),refs=' '.join(refs),
               source_ids=' '.join(r['source_id'] for r in loc[code]),sources=len(loc[code]),
               source_without_bytes=sum(not r['sha256'] for r in loc[code]))
        primary.append(dict(**shared,kind=p['kind'],package=p['package'],order_scope=p['order'],
               manufacturer_limits=p['limits'],dimensions_mm=p['dimensions'],assembly_view=p['polarity'],
               **scope,**{k+' count':counts[k] for k in LEVELS},next_actions=' '.join(actions)))
    return primary


def positions(e):
    r=[]
    for ref,p in sorted(e.board.items(),key=lambda x:natural(x[0])):
        draw=e.drawings.get(ref,{})
        pos=e.placed.get(ref,{})
        app=e.uses.get(ref,{})
        pins=e.pins.get(ref,[])
        feature=ref in e.features
        if feature:
            purpose,exclusion={
                'mount':('Mechanical hole','PCB only. No electrical symbol or orderable component. Confirm separate hardware.'),
                'test':('Test point','Copper feature. Probe access requires review.'),
                'wire':('Wire terminal','Board land only. Wire, connection process and strain relief are separate hardware.')
                }[action(p)]
            status=NA
            risk='feature'
        else:
            purpose,exclusion=app['duty'],('Optional, no placement in the fitted variant and no paste.' if p['dnp'] else '')
            status=combine(a['status'] for k,a in e.notes[ref].items() if k not in ('notices','inspection'))
            risk=position_risk(e,ref)
        r.append(dict(ref=ref,manufacturer=p['maker'],mpn=p['mpn'],action=action(p),
            quantity=0 if feature or p['dnp'] else 1,reason=exclusion,engineering=status,risk=risk,
            use=p['function'],duty=purpose,value=p['value'],footprint=p['footprint'],side=p['side'],
            x_mm=p['x'],y_mm=p['y'],degrees=p['deg'],pick_x_mm=pos.get('PosX'),pick_y_mm=pos.get('PosY'),
            pick_degrees=pos.get('Rot'),zone=draw.get('zone'),drawing_page=draw.get('page'),
            pin1_x_mm=draw.get('pin1_x_mm'),pin1_y_mm=draw.get('pin1_y_mm'),
            pin1_net=draw.get('pin1_net'),symbol_pins=len(pins),opens=sum(q['open'] for q in pins),
            pads=len([q for q in p['pads'] if q['pin']]),physical_features=len(p['pads']),
            no_bom=p['no_bom'],no_place=p['no_place'],board_only=p['board_only']))
    return r


def summarize(e):
    e.uses=reviews(e)
    e.by_code=defaultdict(list)
    e.notes={}
    details=[]
    for r in sorted(e.parts,key=natural):
        e.by_code[e.parts[r]['mpn']].append(r)
        e.notes[r]=checked(e,r)
        details.extend(e.notes[r].values())
    codes=source_maps(e)
    pts=positions(e)
    pins=sorted_by_ref([p for records in e.pins.values() for p in records])
    entries=sorted_by_ref(list(e.uses.values()))
    coverage=[]
    for check,title in SCOPES.items():
        n=Counter(x['status'] for x in details if x['check']==check)
        m=Counter(x[check] for x in codes)
        coverage.append(dict(check=check,scope=title,**{'positions '+k:n[k] for k in LEVELS},
                             **{'codes '+k:m[k] for k in LEVELS}))
    return dict(parts=codes,positions=pts,uses=entries,checks=details,pins=pins,pads=e.pads,
                sources=e.sources.items,coverage=coverage,thermal=sorted_by_ref(list(e.thermal.values())))


def check_output(tables,e):
    """Check the emitted machine-readable records, including each named contact."""
    def keyed(k,s):
        return index(tables[k],s)
    codes=keyed('parts','mpn')
    pos=keyed('positions','ref')
    byref=keyed('uses','ref')
    temp=keyed('thermal','ref')
    sets(e.parts,temp,'Temperature sites')
    for ref,record in temp.items():
        need(record['mpn']==e.parts[ref]['mpn'] and record['use']==e.parts[ref]['function'] and
             record.keys()==e.thermal[ref].keys() and all(('' if v is None else str(v))==
             ('' if record[k] is None else str(record[k])) for k,v in e.thermal[ref].items()),
             'Wrong local temperature '+ref)
    loc=keyed('sources','source_id')
    sets(e.board,pos,'Position table')
    sets(e.parts,byref,'Use table')
    sets(e.sources.parts,codes,'Full order table')
    sets(e.sources.ids.keys(),(r['mpn'] for r in loc.values()),'Source table')
    sets([r['source_id'] for r in e.sources.items],loc,'Source index')
    for src in e.sources.items:
        row=loc[src['source_id']]
        need(all(str(row[k])==str(v) or (v is None and row[k]=='') for k,v in src.items()),
             'Wrong source record '+src['source_id'])
    expected={(r,k) for r in e.parts for k in SCOPES}
    got=unique([(a['ref'],a['check']) for a in tables['checks']],'check')
    sets(expected,got,'Audit table')
    unique([(x['ref'],x['pin']) for x in tables['pins']],'symbol pin')
    key=lambda x:(x['ref'],int(x['ordinal']))
    nominal={key(a):a for a in e.pads}
    actual=unique([key(x) for x in tables['pads']],'pad feature')
    sets(nominal,actual,'Complete pad inventory')
    for row in tables['pads']:
        need(all(str(row[k])==str(v) or (row[k]=='' and v is None) for k,v in nominal[key(row)].items()),
             'Wrong pad dimension, signal or layer '+row['ref'])
    sets(keyed('coverage','check'),SCOPES,'Coverage rows')
    need(sum(int(w['quantity']) for w in pos.values())==e.counts['fitted'],'Fitted count')
    parts_by_ref=grouped(tables['checks'],'ref')
    pin_by_ref=grouped(tables['pins'],'ref')
    shape_by_ref=grouped(tables['pads'],'ref')
    sets(e.pins,pin_by_ref,'Pin list')
    for ref,p in e.board.items():
        u=pos[ref]
        need((u['mpn'],u['action'],u['manufacturer'])==(p['mpn'],action(p),p['maker']),'Wrong part or variant '+ref)
        need(int(u['quantity'])==int(action(p)=='fit'),'Wrong population count '+ref)
        need((u['side'],u['footprint'],u['value'])==(p['side'],p['footprint'],p['value']) and
             (float(u['x_mm']),float(u['y_mm']),float(u['degrees']))==(p['x'],p['y'],p['deg']),
             'Wrong position or footprint '+ref)
        need(len(shape_by_ref[ref])==len(p['pads']),'Missing pad geometry '+ref)
        need(Counter(r['pin'] for r in shape_by_ref[ref])==Counter(r['pin'] for r in p['pads']),'Pad count '+ref)
        for row in shape_by_ref[ref]:
            g=p['pads'][int(row['ordinal'])-1]
            need((g['net'],g['pin'],g['shape'])==(row['net'],row['pin'],row['shape']),'Wrong pad '+ref)
        expected_pins={v['pin']:v for v in e.pins.get(ref,[])}
        sets(expected_pins,[r['pin'] for r in pin_by_ref.get(ref,[])],'Missing pin '+ref)
        for item in pin_by_ref.get(ref,[]):
            for k in ('actual_net','expected_net','status','role','open','pads'):
                v=expected_pins[item['pin']][k]
                need(str(item[k])==('' if v is None else str(v)) or item[k]==v,'Wrong pin field '+ref+' '+k)
        if ref in e.parts:
            need(byref[ref]['mpn']==p['mpn'] and byref[ref]['role']==p['function'] and byref[ref]['next'],
                 'Electrical review absent '+ref)
            for k,v in e.uses[ref].items():
                need(str(byref[ref][k])==str(v) or (v is None and byref[ref][k]==''),
                     'Changed application '+ref+' '+k)
            for a in parts_by_ref[ref]:
                need(a['mpn']==p['mpn'] and a['manufacturer']==p['maker'] and a['use']==p['function']
                     and a['status'] in LEVELS and a['evidence'] and a['risk'] in ORDER,'Incomplete check '+ref)
                need(a==e.notes[ref][a['check']],'Changed comparison '+ref+' '+a['check'])
                if a['status'] not in (VERIFIED,NA):
                    need(a['next'],'Open check without action '+ref)
                sets(e.sources.ids[p['mpn']],a['source_ids'].split(),'References for '+ref)
    for code,g in codes.items():
        rr=g['refs'].split()
        sets(e.by_code[code],rr,'Instances of '+code)
        need(g['manufacturer']==e.sources.parts[code]['maker'] and
             str(g['complete'])==str(all(g[k] in (VERIFIED,NA) for k in SCOPES)),'Incorrect qualification '+code)
        need(int(g['positions'])==len(rr)==len(set(rr)) and
             int(g['fit'])==sum(int(pos[k]['quantity']) for k in rr) and int(g['omit'])+int(g['fit'])==len(rr),
             'Quantity '+code)
        sets(e.sources.ids[code],g['source_ids'].split(),'Document list '+code)
        need(all(k in loc and loc[k]['mpn']==code for k in g['source_ids'].split()),'Detached source '+code)
        for scope in SCOPES:
            vals=[v['status'] for r in rr for v in parts_by_ref[r] if v['check']==scope]
            need(combine(vals)==g[scope],'Mismatched code summary '+code+' '+scope)
    for row in tables['coverage']:
        key=row['check']
        a=Counter(v['status'] for v in tables['checks'] if v['check']==key)
        b=Counter(v[key] for v in codes.values())
        for k in LEVELS:
            need(int(row['positions '+k])==a[k] and int(row['codes '+k])==b[k],'Coverage conflict '+key)
    return True


def overview(e,tables):
    codes=tables['parts']
    qty=lambda status:sum(p['identity']==status for p in codes)
    actions=Counter(a['action'] for a in tables['positions'])
    counts=Counter(a['status'] for a in tables['checks'])
    unique_docs={r['sha256'] for r in tables['sources'] if r['sha256']}
    scope=lambda k:Counter(x[k] for x in codes)
    return dict(board_sha256=e.rev,archive_sha256=e.info['archive_sha256'] if e.info else None,
         release='ENGINEERING HOLD',fabrication_readback=e.fab['status'],order_codes=len(codes),
         identity_verified=qty(VERIFIED),identity_partial=qty(PARTIAL),
         identity_missing=[r['mpn'] for r in codes if r['identity']!=VERIFIED],
         fully_qualified=sum(p['complete'] for p in codes),counts=e.counts,placements=actions,
         socket_currents=e.socket_power,socket_areas=e.sockets,
         component_pins=sum(len(e.pins[k]) for k in e.parts),
         terminal_trials=sum(len(r) for r in e.windows.values())//4,
         terminal_other=sum(len(r) for r in e.skips.values()),
         checks=counts,checks_per_position=len(SCOPES),code_coverage={k:scope(k) for k in SCOPES},
         source_links=len(tables['sources']),retained_source_hashes=len(unique_docs),notices=e.notice_counts,
         web_only=sum(not r['sha256'] for r in tables['sources']),source_commit=e.info['identity']['commit'] if e.info else None,
         risk_positions=Counter(position_risk(e,r) for r in e.parts),opposing_nets=e.contact_risk,lead_positions=e.lead_stats,
         discrepancies=sorted({r['ref'] for r in tables['checks'] if r['status']==PROBLEM},key=natural),
         unverified_service=[r['ref'] for r in tables['uses'] if r['status']==MISSING])

def owner(e,tables,data):
    def comma(names):
        return ', '.join('‘'+r+'’' for r in names) or 'none'
    coverage=['| Check | Verified within scope | Partial | Discrepancy | Unverified | N/A |',
              '|---|---:|---:|---:|---:|---:|']
    for v in tables['coverage']:
        coverage.append('| '+v['scope']+' | '+' | '.join(str(v['positions '+k]) for k in
                [VERIFIED,PARTIAL,PROBLEM,MISSING,NA])+' |')
    extra='\n'.join(f"- **{p['mpn']}** at {p['refs']}. "+e.sources.parts[p['mpn']]['identity_action']
                   for p in tables['parts'] if p['identity']!=VERIFIED)
    fitted=[r for ref,items in e.phase.items() for r in items
            if r['SH']==ref and r['group']=='nominal_contact']
    first=min(float(t['earliest_A']) for t in fitted)
    last=max(float(t['latest_A']) for t in fitted)
    indicators=[float(t['apparent_at_60_A']) for ref,items in e.shunt.items()
                for t in items if ref in e.phase and t['trial']=='reference']
    modes=e.sites['modes']
    fit_peak=max(modes[k]['peak_V'] for k in ['routine','boost'])
    gate_intact,gate_open,gate_finer,grid_change,over_screen,over_rating=e.gate_comparison
    switch,thermistor=(e.thermal[tag] for tag in ('Q301','TH301'))
    trim=e.trim_summary
    allard=data['counts']
    readings=Counter(v['check'] for v in tables['checks'] if v['status']==PROBLEM)
    hot={key:{r for r,t in e.thermal.items() if t[key+'_above_screen']} for key in ('frame','sink')}
    contacts={k for k in e.parts if any(v['contact_agrees']!='True' for v in e.rails.get(k,()))}
    archive=data['archive_sha256'] or 'No ZIP. This is a live design draft.'
    unresolved=' '.join(f"On {row['leg']} a solver retry left the first step at {float(row['first_step_ns']):g} ns "
        f"and the second at {float(row['second_step_ns']):g} ns. This pair cannot establish time-step convergence."
        for row in e.same_steps)
    hdr='The assembly list matches the reviewed ZIP.' if data['archive_sha256'] else 'This draft covers the live board.'
    content=f"""# Keep the dual motor controller on engineering hold

**{hdr} No part has complete qualification.** The circuit can still lose trustworthy current readings or overheat during a sustained hold. Do not purchase, fabricate, distribute, assemble, program or power hardware.

[Search by part, reference, pin signal or risk](index.html) · [Read the full audit](checks.csv) · [See the sources](sources.csv)

- PCB SHA-256 `{e.rev}`
- Manufacturing ZIP SHA-256 `{archive}`
- Independent plot and connectivity readback **{e.fab['status']}**. See [the retained result](fabrication.json). This check addresses the files. Part ratings, cooling and soldering require separate evidence.

## Five hardware questions to resolve first

1. **Can a supply failure reach the electronics before shutdown?** U902 can drive the logic rail through the FPGA's 3.75 V upper limit in a short-circuit study. The six sensor regulators have a separate fault path. All 24 local capacitor cases contain enough charge to cross the current modulator's 6.5 V absolute limit. Check energy containment and independent shutdown for both paths. The crossing study stops at the limit.
2. **Can the robot hold a load without overheating the board?** Sustained current remains unresolved. The [thermal model](thermal.csv) holds both motors at 30 A phase current in 45 °C air at 20 kHz. The board at switch Q301 peaks at {switch['frame_peak_C']:.1f} °C with the frame and {switch['sink_peak_C']:.1f} °C with a separate heatsink. The nearby temperature sensor TH301 averages only {thermistor['sink_mean_C']:.1f} °C at its pads with that heatsink. Check cooling contact and sensor response against the hot spot. Loss of power still requires independent load support.
3. **Can a missing capacitor damage a switch?** In the [matched six-phase test](evidence/site-events.csv), the voltage peaks across all six phases are {gate_intact} V with the gate capacitor fitted and {gate_open} V with it disconnected. Both use +72 A, 60.3 V, fast drive and a 0.25 ns time step. This is a fault study. The intact 50.4 V pulses through ±60 A peak at {fit_peak:.1f} V. Confirm all 36 gate components and how quickly protection can interrupt the current.
4. **Can both FPGA connectors mate reliably?** Both sockets and both mating headers share rigid boards. Hirose recommends splitting one side. The 120 restricted areas under the contacts are clear in the source. Verify the 1.5 mm stack and simultaneous alignment. In [the 28-contact power study](evidence/socket-power.csv), {e.socket_power['equal']['over']} of {e.socket_power['equal']['runs']} equal-contact cases exceed 0.30 A. With a single low-resistance contact, {e.socket_power['low']['over']} of {e.socket_power['low']['runs']} cases cross that level. These counts describe assumed loads and resistance combinations. The actual contact resistance and current split remain unknown. The equal trials above start at 5 mΩ. A separate [low-resistance sweep](evidence/socket-common.csv) predicts ground current above 0.30 A at 2 mΩ because different parts of the board return sit at different voltages. [The threshold study](evidence/socket-limits.json) records {len(e.socket_limits['changed'])} borderline cases that change on a finer mesh. The [series resistor options](evidence/socket-options.csv) are proposals only.

5. **Can we reach 60 A without tripping early or missing a fault?** With a true 60 A, [the modeled joints](evidence/shunt-gain.csv) would give {min(indicators):.2f}–{max(indicators):.2f} A before calibration. The [hot trip estimate](evidence/phase-options.csv) spans {first:.2f}–{last:.2f} A for the reference joints. The result depends on the solder thickness, current path and comparator error. Keep the 300 Ω setting until the protection test includes both current directions and the time to shut off.

**Check temperature shutdown with data flowing.** {e.noise_text} Compare [the signed short trial](evidence/cold-edges.csv) with [the longer trial](evidence/modes.csv). Confirm the direction and timing on the actual input.

**Check reset release before relying on network startup.** The [3.3 V divider trial](evidence/startup-dividers.csv) leaves {e.startup_margin['idle_release_mV']:.2f} mV of static margin at U1501's upper rising threshold during idle. The lower falling threshold leaves {e.startup_margin['running_hold_mV']:.2f} mV in operation. Confirm the actual power ramp, the oscillator, the six Ethernet mode inputs and the [26 pull-down paths](evidence/startup-pulls.csv).

**Treat the current calibration and switching predictions as provisional.** For a 60 °C point withheld from calibration, [the static joint model](evidence/trim-summary.csv) leaves up to {trim['contact','cold']['max_abs60_A']:.3f} A of error at ±60 A after a cold adjustment. Using 20 and 100 °C leaves {trim['contact','endpoints']['max_abs60_A']:.3f} A. Curved drift can leave {trim['curved','endpoints']['max_zero_mA']:.1f} mA at zero. This exercise used simulated reference currents. Hardware shutdown operates independently.

**Check the voltage margin before release.** Reducing the time step to 0.125 ns puts the [six open-capacitor peaks](evidence/site-comparisons.csv) at {gate_finer} V. Of the six phases, {over_screen} exceed the 160 V design screen and {over_rating} exceed the 200 V device rating. Changing the copper grid moved the intact +72 A peaks by up to {grid_change:.2f}%. The open-capacitor study used only the fine grid. These models cannot predict whether a transistor will break down.

The [six-phase pulse list](evidence/site-events.csv) retains {e.sites['events']} completed simulations. Of these, {e.sites['retried_events']} needed another attempt after {e.sites['failed_attempts']} time-step failures. [The comparison](evidence/site-comparisons.csv) flags {len(e.sites['numerical_differences'])} of 72 time-step checks. {unresolved} [Per-component stress](evidence/site-devices.csv) and [driver output limits](evidence/site-drivers.csv) use the tightest scheduled step for each event. A forced-current pulse cannot establish survival while the board shuts off.

## Every listed position has an action

The board has **{len(e.board):,} positions**. The default build fits **{allard['fitted']:,}** components. Omit the optional CAN bus termination R2304 and its solder paste. The remaining board features are {data['placements']['wire']} wire terminals, {data['placements']['test']} test pads and {data['placements']['mount']} mechanical holes. The orderable list excludes all 46. Wiring, the FPGA module, mating connectors, fasteners, cooling and independent support must be specified separately.

The audit covers **{len(tables['parts'])} distinct manufacturer and order-code pairs**, {data['component_pins']:,} component symbol pins, {allard['intentional_open']} deliberate opens and {len(tables['pads']):,} board features including masks, paste and holes. The terminal study models {data['terminal_trials']:,} contacts. Another {data['terminal_other']} use separate size checks for holes, copper pickups, mounting space or a split terminal. The detailed drawings still need process confirmation.

## Check the tape before setting the assembly machine

[TI's packing drawings](evidence/carriers.csv) identify pin 1 for {len(e.reels)} order codes. The [board comparison](evidence/carrier-placements.csv) checks {len(e.tape)} placements. For {sum(q['review_nominal']=='True' for q in e.tape.values())} placements, some nominal pocket dimensions are at or below the package maximum. Confirm the supplied lot and machine orientation. The angles in the table describe the manufacturer's drawing only.

[Passive packaging](evidence/chip-packing.csv) covers {len(e.packing)} codes. The family footnote gives 500 parts per reel for CC1210KKX7R8BB226, but the individual sheet gives 1,000. Confirm the quantity for all 38 sites. Both 178 and 180 mm describe the nominal 7 inch reel class.

[Other carriers](evidence/other-carriers.csv) cover the remaining {len(e.carried)} codes. The Bourns SRR1208-680YL tape length conflicts with its quantity and pitch. Confirm how the 25LC256-I/SN memory is supplied. Check the seated fit of {sum(int(r['locations']) for r in e.carried.values() if r['review_margin']=='True')} parts before setting feeders. [Compare these drawing orientations](evidence/other-orientations.csv) for the switches, brake drivers, diode clamps and bulk capacitors with actual feeder zero.

The [body clearance review](evidence/mold.csv) includes the molding allowance printed on each applicable drawing. The [two gaps beside R1333](evidence/mold-gaps.csv) compare the previous coordinates with this board. A larger estimate covers all directions of placement error. The smaller shape model checks the actual facing ends over yaw, the angle the part can turn on its pads.

**Match the underside of U2402 to the reel.** On the [Ethernet protection chip](evidence/ethernet-lands.csv), the {e.tvs[1]['origin']} stencil covers {float(e.tvs[1]['common_pct']):.3f}% of one TI example and {float(e.tvs[3]['common_pct']):.2f}% of the other. TI shows a center hole only in the second construction. {'See the [unpacked artwork](evidence/plotted-ethernet.csv).' if e.info else 'Archive readback is pending.'}

**Confirm the [minimum-width lead positions](evidence/lead-frames.csv).** The position check covers {e.lead_stats['total']:,} TI terminals. In the 50 µm placement trial, {e.lead_stats['blocked']} of {e.lead_stats['reviewed']} narrow contacts selected for detailed replay can miss paste. For U2401 and U2402, reducing the assumed placement error to 20 µm and stencil shift to 15 µm preserves overlap on these contacts. Confirm the actual capability before accepting this process. See the [specific poses](evidence/lead-worst.csv) and [land tradeoffs](evidence/lead-options.csv). {'The [archive replay](evidence/plotted-leads.csv) overlays leads on the actual exported contours.' if e.info else 'Actual archive overlays are pending.'}

**Review the [neighboring pads](evidence/adjacent-pins.csv) before accepting placement accuracy.** Across {e.contact_risk['named_pads']:,} named component pads, the comparison groups the 14 joined sense pickups with the main contacts and treats both shield clips separately. It includes [all other packages](evidence/adjacent-other.csv) and the unpopulated termination. With broad placement errors, {e.contact_risk['per_trial']['loose']} contact groups need closer review on {len(e.encounters)} parts. [Selected shapes](evidence/adjacent-poses.csv) can overlap both copper and paste on different nets at {len(e.poses)} positions. Search for U2401, U103 or U1910 in the viewer to compare the geometry. A 20 µm placement trial clears the rectangular screen with the assumed stencil and angular errors. Confirm dimensions, seating, process capability and actual solder joints.

The [transistor contact drawing](evidence/switch-foot.svg) shows why the placement check now excludes the recessed tip of each lead. The [3D comparison](evidence/switch-contacts.csv) gives 26.77 mm² of direct print overlap with 51.35 mm² of flat drain metal. Inspect voids and solder flow under the package separately.

[A simulated placement error](evidence/foot-witness.csv) leaves a 2.67 µm gap between J2501 pin 52 and the paste at nominal row spacing. This 5 V contact can still touch copper. A tighter [placement and print example](evidence/foot-window.csv) retains some overlap on all 120 pins. Check actual joint formation separately from [alignment of the two rigid sockets](evidence/rigid-pair.csv).

The [16 jack holes](evidence/jack-holes.csv) match the printed Würth dimensions. The [enclosure check](evidence/jack-panel.csv) shows only 0.075 mm per side at maximum body size and minimum opening. For a 0.25° tilt and 0.05 mm combined lateral shift, the rectangular model needs 16.647 mm nominal width including cutout tolerance. Check the enclosure and obtain pin and shield limits.

The [34 flexible capacitors](evidence/flex-sites.csv) keep metal under both ends in the loose placement trial. The widest permitted bodies can extend beyond a pad edge. The ten smaller parts keep the maker's pad length and width with a larger gap. Inspect the two ends for balanced wetting.

The [12 diode positions](evidence/sod-margins.csv) use the 1.20 mm lands and 1.10 mm stencil openings in the Nexperia drawing. The board opens 1.25 mm of mask. The drawing suggests 1.40 mm by scale. Check registration and nearby holes before changing the mask.

The [package dimensions](evidence/ti-outline.csv) come from {sum(r['read_method']=='PDF text' for rr in e.outlines.values() for r in rr)} dimension fields read directly from TI drawings and {sum(r['read_method']=='manual' for rr in e.outlines.values() for r in rr)} fields checked visually. The legacy LM5013 thermal pad and the alternate U2402 ground construction require separate checks.

## The order code is confirmed within scope for {data['identity_verified']} of {data['order_codes']} entries

{extra or 'No open identity records.'}

[Manufacturer notices](evidence/manufacturer-changes.csv) and two earlier grade and jack reviews cover {data['notices']['parts_with_notices']} exact codes at {data['notices']['positions_with_notices']} positions. The [coverage list](evidence/notice-review.csv) includes every order. The [text search](evidence/revision-scan.csv) cannot rule out errata. Check the delivered lots and later revisions.

The [eight encoder inputs](evidence/input-paths.csv) can report a stationary position after a cable comes loose. In [the software test](evidence/receiver-cases.csv), eight false counts passed a provisional 5° electrical comparison. The FPGA still needs a complete receiver and an independent integrity check.

The [LM5164 underside](evidence/regulator-sites.csv) depends on the assembly site. The opening at U801 matches the MEX example. It would deliver 23.8% more center paste than the ASH example at the same 127 µm thickness. Keep the stencil on hold. Confirm U701 separately.

There are {data['source_links']} document references and {data['retained_source_hashes']} unique retained byte hashes. {data['web_only']} supplementary entries have a saved observation only. A hash of a note cannot authenticate a manufacturer file. Check availability, reel quantity, date code, current revision and change notices before any release.

## The discrepancy counts describe effects at individual parts

- **{readings['fault']} fault discrepancies** include regulator shorts and possible early shutdown of motor phases. Several components can share one failure.
- **{readings['clearance']} mechanical discrepancies** concern simultaneous seating of J2501 and J2502. See the [inner contact distances](evidence/socket-pattern.csv) and [current examples](evidence/socket-maxima.csv).
- **{readings['temperature']} distinct placements exceed a thermal screen.** The frame flags {len(hot['frame'])} and the heatsink flags {len(hot['sink'])}. The frame alone flags {comma(sorted(hot['frame']-hot['sink'],key=natural))}. Compare [peak board temperature by the switches](thermal.csv) with 110 °C and mean land temperatures under the two module sockets with 85 °C. This trial sends all module heat through its power contacts. Actual connector and junction temperatures remain unknown.
- **{readings['model']} placements have model discrepancies.** Assuming ideal metal across a contact changes the voltage by more than 0.5 mV at {len(contacts)} placements. Both contact models meet the steady supply check for the tested loads. The signed temperature pickup study also flags {len(e.noise) if e.noise_conflict else 0} placements on one circuit. These counts can overlap.
- The chassis coupling stress needs an installation requirement at {comma(data['unverified_service'])}. [The shield fill](evidence/shield-layers.csv) covers the full cleaning window on both faces. The nearest ground copper is {e.shield['first']['gap_mm']:.3f} mm away. Resolve the KEMET cleaning and coating recommendation before any mask change. A DC rating does not specify surge performance.

### Coverage by placement

Every row totals {len(e.parts):,} component positions, including the optional placement. The [code counts](coverage.csv) take the least complete applicable result across repeated uses, with discrepancies first. The engineering column excludes physical inspection and the separate manufacturer change review. No average or percentage clears a hold.

{chr(10).join(coverage)}

## How to read the files

- [parts.csv](parts.csv) groups full ordering codes. [positions.csv](positions.csv) includes every placement, including excluded items. The PCB uses positive Y downward and the placement export uses positive Y upward. Angles follow KiCad.
- [uses.csv](uses.csv) links each circuit role and connected signals to the operating and fault examples. [pins.csv](pins.csv) compares each manufacturer role and required connection with the actual schematic. [pads.csv](pads.csv) includes each copper feature, drill, local dimension and coating layer.
- The artwork comparison reads the actual ZIP when supplied. See the [plotted dimensions](evidence/dimensions.json), [copper and stencil](evidence/plotted-pads.csv), [mask contours](evidence/plotted-mask.csv), [socket clearances](evidence/plotted-sockets.csv), [polarity marks and labels](evidence/plotted-legend.csv) and [hole locations](evidence/plotted-holes.csv). The [JST comparison](evidence/headers.csv) uses separate illustrative contact sizes. The 7.3 mm mated height is a reference dimension.
- [thermal.csv](thermal.csv) compares 30 A on both motors in 45 °C air. The frame and heatsink use 2 and 1 °C/W respectively. The combined case uses a stronger 0.25 °C/W heatsink, extra contact strips, twice the contact conductance and airflow over the exposed board. Read the site-specific model limits in the temperature check.
- [checks.csv](checks.csv) contains the scope, finding, risk, evidence and next action. Critical means an immediate power, protection, heat or assembly concern. High means a consequential interface, dependency or custom duty. Review covers other duties. These ranks set review order. None predicts a failure probability.
- **Verified within scope** applies only to the named comparison. **Partial** means a narrower check or an assumption remains. **Discrepancy** describes a limit crossing or disagreement in a named case. **Unverified** identifies absent evidence. **N/A** indicates a stated exclusion.
- [Supporting tables](evidence/) preserve individual voltage pairs, capacitor bias, switching pulses, fault cases, assembly and thermal inputs. [File hashes](manifest.json) tie the results to the inputs. All operating figures here are calculations, simulations, manufacturer specifications or project assumptions. There are no physical measurements.
"""
    if not e.info:
        content='\n'.join(q for q in content.split('\n') if not q.startswith('- The artwork comparison'))
    return content


def viewer(path,tables,e,overview):
    obj=dict(summary=overview,headings=SCOPES,levels=list(LEVELS),shapes=e.shapes,encounters=e.encounters,narrow=e.narrow,
             sources=grouped(tables['sources'],'mpn'),parts={r['mpn']:r for r in tables['parts']},
             positions=index(tables['positions'],'ref'),uses=index(tables['uses'],'ref'),
             contacts=grouped(tables['pins'],'ref'),
             checks={r:{k:[a['status'],a['evidence'],a['next']] for k,a in v.items()} for r,v in e.notes.items()})
    tpl=(HERE/'viewer.html').read_text()
    need(tpl.count('@@REVIEW@@')==1,'Missing viewer data')
    data=compact(obj).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    path.write_text(tpl.replace('@@REVIEW@@',data))


def provenance(e):
    track=sorted([*HERE.glob('*.py'),*HERE.glob('*.json'),HERE/'viewer.html',
                    *[DESIGN/'out/electrical'/n for n in ('connections.csv','parts.csv','netlist.xml',
                       'power-origin.csv','module-pins.csv','scan-order.csv')],
                    DESIGN/'out/fields/rail-budget.csv',DESIGN/'fields/rail_budget.py',
                    DESIGN/'out/physical/placement.csv',DESIGN/'independent/case_fab.py'])
    used={str(k.relative_to(ROOT)):digest(k) for k in track}
    used.update(e.more)
    if e.info:
        path=e.base/'archive-review.json'
        used[str(path.relative_to(ROOT))]=digest(path)
    return used


def supporting(e):
    return sorted(p for p in e.folder.iterdir() if (p.suffix in ('.csv','.json') or p.name=='switch-foot.svg')
                  and p.is_file() and p.name not in ('board.json',))


def rollup(e,archive):
    t=summarize(e)
    check_output(t,e)
    return t,overview(e,t)


def compare_sources(report,original,sources):
    """Do not accept a rehashed, truncated copy of a solver or plot result."""
    need(report['records']=={k:len(v) for k,v in original.items()},'Incorrect table counts')
    evidence={'evidence/'+p.name:digest(p) for p in sources}
    need(len(evidence)==len(sources),'Duplicate supporting filename')
    expected={'summary.json','fabrication.json','SUMMARY.md','index.html',*evidence,
              *(name+'.csv' for name in original)}
    sets(expected,report['files'],'Reconstructed files')
    for key,sha in evidence.items():
        need(report['files'][key]==sha,'Report evidence differs from source '+key)


def readback(folder,archive,*,full=False):
    report=read(folder/'manifest.json')
    need(report['board_sha256']==digest(BOARD),'Wrong board for report')
    need(report['archive_sha256']==(digest(archive) if archive else None),'Wrong ZIP for report')
    need(not folder.is_symlink() and not any(p.is_symlink() for p in folder.rglob('*')),
         'Symbolic link in component review')
    actual={str(p.relative_to(folder)) for p in folder.rglob('*') if p.is_file() and p!=folder/'manifest.json'}
    sets(report['files'],actual,'Output')
    for rel,sha in report['files'].items():
        verify_sha(folder/rel,sha)
    for rel,sha in report['inputs'].items():
        verify_sha(ROOT/rel,sha)
    for name,h in report['evidence'].items():
        verify_sha(LIVE/name,h)
    for i in rows(folder/'sources.csv'):
        if i['path']:
            verify_sha(ROOT/i['path'],i['sha256'])
    if full:
        e=collect(Evidence(archive),archive)
        original,stats=rollup(e,archive)
        compare_sources(report,original,[*supporting(e),*e.plot_paths,*e.noise_paths])
        data={k:rows(folder/(k+'.csv')) for k in original}
        check_output(data,e)
        for k,expected in original.items():
            need(data[k]==[{a:('' if b is None else str(b)) for a,b in r.items()} for r in expected],
                 'Readback changed '+k)
        need(read(folder/'summary.json')==stats,'Summary changed')
        need(report['inputs']==provenance(e),'Missing or stale report input')
        need(report['evidence']=={src.name:digest(src) for src in supporting(e)},'Live evidence set changed')
        need((folder/'SUMMARY.md').read_text()==owner(e,original,stats),'Owner summary changed')
        with tempfile.TemporaryDirectory(dir=OUT) as tmp:
            path=Path(tmp)/'readback.html'
            viewer(path,original,e,stats)
            verify_sha(folder/'index.html',digest(path))
        need(read(folder/'fabrication.json')==e.fab,'Independent archive result changed')
    return read(folder/'summary.json')


def target(archive):
    return OUT/('report-'+(digest(archive)[:12] if archive else 'live'))


def create(archive):
    e=collect(Evidence(archive),archive)
    t,stats=rollup(e,archive)
    end=target(archive)
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        path=Path(tmp)/'audit'
        path.mkdir()
        for name,data in t.items():
            table(path/(name+'.csv'),data)
        write(path/'summary.json',stats)
        write(path/'fabrication.json',e.fab)
        (path/'SUMMARY.md').write_text(owner(e,t,stats))
        viewer(path/'index.html',t,e,stats)
        (path/'evidence').mkdir()
        evidence={}
        for src in supporting(e):
            dst=path/'evidence'/src.name
            shutil.copyfile(src,dst)
            evidence[src.name]=digest(dst)
            verify_sha(src,evidence[src.name])
        for src in [*e.plot_paths,*e.noise_paths]:
            dst=path/'evidence'/src.name
            need(not dst.exists(),'Duplicate evidence table')
            shutil.copyfile(src,dst)
            verify_sha(dst,digest(src))
        inputs=provenance(e)
        files={str(k.relative_to(path)):digest(k) for k in sorted(path.rglob('*')) if k.is_file()}
        write(path/'manifest.json',dict(board_sha256=e.rev,archive_sha256=stats['archive_sha256'],
             records={k:len(v) for k,v in t.items()},files=files,evidence=evidence,inputs=inputs))
        readback(path,archive,full=True)
        if end.exists():
            need((end/'manifest.json').is_file() and not end.is_symlink(),'Do not replace an unidentified directory')
            old=Path(tmp)/'old'
            end.rename(old)
            try:
                path.rename(end)
            except BaseException:
                old.rename(end)
                raise
        else:
            path.rename(end)
        return stats


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sel=parser.add_mutually_exclusive_group(required=True)
    sel.add_argument('--archive',type=Path,help='the exact local ZIP after package readback and the fab comparison')
    sel.add_argument('--live',action='store_true',help='draft only, explicitly excludes archive checks')
    parser.add_argument('--verify',action='store_true',help='recheck all existing outputs without rebuilding')
    opt=parser.parse_args()
    archive=opt.archive.resolve(strict=True) if opt.archive else None
    path=target(archive)
    stats=readback(path,archive,full=True) if opt.verify else create(archive)
    print('Engineering hold.',stats['order_codes'],'codes,',stats['counts']['orderable'],'component positions,',
          stats['component_pins'],'symbol pins,',stats['fully_qualified'],'fully qualified.')
    print('Identity partial',stats['identity_missing'],'Independent archive',stats['fabrication_readback'])
    print('Search',path/'index.html')
    if archive and stats['fabrication_readback']!='pass':
        raise SystemExit('Report requires a current passing independent archive comparison. See fabrication.json.')


if __name__=='__main__':
    main()
