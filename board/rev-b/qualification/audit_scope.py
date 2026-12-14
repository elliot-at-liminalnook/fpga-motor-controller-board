"""Per-position decisions. Keep observations and unmet requirements visible."""
from collections import Counter
from part_evidence import (need,sets,combine,number,LEVELS,
                           PARTIAL,PROBLEM,VERIFIED,MISSING,NA)
from report_inputs import action


# Use plain labels for the searchable report and stable IDs in CSV.
SCOPES={
 'identity':'Manufacturer and complete order code',
 'packing':'Supply format, tape and pocket size',
 'value':'Package, value and component tolerance',
 'pins':'Every symbol pin, function, net and open connection',
 'polarity':'Assembly side, pin 1 and electrical orientation',
 'dimensions':'Nominal body and land drawing',
 'holes':'Drill size and insertion',
 'mask':'Copper and mask pattern',
 'paste':'Paste drawing and process',
 'placement':'Placement, rotation and variant in source and ZIP',
 'contact':'Terminal contact with placement error',
 'clearance':'Body and neighboring parts',
 'supply':'Steady supply pin voltage',
 'service':'Installed electrical duty',
 'fault':'Fault or overload behavior',
 'temperature':'Heating and temperature limits',
 'model':'Supporting evidence for simulation',
 'notices':'Manufacturer changes and errata',
 'inspection':'Physical confirmation'}
ORDER=('critical','high','review')


def position_risk(e,ref):
    p=e.parts[ref]
    code=p['mpn']
    if (ref in e.gates or ref in e.phase or ref in ('U902','U901','U2401','U2402','J2501','J2502','C911',
                               'C2412','R1002','R1003','L902') or ref.startswith('Q')
            or ref in e.floating or ref in e.bank or code in ('BAT54H,115','BAV21WS-E3-08','ERJ-P08J2R0V',
                      'CSS2H-2512R-L500F','UCC21750DWR','B57330V2103F260')):
        return 'critical'
    if (ref in e.sw or ref.startswith(('U','J','Y','D','L')) or
        p['function'].split('.')[0] in ('PROOF','LIMIT','D1','D2','PERMITA','PERMITB','HOLD','T','IN') or
        e.sources.parts[code]['identity']!=VERIFIED or e.lands[ref].get('result')==PARTIAL):
        return 'high'
    return 'review'


def screen(e,ref):
    p=e.parts[ref]
    if ref=='J2401':
        return NA,'Use through-hole soldering. No stencil openings.','Specify selective soldering, fill and inspection.'
    if p['dnp']:
        return NA,'Unpopulated. Excludes paste in this variant.','Recheck termination and printing if populated.'
    s=e.stencil[ref]
    example=e.lands[ref].get('example_stencil_um')
    text=(f"{s['openings']} openings cover {number(s['area_mm2'])} mm². Geometric release warnings "
          f"at 100 and 125 µm foil thickness are {s['at_risk_100um']} and {s['at_risk_125um']}.")
    if example:
        text+=f' TI drawing example {example} µm.'
    if ref=='U2402':
        a,b=e.tvs[1::2]
        text+=(f" The {a['origin']} ground print covers {float(a['common_pct']):.3f}% of the DQA0010A "
               f"and {float(b['common_pct']):.2f}% of the DQA0010B illustrated openings. "
               "See TI SLVSBO7O pp. 29–33.")
        return PARTIAL,text,'Determine the underside in the actual reel. Review the ground stencil for that construction.'
    if ref in e.centers:
        old=e.deposits[ref,'4206322-6/L',127]
        thin=e.deposits[ref,'4214849/B',100]
        new=e.deposits[ref,'4214849/B',125]
        text+=(f" At 125 µm the center opening gives {new['board_mm3']:.3f} mm³ of ideal paste and matches 4214849/B. "
               f"At 100 µm the same opening gives {-thin['vs_example_pct']:.2f}% less than that drawing specifies. "
               f"At 127 µm it gives {old['vs_example_pct']:.2f}% more than the earlier 4208951-6/D example. "
               "The order code does not resolve which underside applies.")
        return PARTIAL,text,'Confirm the supplied exposed pad and lead frame. Check solder volume, voids and heat flow.'
    if ref in e.bank:
        text+=' The TDK 200 µm recommendation conflicts with fine features on this board.'
    if ref in ('J2501','J2502'):
        text+=' Confirm the Hirose solder volume and board bow under the module.'
    if ref in e.printing['sites_too_close']:
        text+=' Insufficient clearance in an example stepped-stencil process.'
    if p['mpn']=='IPT067N20NM6ATMA1':
        text+=' Check 42 round deposits on each power tab and eight lead openings against the Infineon drawing.'
    return PARTIAL,text,'Agree a stencil thickness, paste volume and reflow process. Verify transfer and inspect solder.'


def contact(e,ref):
    cases=e.windows.get(ref,[])
    notes=[]
    risky=[]
    for t in ('center','tight','study','loose'):
        m=[v for v in cases if v['trial']==t]
        if not m:
            continue
        opens=[float(q['stencil_mm2']) for q in m if q['stencil_mm2']]
        low=min(float(q['area_mm2']) for q in m)
        if low<=0 or (opens and min(opens)<=0):
            risky.append(t)
        notes.append(f'{t} {number(low)} / '+(number(min(opens)) if opens else 'no paste'))
    if notes:
        notes=['Minimum copper / paste overlap in mm². '+', '.join(notes)+'.']
    if risky:
        notes+=['A zero lower bound is inconclusive. Inspect actual alignment and solder coverage.']
    gaps=e.skips.get(ref,[])
    notes+=list(dict.fromkeys(r['finding'] for r in gaps))
    todo=list(dict.fromkeys(r['action'] for r in gaps))
    if ref in e.headers:
        for typ in ('illustrative','half'):
            probes=[r for r in e.headers[ref] if r['case']==typ and r['trial']=='loose']
            m=min(probes,key=lambda q:float(q['printed_mm2']))
            label='Illustrated contact strip' if typ=='illustrative' else 'Half width and depth'
            notes.append(f"{label} in the loose comparison gives at least {float(m['printed_mm2']):.4f} mm² "
                         f"over copper, mask and paste at {m['pin']}.")
        notes.append("The second comparison resolves rotation by direction. The dashed contacts in the drawing "
                     "supply examples only. The mated height is a 7.3 mm reference.")
    if ref in e.footprints:
        row=e.footprints[ref][-1]
        notes.append(f"The Infineon solid shows a recess in all eight leads. The revised check omits the first "
                     f"0.33 mm. At nominal placement {float(row['projected_mm2']):.3f} mm² of paste lies "
                     f"directly under the {float(row['floor_mm2']):.3f} mm² flat drain area. "
                     f"The least covered opening projects {float(row['worst_hole_share']):.1%} of its "
                     f"area on the lowest face. This excludes any reflow or higher ledges.")
        todo+=['Inspect fillets, drain voids, local temperature and the placement datum.']
    if ref in e.sockets:
        group=[v for v in e.seat.windows if v['ref']==ref and v['trial']=='adjusted']
        notes.append(f"Under the adjusted process, each contact keeps at least "
                     f"{min(v['paste_min_mm2'] for v in group):.5f} mm² of projected contact "
                     "on copper and print. Assumes at most 50 µm local lead offset and 50 µm loss at the bevel.")
        if ref=='J2501':
            witness,=[r for r in e.seat.miss if r['trial']=='study' and r['pin']==52
                      and r['span_mm']==3.38 and r['bevel_mm']==0.]
            notes.append(f"Pin 52 can miss the paste by {1000*witness['gap_mm']:.2f} µm in the study case "
                         "while still touching the 5 V copper. Check solder after reflow.")
        todo+=['Confirm true position, wetting and feeder alignment on all power and signal pins.']
    if cases:
        todo+=['Check lead spread, fillet, true position and actual placement tolerance.']
    need(notes and todo,'No contact validation '+ref)
    return PARTIAL,' '.join(notes),' '.join(todo)


def voltage(e,ref):
    probes=e.rails.get(ref,[])
    if probes:
        ranges=sorted(set(f"{r['rail']} {r['operating_min_V']}–{r['operating_max_V']} V. "
              f"Absolute upper {r['absolute_max_V']+' V' if r['absolute_max_V'] else 'unconfirmed'}. "
              f"{r['source']}. {r['note']}".strip() for r in probes))
        inside=all(r['normal_inside']=='True' and float(r['contact_margin_mV'])>=0 and
                   float(r['screen_min_V'])<=float(r['normal_min_V'])<=float(r['normal_max_V'])
                   <=float(r['operating_max_V']) for r in probes)
        return (VERIFIED if inside else PROBLEM,' '.join(ranges)+' '+e.uses[ref]['supplies'],
                'Check startup, filtered nodes, alarms and powered-off inputs separately.')
    q=e.parts[ref]
    if q['mpn']=='TLV76050DBZR':
        return PARTIAL,'Input 13.66–14.74 V in the charge cases. Compare 5 V output with sensor limits.', \
               'Check dropout, startup, supply noise and input-to-output short.'
    if q['mpn']=='LM4050AEM3-2.5/NOPB':
        return PARTIAL,'The shunt reference needs enough current to hold 2.5 V. Refer to the brake and limit checks.', \
               'Verify startup and bias current at both ends of the tolerance range.'
    if ref.startswith('U') and not q['mpn'].startswith(('ESD','TPD')):
        return MISSING,'The directly connected supply study did not cover this part.','Check local supply pins and operating limits.'
    return NA,'No independent supply pin pair in the DC probe study. See the installed duty and terminal voltages.',''


def bulk(e,ref):
    full=e.bank[ref]
    r=max(full,key=lambda x:float(x['rms_A']))
    m=max(e.moving[ref],key=lambda x:float(x['rms_A']))
    q=next(x for x in full if x['label']=='base' and float(x['regen_A'])==30)
    worst=max(e.spectrum[ref],key=lambda x:float(x['ac_A']))
    any_outlier=max(e.mix[ref],key=lambda q:float(q['ac_A']))
    return (f"Full bank, 30 A returning to the link in the base trial, {number(q['rms_A'])} A effective. "
            f"Highest of {len(full)} steady comparisons {number(r['rms_A'])} A in {r['label']} at "
            f"{number(r['regen_A'])} A. Moving trials reach {number(m['rms_A'])} A over the study window. "
            f"Including the aging comparisons, the highest AC component is {number(worst['ac_A'])} A "
            f"in {worst['label']}. Its strongest frequency is {float(worst['dominant_Hz'])/1000:.3g} kHz. "
            f"{float(worst['below10k_share']):.1%} of the mean square AC current is below 10 kHz. "
            f"Moving the exceptional part through all 16 locations gives up to {number(any_outlier['ac_A'])} A "
            f"on this part when {any_outlier['changed_ref']} differs from its neighbors. "
            'The 3.2 A data point applies at 100 kHz and 125 °C. The spectrum and duty here differ.')


def local_use(e,ref):
    typ=e.floating[ref]
    u=[float(r['set_V']) for r in e.iso]
    q=min(float(r['excess_uC']) for r in e.charge)
    t=[float(r['limit_ns']) for r in e.short]
    if typ in ('REG','MOD','OC','LIM','CRIN','CROUT','CMA','COA'):
        return (f'Short across the 5 V regulator. The input capacitor has at least {q:.3g} µC more charge '
             f'than required to reach 6.5 V in the evaluated cases. Crossing times {min(t):.3g} to {max(t):.3g} ns '
             'under assumed impedance. The 6.5 V limit applies to the modulator. Do not assume the companion comparator trips.')
    return (f'Floating bias set point {min(u):.5g} to {max(u):.5g} V in temperature and component corners. '
            'The driver uses a 13 V lower comparison. Verify the converter setting near 15 V.')


def contact_gain(e,ref):
    rows=e.shunt[ref]
    base=[r for r in rows if r['trial']=='reference']
    shift=[float(r['apparent_at_60_A']) for r in base]
    initial=[float(r['residual_60_A']) for r in base]
    damaged=max(float(r['apparent_at_60_A']) for r in rows if r['trial'].startswith('lost_'))
    return (f"With an ideal 500 µΩ conversion, the modeled contacts at 60 A would indicate {min(shift):.3f} to {max(shift):.3f} A. "
            f"A simulated cold gain correction leaves {min(initial):+.3f} to {max(initial):+.3f} A error. "
            f"Losing half the joint can give {damaged:.3f} A in the worst trial. "
            "The 0.10 mm joint and ideal terminal metal are assumptions. Digital correction cannot move the analog trip.")


def phase_window(e,ref):
    cases=e.phase[ref]
    normal=[r for r in cases if r['group']=='nominal_contact']
    early=min(float(q['earliest_A']) for q in normal)
    late=max(float(q['latest_A']) for q in normal)
    pair,=[v for v in e.reference_window if v['assembly']=='reference' and v['direction']=='both']
    return (f"With {normal[0]['REF']} at 300 Ω, {normal[0]['OC']} could trip at {early:.2f} to {late:.2f} A "
            f"across both directions in the assumed hot assembly. Compare the 60 A phase peak and 72 A switching study. "
            f"Keeping all trips above 60 A requires over {pair['minimum_ohm']:.2f} Ω, while keeping them within the 72 A "
            f"study requires at most {pair['maximum_ohm']:.2f} Ω. This static estimate applies the comparator error at "
            "20 and 250 mV to 30 mV. Actual fault current can rise further.")


def support(e,ref):
    q=e.parts[ref]
    evidence=[]
    if ref in e.bias:
        t=e.bias[ref]
        evidence.append(f"Maker bias trace supports {number(t['model_uF'])} µF near {t['reference_V']} V. "
                        'It does not bound aging, production or temperature.')
    if ref in e.floating:
        evidence.append(local_use(e,ref))
    if ref in e.bank:
        evidence.append(bulk(e,ref))
    if ref in e.shunt:
        evidence.append(contact_gain(e,ref))
    if ref in e.phase:
        evidence.append(phase_window(e,ref))
    if ref in e.trim:
        evidence.append(e.trim[ref])
    if ref in e.sw:
        evidence.append('Finite switching pulses link to this reference. Values outside the samples are unknown.')
    if ref in e.rails:
        evidence.append('Supply comparisons use 38 static cases and the listed contact pairs. Loads are assumed.')
    if ref in e.passive:
        v=e.passive[ref]
        evidence.append(f"Nominal value {v['expected_SI']} SI, tolerance {v['tolerance']}, "
                       f"{v['grade']}. Circuit assumption {v['model']}.")
    if ref in e.gates:
        evidence.append(e.gates[ref]['scope'])
    if ref in e.noise:
        evidence.append(e.noise[ref])
    if not evidence:
        evidence.append('The engineering review uses the listed datasheet parameters. No calibrated component model is available for this duty.')
    comparison=[r for r in e.rails.get(ref,[]) if r['contact_agrees']!='True']
    if comparison:
        worst=max(float(r['contact_max_delta_mV']) for r in comparison)
        evidence.append(f"The alternative model with ideal metal across the contact differs by up to {worst:.3f} mV, "
                        "above the 0.5 mV comparison band. Both models meet the steady voltage screen.")
        return PROBLEM,' '.join(evidence),'Compare the actual package and contact drops. '+e.uses[ref]['next']
    if ref in e.noise and e.noise_conflict:
        return PROBLEM,' '.join(evidence),'Check the AU data edge, temperature input and latch response. '+e.uses[ref]['next']
    return PARTIAL,' '.join(evidence),e.uses[ref]['next']


def heat(e,ref):
    role=e.floating.get(ref)
    from thermal_review import text
    state,conditions=text(e.thermal[ref])
    statements=[conditions]
    if ref in e.shunt:
        joints=e.shunt[ref]
        typical=max(float(v['joint_60_mW']) for v in joints if v['trial']=='reference')
        extreme=max(float(v['joint_60_mW']) for v in joints)
        statements.append(f"The two solder joints add up to {typical:.1f} mW in the reference trial at 60 A. "
                          f"The highest joint loss across all cases is {extreme:.1f} mW. The resistor itself adds 1.8 W.")
    if role in ('REG','BIAS','LIM'):
        key={'REG':'linear_475_W','BIAS':'conversion_W','LIM':'series_W'}[role]
        losses=[float(x[key]) for x in e.iso]
        statements.append(f'Isolated supply scenarios give {min(losses):.4g}–{max(losses):.4g} W.')
    if ref in e.passive and e.passive[ref]['limit100_W']:
        statements.append(e.uses[ref]['operating'])
    if ref in e.sw and e.sw[ref]['all_repeat_W']:
        statements.append('Wider pulse study gives '+number(e.sw[ref]['all_repeat_W'])+' W at the assumed repetition.')
    if ref in e.centers:
        site=e.centers[ref]
        statements.append(f"No holes cross the center opening. {site['ground_vias_8x8']} nearby ground vias in 8 × 8 mm, "
                          f"closest drill edge {float(site['nearest_ground_drill_mm']):.3f} mm from the center mask window. "
                          "Both TI examples route heat through the pad. Validate this different thermal path.")
    if ref in e.bank:
        statements.append(bulk(e,ref))
        count=sum(v['ac_above_100k_point']=='True' for v in e.mix[ref])
        if count:
            statements.append(f'{count} of 128 position comparisons exceed the numerical 100 kHz reference. '
                              'Check frequency-dependent heating and replacement of a single part in an aged bank.')
    return state,' '.join(statements),'Check the local hot spot, cooling path, mounting, duty cycle and temperature derating.'


def carrier(e,ref):
    order=e.parts[ref]['mpn']
    task='Check the actual lot, quantity, storage conditions and feeder setup with the assembler.'
    if order in e.packing:
        a=e.packing[order]
        desc=f"Individual sheet. Termination {a['termination']}. Reel {a['reel_mm']} mm."
        if a['quantity']:
            desc+=f" {int(a['quantity']):,} per reel, {a['tape'].lower()} tape."
        if a['msl']:
            desc+=f" Moisture sensitivity level {a['msl']}."
        if a['shelf_weeks']:
            desc+=f" Shelf life {a['shelf_weeks']} weeks."
        desc+=(f" Family book p. {a['packing_page']}, {a['packing_table']}. {int(a['family_quantity']):,} "
               f"per reel on {a['family_tape'].lower()} tape.")
        if float(a['nominal_difference_mm']):
            desc+=f" Family reel {a['family_reel_mm']} mm. Both labels describe the nominal 7 inch class."
        conflict=bool(a['quantity'] and int(a['quantity'])!=int(a['family_quantity']))
        need(str(conflict)==a['quantity_conflict'],'Inconsistent reel count comparison '+ref)
        if conflict:
            return PROBLEM,desc,'Resolve the two counts for the exact suffix before quoting or scheduling reels. '+task
        return PARTIAL,desc,task
    if order in e.reels:
        records=e.reels[order]
        variants=sorted({f"{r['per_reel']} per {float(r['diameter_mm']):g} mm reel, "
                         f"{float(r['W_mm']):g} mm tape, {float(r['P1_mm']):g} mm pitch" for r in records})
        desc='TI packing options. '+' or '.join(variants)+'.'
        t=e.tape[ref]
        if t['review_nominal']=='True':
            desc+=' Nominal pocket at or below a package limit. See the orientation check for the dimensions.'
            task='Request the carrier section and actual seated dimensions. '+task
        return PARTIAL,desc,task
    r=e.carried[order]
    if r['kind']=='unconfirmed':
        return MISSING,r['note'],task
    desc=f"{r['units']} per {r['kind']}."
    for k,what in [('tape_mm','tape width'),('pitch_mm','pitch')]:
        if r[k]:
            desc+=f" {r[k]} mm {what}."
    desc+=' '+r['note']
    for dimension,label in [('short','Short side'),('long','Long side'),('depth','Depth')]:
        base=r[dimension+'_nominal_spare_mm']
        limit=r[dimension+'_adverse_spare_mm']
        if base:
            desc+=f" {label} spare at maximum package {float(base):+.3f} mm nominal"
            desc+=f", {float(limit):+.3f} mm with pocket tolerance." if limit else '.'
    if r['review_margin']=='True':
        desc+=' Check the seated section. A nonpositive estimate alone cannot establish interference.'
        task='Compare the package and pocket at the same height with the supplier. '+task
    return PROBLEM if r['length_conflict']=='True' else PARTIAL,desc,task


def checked(e,ref):
    p=e.parts[ref]
    order=p['mpn']
    v=e.sources.parts[order]
    role=e.uses[ref]
    pin=e.pins[ref]
    lands=e.lands[ref]
    body=e.bodies[ref]
    one,=[q for q in pin if q['pin']=='1']
    key=action(p)
    data={}
    def add(k,status,finding,next_step=''):
        need(k not in data and status in LEVELS and finding and
             (status in (NA,VERIFIED) or next_step),'Unexplained status '+ref+' '+k)
        data[k]=dict(ref=ref,manufacturer=p['maker'],mpn=order,use=p['function'],risk=position_risk(e,ref),
                     check=k,scope=SCOPES[k],status=status,evidence=finding,next=next_step,
                     source_ids=' '.join(e.sources.ids[order]))
    description=v['order'] or v['package']
    if order=='CC0603JRNPO9BN131':
        description+=' Order-specific terminal length 0.20–0.50 mm lies inside the 0.20–0.60 mm family envelope.'
    if order=='BAT54H,115':
        description+=' 13 December 2026 declaration. Tin post-plating, moisture sensitivity level 1, AG mark. No raw declaration file.'
    add('identity',v['identity'],description,v['identity_action'])
    add('packing',*carrier(e,ref))
    value=e.passive.get(ref)
    quality=value['configuration'] if value else VERIFIED
    add('value',quality,f"{p['value']}. {v['package']}. "+v['limits'],
        'Check exact value, component grade and tolerances in the purchasing specification.')
    add('pins',combine([t['status'] for t in pin]),f"{len(pin)} symbol pins and {sum(t['pads'] for t in pin)} pad contacts. "
        f"{sum(t['open'] for t in pin)} deliberate opens. The pin register compares required and actual nets.",
        'Investigate every unmatched function, net and exposed pad.')
    orientation=('Pin 1 at '+one['centers_mm']+' mm, '+one['role']+'. '+
           f"{p['side']} side, board rotation {p['deg']:g}°. "+v['polarity'])
    polarity=[t['status'] for t in pin]
    task='Confirm feeder zero angle, pin 1 indication, body marking and package view at first article.'
    for graphic in e.legend.get(ref,[]):
        if graphic['kind']=='orientation':
            orientation+=f" Top legend {graphic['mark']} at the pin 1 end or corner in the unpacked artwork."
        else:
            orientation+=f" Top legend shows {graphic['mark']} at {graphic['x_mm']}, {graphic['y_mm']} mm."
    if ref in e.stripe:
        stripe=e.stripe[ref]
        orientation+=(f" TDK p. 10. Expect the negative band on the {stripe['negative_mark']} toward pad 2. "
                      f"Voltage code K for 80 V. Rotate the tape view {stripe['drawing_ccw_deg']}° counterclockwise "
                      "with holes above and feed to the right. Verify feeder zero independently.")
        task='Check the K voltage code, negative band and actual soldered support tabs on the vibration version.'
        polarity.append(PARTIAL)
    if order=='BAT54H,115':
        orientation+=' Nexperia 115, 3,000 devices on 8 mm tape, 180 mm reel. The cathode band faces the Q1 and Q2 side of the pocket.'
        polarity.append(PARTIAL)
        task='Check the AG marking, band, actual feeder rotation and pin 1 against the board.'
    if ref in e.directions:
        d=e.directions[ref]
        orientation+=(f" {d['first']}. From the packing view with holes above and feed to the right, rotate "
                      f"{d['tape_to_board_ccw_deg']}° counterclockwise. {d['warning']}")
        polarity.append(PARTIAL)
    tape=e.tape.get(ref)
    if tape:
        polarity.append(PARTIAL)
        source=(f"Data sheet tape pages {tape['sheet_pages']} match {tape['sheet_matches']} options."
                if tape['sheet_pages'] else 'No matching data sheet tape row. Use the exact carrier drawing.')
        orientation+=(f" TI shows pin 1 in {tape['pin1']} for {tape['options']} tape options. {source} "
                      f"Rotate the drawing {tape['drawing_ccw_deg']}° counterclockwise to the board, holes above "
                      "and feed to the right. Machine zero is unknown.")
        if tape['review_nominal']=='True':
            orientation+=(f" Nominal pocket minus maximum device, in mm. Width {tape['min_spare_a_mm']}, "
                          f"length {tape['min_spare_b_mm']}, depth {tape['min_spare_k_mm']}. "
                          "Minima across options. Confirm the actual carrier.")
            task='Check the delivered lot, pocket dimensions and pickup orientation with the assembler. '+task
    for ident in ('20240203000.0','20230518001.0','20181205001.0'):
        item=e.sources.changes[ident]
        if order in item['orders']:
            orientation+=' '+item['fact']
    add('polarity',combine(polarity),orientation,task)
    bad=any(lands.get(k) for k in ['problems','land_error','geometry_error'])
    extra=(' The land pitch differs from the maker example by '+str(lands['pitch_exception_mm'])+' mm.'
           if float(lands.get('pitch_exception_mm') or 0.) else '')
    if ref in e.centers:
        extra+=(' DDA0008B exposed pad 2.11–2.71 × 2.80–3.40 mm. Older R-PDSO-G8 view gives '
                '1.65–2.40 × 2.65–3.10 mm after rotation. Resolve the supplied lead frame.')
    if order=='LM5164DDAR':
        extra+=' TI notice 20240409000.1 links the smaller thermal pad to assembly origin ASH and the larger one to MEX.'
    if ref in e.flex:
        g=e.flex[ref]
        extra+=(f" The board has a {float(g['gap_mm']):.2f} mm pad gap. KEMET C1012 p4 specifies at least "
                f"{float(g['body_S_mm']):.2f} mm between terminations. Under the loose placement trial a corner could "
                f"extend {-float(g['side_margin_mm']):.3f} mm over the side of the pad. The nearest band remains "
                f"{float(g['opposite_print_mm']):.3f} mm from the opposite print in that model.")
    if order=='CC0603JRNPO9BN131':
        extra+=(' The exact Yageo drawing gives the end contact length as 0.20–0.50 mm. The NP0 family '
                'allows 0.20–0.60 mm. Both use the same minimum for this check.')
    if order in e.outlines:
        example=e.outlines[order][0]
        extra+=(f" Compared {len(e.outlines[order])} dimension fields against drawing {example['drawing']}, "
                f"PDF p. {example['pdf_page']} ({example['read_method']}).")
    if ref=='U2402':
        a,b=e.tvs[::2]
        extra+=(f" Ground metal visible through the mask overlaps {float(a['common_pct']):.2f}% of p. 29 and "
                f"{float(b['common_pct']):.2f}% of p. 32. The latter shows a 0.40 mm center and 0.30 mm wings. "
                f"The board has a covered {float(a['bridge_mm']):.3f} mm bridge without a center drill.")
    if ref=='U2401':
        extra+=(" The two extension lines on TI p. 96 point to the body edge and inner edge at pin 6. "
                f"The illustrated metal depth is {e.leader['metal_depth_mm']:.3f} mm. The 0.05 mm inset is a reference.")
    if ref in e.footprints:
        extra+=(' The device drawing gives H1 6.55–6.75 mm. The package outline extends to 6.95 mm. '
                'The contact study uses the shorter shared limit for its inner area. Confirm the supplied lead frame.')
    if ref in e.sockets:
        extra+=(' EDC3-311352-00 rev 6 gives 1.45 ±0.20 mm before mating. The January 2025 '
                'catalog gives 1.45 ±0.15 mm. Check which drawing governs the delivered lot.')
    add('dimensions',PROBLEM if bad else PARTIAL if ref in e.centers or ref in e.sockets or ref in e.footprints or ref in ('U2402','U2401') else lands.get('result',VERIFIED),
        f"Board footprint {p['footprint']}. "+body['note']+extra,
        'Confirm whether the supplied order uses DQA0010A or DQA0010B and compare the respective ground features.' if ref=='U2402' else
        'Confirm the minimum solderable corner and lateral tolerance.' if ref=='U2401' else
        'Confirm the exact tab, mold flash and lead geometry.' if ref in e.footprints else
        'Confirm height against the controlled lot drawing.' if ref in e.sockets else
        'Confirm the solder drawing for the exact lot.' if ref in e.centers else
        'Compare the side overhang and end plating with first solder samples.' if ref in e.flex else
        'Check first assemblies against the order drawing.')
    holes=[v for v in p['pads'] if any(v['drill'])]
    if holes:
        sizes=Counter(v['drill'][0] for v in holes)
        need(ref=='J2401' and len(holes)==len(e.bores),'Unknown hole set')
        section={z['group']:z['max_section_at100_mm'] for z in e.bores}
        q,=[v for v in e.cutout if (v['yaw_deg'],v['offset_mm'],v['cutout_mm'])==(.25,.05,16.6)]
        add('holes',PARTIAL,'Hole count by nominal finished diameter in mm. '+', '.join(f'{n} × {k:g}' for k,n in sorted(sizes.items()))+
            f". Printed dimensions agree. At the smallest holes with 0.10 mm offset the largest centered circular sections "
            f"around each pin are {section['signal']:.2f} mm for the data pins and {section['LED']:.2f} mm for LEDs. "
            f"Actual diagonals unknown. At 0.25° yaw and a combined 0.05 mm lateral error a {q['required_width_mm']:.3f} mm "
            "nominal cutout would just contain the maximum rectangular nose with ±0.10 mm opening tolerance.",
            'Confirm finished tolerances, maximum pin diagonals, insertion and plating allowance.')
    else:
        add('holes',NA,'Surface mount. No drilled component pins. See the board solder study for nearby vias.')
    art=e.art.get(ref)
    comparison=(f" ZIP readback matched {art['pads']} front pads, {art['paste']} stencil apertures "
                f"and {art['openings']} mask openings on both faces. Nearest mask web {art['nearest_mm']:.3f} mm. "
                f"Maximum outline difference {art['worst_um']:.3f} µm including corner rounding."
                if art else ' No manufacturing ZIP comparison in this draft.')
    mask_status=PROBLEM if lands.get('mask_error') else VERIFIED
    if ref in e.sod:
        window=[v for v in e.sod[ref] if v['actual']=='True']
        nominal=[v for v in e.sod[ref] if v['trial_mm']=='0.1']
        margin=min(float(q['via_or_hole_mm']) for q in nominal)
        web=min(float(q['web_mm']) for q in nominal)
        comparison+=(f" Nexperia figure 2 gives 1.20 mm copper and 1.10 mm paste. The artwork matches both. "
                     f"The drawing suggests a {e.sod_drawing['resist_mm']:.3f} mm opening without a printed dimension. "
                     f"The board uses {float(window[0]['opening_mm']):.2f} mm. With a 1.40 mm opening the nearest hole "
                     f"would be {margin:.3f} mm away and the narrowest mask bridge {web:.3f} mm.")
        mask_status=PARTIAL if mask_status==VERIFIED else mask_status
    if ref=='C2412':
        mask_status=PROBLEM
        comparison+=(f" KEMET C1010 p23 recommends a cleaning slit or a mask recess. Copper fills the entire "
                     f"1 × 1.8 mm trial on both faces. The shield pour is {e.shield['first']['gap_mm']:.3f} mm "
                     "from ground. Validate residue removal and coating before considering any mask change.")
        if art:
            comparison+=f" Front plot gap {float(e.shield_plot[0]['plot_gap_mm']):.3f} mm."
    add('mask',mask_status,
        f"{sum('F.Mask' in i['layers'] for i in p['pads'])} front mask features. "
        'Pattern compared with the package or project land definition. Registration is a separate trial.'+comparison,
        'Verify fabrication tolerances and actual mask bridges.')
    sm=screen(e,ref)
    add('paste',PROBLEM if lands.get('paste_error') else sm[0],*sm[1:])
    if e.drawings:
        d=e.drawings[ref]
        add('placement',VERIFIED,f"{key.capitalize()}, sheet {d['page']}, zone {d['zone']}. "
            'Source, schematic, PCB, assembly quantity, complete and fitted placement sets, side and rotation agree in the reviewed ZIP.',
            'Confirm assembly machine conventions.')
    else:
        add('placement',MISSING,'Live design only. No ZIP supplied.','Export and verify the manufacturing ZIP.')
    from adjacent_review import explain
    state,comment,request=contact(e,ref)
    comment+=explain(e.spacing[ref])
    if ref in e.leads:
        from lead_review import comment as position_note
        comment+=position_note(e,ref)
        if any(int(v['common_misses'])>0 for v in e.lead_worst.get(ref,[])):
            state=PROBLEM
            request+=' Check actual lead position against mask and stencil alignment at the minimum lead width.'
    if ref in e.encounters:
        request+=' Check neighboring terminals against worst-case print and placement registration.'
    if ref in e.poses:
        state=PROBLEM
        comment+=' At least one sampled position puts the same lead projection on copper and paste at two different nets. Check the drawing and placement assumptions before inferring a short.'
    add('contact',state,comment,request)
    qualifier='Nominal' if ref in e.headers else 'Modeled'
    clear=f"{qualifier} envelope {body['w']} × {body['h']} × {body['dz']} mm. Closest listed body {body['neighbor']}, gap {number(body['nearest_gap_mm'])} mm."
    if p['mpn'] in e.mold:
        item=e.mold[p['mpn']]
        clear+=f" Drawing {item['drawing']} p. {item['page']}. {item['note']}"
    if ref=='J2401':
        clear+=f" At maximum body and minimum panel width, only {e.jack['side_at_max_body_mm']} mm remains per side."
    if ref in e.sockets:
        s=e.sockets[ref]
        clear+=f" All {s['strips']} inner contact areas are clear of other nets. Nearest {s['min_um']:.2f} µm from the strip."
        clear+=" Hirose ETAD-H1015-00 p5 advises splitting one side of a two-connector assembly. Both boards here are rigid."
        add('clearance',PROBLEM,clear,'Resolve simultaneous mating, restraint and 20 µm bow, or change the mounting design.')
    else:
        add('clearance',PARTIAL,clear,'Verify tolerance stack, solder height, service access, fasteners and assembled cooling clearances.')
    add('supply',*voltage(e,ref))
    duty=role['status']
    if ref in e.sockets and any(e.sockets[ref][q]['exceeded'] for q in ('equal','higher','low')):
        duty=PROBLEM
    from application_review import installed,failures
    timing,flagged=installed(e,ref)
    if flagged:
        duty=PROBLEM
    if ref in ('C911','U903'):
        timing=(' U903 uses the 130 pF timing point on TI p6. Its 0.75–1.75 ms specification at that exact value '
                'becomes a 0.7125–1.8375 ms trial after scaling for ±5%. Check the actual supply ramp.')
    timing+=e.startup.get(ref,'')
    if ref in e.startup_flags and duty==VERIFIED:
        duty=PARTIAL
    add('service',duty,role['operating']+' '+role['switching']+timing,role['next'])
    extra,concern=failures(e,ref)
    fault=role['stress']+extra
    status=PROBLEM if concern else role['status']
    if e.floating.get(ref) in ('REG','MOD'):
        fault+=' '+local_use(e,ref)
        status=PROBLEM
    if ref in ('U902','L902','J2501','J2502'):
        fault+=' A short inside U902 can drive the 3.3 V rail through the 3.75 V FPGA limit before proof of isolation.'
        status=PROBLEM
    if ref in e.gates:
        fault+=' '+e.gates[ref]['concern']+' '+e.gates[ref]['scope']
    action_next=role['next']
    if ref=='C2412':
        fault+=' A prescribed 60.3 V change across 1.1 nF in 1 µs gives 66.33 mA in the ideal capacitor. Cable and enclosure conditions remain undefined.'
        action_next+=' Specify shield bonding, expected voltage, transients, residue removal and coating.'
    if ref in e.phase and ref!=e.phase[ref][0]['MOD']:
        fault+=' '+phase_window(e,ref)
        action_next+=' Bound the trip threshold and turnoff delay at both polarities before changing the reference.'
        if any(float(v['earliest_A'])<60. for v in e.phase[ref] if v['group']=='nominal_contact'):
            status=PROBLEM
    if ref in e.shunt:
        action_next+=' Check pickup error and temperature drift with separate force and measurement leads.'
    add('fault',status,fault,action_next)
    add('temperature',*heat(e,ref))
    add('model',*support(e,ref))
    change=e.changes[order]
    add('notices',change['status'],change['evidence'],change['next'])
    if p['dnp']:
        add('inspection',NA,'No installed component. Inspect for accidental population at assembly.')
    else:
        add('inspection',MISSING,'No physical board, part inspection, or powered evidence in this run.',
            e.gates[ref]['control'] if ref in e.gates else 'Verify markings, orientation, installed clearance and solder under separate authorization.')
    sets(SCOPES,data,'Audit scope '+ref)
    return data
