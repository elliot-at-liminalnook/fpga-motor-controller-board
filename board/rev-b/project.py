"""KiCad project defaults. No relaxed severities, exclusions or waived DRC markers."""
import json
from design import BASE
import spacing

RULES=dict(max_error=.005,min_clearance=.15,min_connection=.15,
           min_copper_edge_clearance=.50,min_hole_clearance=.25,min_hole_to_hole=.35,
           min_resolved_spokes=2,min_silk_clearance=.12,min_text_height=.8,
           min_text_thickness=.12,min_through_hole_diameter=.20,min_track_width=.15,
           min_via_annular_width=.125,min_via_diameter=.45,solder_mask_to_copper_clearance=0.0)
DEFAULT=dict(bus_width=12,clearance=.15,diff_pair_gap=.2,diff_pair_via_gap=.25,
             diff_pair_width=.2,line_style=0,microvia_diameter=.3,microvia_drill=.1,
             name='Default',priority=2147483647,track_width=.2,via_diameter=.6,
             via_drill=.3,wire_width=6)


def save(where):
    filename=BASE+'.kicad_pro'
    project=dict(meta=dict(filename=filename,version=3),
                 board=dict(design_settings=dict(meta=dict(version=2), rules=RULES,
                                                 drc_exclusions=[],rule_severities={})),
                 net_settings=dict(classes=[DEFAULT],meta=dict(version=5),netclass_patterns=[]))
    for i,(name,nets) in enumerate(spacing.DOMAINS.items()):
        project['net_settings']['classes'].append(dict(DEFAULT,name=name,priority=i))
        project['net_settings']['netclass_patterns']+=[dict(netclass=name,pattern=n) for n in sorted(nets)]
    spacing.save(where)
    (where/filename).write_text(json.dumps(project,indent=2,sort_keys=True)+'\n')
