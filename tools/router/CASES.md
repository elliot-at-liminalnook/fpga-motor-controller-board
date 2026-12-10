# What the router passes

Written by `python3 tools/router/cases.py` on every full run; do not edit by hand.

185 small boards, each with an answer worked out by hand and checked twice: by the router's own count and by
KiCad's rule check on the board it laid. The whole list runs in about 140 seconds.

**184 pass, 0 fail, 1 open fault.** An open fault is a case the
router is known to get wrong and that is not yet fixed; it stays in the list so that it is not forgotten.

What this list does not show: that a real board routes. These are the quick loop; the board is the proof.

| case | nets | what it is, and the answer by hand | router |
|---|---|---|---|
| `repair_gap_in_a_track` | 1 | a track with 4 mm missing from its middle: 4 mm added between the two ends, nothing laid again from the pads | passes |
| `repair_short_of_its_pad` | 1 | a track that stops 1 mm short of its pad: 1 mm added (less where it starts inside the pad) | passes |
| `repair_nothing_to_do` | 1 | a board with nothing unconnected: KiCad lists nothing, and nothing is added | passes |
| `repair_two_breaks` | 1 | a track in three pieces with 2 mm missing twice: 4 mm added in all | passes |
| `repair_crossed_by_another_net` | 2 | the missing 4 mm is crossed by another net's track from edge to edge: under it on the back, two vias | passes |
| `repair_only_the_broken_net` | 2 | one net whole and one with 8 mm missing: only the broken net gets copper | passes |
| `repair_plane_pad_without_via` | 1 | two pads of a plane's net with no vias: KiCad lists the pair, and each gets its via to the plane, with no track between | passes |
| `repair_plane_one_pad_has_its_via` | 1 | two pads of a plane's net, one with its via already: only the other gets one | passes |
| `repair_joined_through_plane` | 1 | two drilled pins joined through their plane and no track between: nothing is listed, nothing is added | passes |
| `repair_plane_via_beside_pad` | 1 | a via of the plane's own net overlaps a pad's edge with its centre outside the pad: the pad is joined already, and gets no second via | passes |
| `repair_through_an_area` | 1 | the missing 4 mm lies through a gap only an area's finer rules open: the repair knows the area too, and goes straight through | passes |
| `direct_left_to_prices` | 2 | a pin and its capacitor with a signal's straight line between them, nothing declared: the signal runs straight and the pin's track goes round its end | passes |
| `direct_declared` | 2 | the same, with pin to capacitor declared direct: that track is straight (1.1 mm between the pads) and the signal takes the long way | passes |
| `direct_signal_left_off` | 2 | the same with the signal's long way shut: the direct pair is laid and the signal is the one left off | passes |
| `direct_signal_goes_under` | 2 | the same on two layers: the direct pair stays on the front and the signal goes under it, two vias | passes |
| `direct_blocked_reported` | 1 | pads of no net stand between the pin and its capacitor: no direct way, so it is joined the long way round and reported as not direct | passes |
| `direct_pair_shares_one_via` | 1 | a plane's net, pin to capacitor direct: the track between them, and ONE via to the plane for the pair (it may stand in the track between them), not a via each | passes |
| `direct_pair_and_a_third_pad` | 1 | the same with a third pad 6 mm away: the pair shares a via, the third pad has its own, nothing runs between | passes |
| `area_gap_only_fine_rules_open` | 1 | a fence shut by the ordinary rules has one gap inside an area with finer rules: straight through it, narrow in the area and nowhere else | passes |
| `area_none_drawn_no_way` | 1 | the same fence with no area drawn: no way through, and the router says so | passes |
| `area_gap_to_one_side` | 1 | pads 4 mm to one side of the only gap, which is in the area: over to the gap and back (two slants of 4 mm), not through a gap outside the area | passes |
| `area_gap_off_the_grid` | 1 | the same gap in an area, moved 0.05 mm off the grid's rows: through it all the same (a gate, by the area's rules) | passes |
| `area_two_abreast` | 2 | a gap of 0.9 mm in an area: two tracks abreast by the area's rules (0.71 needed), one by the ordinary ones (1.09 needed for two) | passes |
| `area_none_drawn_one_fits` | 2 | the same 0.9 mm gap with no area: one track fits, the other net is left off | passes |
| `area_half_the_gap` | 2 | the area covers only the upper half of the 0.9 mm gap: the finer gap holds only where both tracks are inside, so one fits and one is left off | passes |
| `area_wide_net_narrow_inside` | 1 | a 0.5 mm net through the area's gap: 0.15 mm in the area, 0.5 mm outside it | passes |
| `area_small_via_inside` | 1 | two pads of a plane's net, one in the area and one outside: the area's small via for the first, the ordinary via for the other | passes |
| `area_crossed_no_closer` | 2 | two tracks 0.8 mm apart cross an area with finer rules: they keep their places, and are laid at the area's width inside it (every track in an area is: not only where it must be) | passes |
| `plane_one_pad` | 1 | one pad of a net whose copper is a plane inside the board: one via beside the pad, and a track no longer than 1 mm | passes |
| `plane_far_pads` | 1 | two pads of a plane's net 14 mm apart: a via each, not a track between them | passes |
| `plane_pad_off_its_plane` | 1 | a pad 7 mm from where its plane ends: a track back to the plane (7.5 mm, the via standing 0.5 mm inside its edge), then the via | passes |
| `plane_pin_stands_in_it` | 1 | a drilled pin that stands in its plane is joined already; the other pad gets its via and nothing runs between them | passes |
| `plane_two_planes_one_capacitor` | 2 | a capacitor's two pads 1 mm apart, each on a plane of its own: two vias, clear of each other and of the other's pad | passes |
| `plane_signal_goes_through` | 2 | a signal that must change side goes through another net's plane: its via is allowed there and KiCad's filler cuts the plane clear of it | passes |
| `plane_pad_hemmed_in` | 1 | a plane's pad with other pads above, below and to the right: the via goes on the free side | passes |
| `plane_row_of_pads` | 2 | six pads of a plane's net in a row and a signal passing under them: six vias, none in the signal's way | passes |
| `plane_300_pads` | 15 | 300 pads of a plane's net with 14 signals running between their rows: a via each, in seconds (the board's ground has 347) | passes |
| `plane_pad_between_two_signals` | 3 | a plane's pad between two signals 1.4 mm apart: no via fits beside the pad between them, and every net is still joined with no copper error | passes |
| `plane_wide_track_to_via` | 1 | a plane's net with 0.4 mm tracks: the track from pad to via is 0.4 mm | passes |
| `plane_via_clear_of_other_pads` | 1 | other nets' pads 0.9 mm away on three sides: the via stands on the fourth, clear of them all | passes |
| `plane_pad_on_the_back` | 1 | a plane's pad on the back of the board: its via beside it, the track on the back | passes |
| `plane_one_pad_off_the_grid` | 1 | a plane's pad 0.05 mm off the grid's rows: one via beside it all the same | passes |
| `direct_declared_off_the_grid` | 2 | the direct pair and the signal, all 0.05 mm off the grid's rows: the same answer | passes |
| `straight` | 1 | 16 mm apart in a straight line | passes |
| `slant` | 1 | 16 across and 8 up: 8 x 1.414 + 8 = 19.3 mm | passes |
| `three_in_line` | 1 | three pads in a line: one straight track | passes |
| `star` | 1 | four pads in a diamond: a cross through the middle is 8 + 12 = 20 mm; three sides would be 23 | passes |
| `round_the_end` | 1 | one way: round the end of the wall | passes |
| `far_opening` | 1 | the one opening is far from the pads | passes |
| `maze_2` | 1 | 2 walls, each open at one end, alternately | passes |
| `maze_5` | 1 | 5 walls, each open at one end, alternately | passes |
| `bus_2` | 2 | 2 tracks 1.0 mm apart that never meet | passes |
| `bus_8` | 8 | 8 tracks 1.0 mm apart that never meet | passes |
| `bus_32` | 32 | 32 tracks 0.5 mm apart that never meet | passes |
| `bus_8_one_layer` | 8 | 8 tracks 1.0 mm apart that never meet | passes |
| `bus_8_slant` | 8 | 8 tracks 1.0 mm apart that never meet | passes |
| `bus_tight` | 8 | 8 tracks at the closest the rules allow on this grid, 0.5 mm | passes |
| `cross2` | 2 | one crossing: exactly two vias | passes |
| `swap_2_open` | 2 | two nets swap with open board behind the pads: round the end with no via, or under with two | passes |
| `swap_2` | 2 | 2 nets reversed: all cross; at least 2 vias | passes |
| `swap_4` | 4 | 4 nets reversed: all cross; at least 6 vias | passes |
| `swap_8` | 8 | 8 nets reversed: all cross; at least 14 vias | passes |
| `swap_16` | 16 | 16 nets reversed: all cross; at least 30 vias | passes |
| `swap_one_layer` | 2 | two tracks that must cross on one layer: one stays, one is left off | passes |
| `protected_A` | 2 | A is protected, so the other net gives way | passes |
| `protected_B` | 2 | B is protected, so the other net gives way | passes |
| `gap_1_of_1` | 1 | the opening takes 1 tracks and 1 nets want through | passes |
| `gap_2_of_2` | 2 | the opening takes 2 tracks and 2 nets want through | passes |
| `gap_3_of_3` | 3 | the opening takes 3 tracks and 3 nets want through | passes |
| `gap_4_of_4` | 4 | the opening takes 4 tracks and 4 nets want through | passes |
| `gap_6_of_6` | 6 | the opening takes 6 tracks and 6 nets want through | passes |
| `gap_5_of_5` | 5 | the opening takes 5 tracks and 5 nets want through | passes |
| `gap_7_of_7` | 7 | the opening takes 7 tracks and 7 nets want through | passes |
| `gap_8_of_8` | 8 | the opening takes 8 tracks and 8 nets want through | passes |
| `gap_10_of_10` | 10 | the opening takes 10 tracks and 10 nets want through | passes |
| `gap_10_of_10_packed_at_end` | 10 | ten through an opening for ten, with packing only at the end of the run, not during it | passes |
| `gap_10_of_10_one_packing` | 10 | ten through an opening for ten, when packing's time allowance stops it after its first go — after one packing during the run and none after, the packing at the end does not find the fit (seen 2026-12-09 when the time allowance was added) | **open fault** |
| `gap_6_of_6_packed_at_end` | 6 | six through an opening for six, with packing only at the end of the run | passes |
| `gap_5_of_4` | 5 | the opening takes 4 tracks and 5 nets want through | passes |
| `gap_7_of_5` | 7 | the opening takes 5 tracks and 7 nets want through | passes |
| `gap_8_of_6` | 8 | the opening takes 6 tracks and 8 nets want through | passes |
| `gap_10_of_7` | 10 | the opening takes 7 tracks and 10 nets want through | passes |
| `packing_keeps_its_word_10_of_7` | 10 | ten nets, an opening for seven: no net that a packing in mid-run reports as put in clear is in conflict when the rest go back | passes |
| `packing_keeps_its_word_5_of_4` | 5 | five nets, an opening for four: no net that was clear before a packing in mid-run is in conflict after it | passes |
| `gap_2_of_1` | 2 | the opening takes 1 tracks and 2 nets want through | passes |
| `gap_4_of_3` | 4 | the opening takes 3 tracks and 4 nets want through | passes |
| `gap_6_of_4` | 6 | the opening takes 4 tracks and 6 nets want through | passes |
| `gap_8_of_2` | 8 | the opening takes 2 tracks and 8 nets want through | passes |
| `gap_5_of_1_protected` | 5 | five nets, room for one: the protected one, though it is the furthest from the opening | passes |
| `gap_6_of_2_protected` | 6 | six nets, room for two: the two protected ones, the outermost | passes |
| `gap_4_of_3_protected` | 4 | 4 nets, room for 3: the one left off is not a protected one | passes |
| `river` | 6 | 6 tracks in order through an opening for 6 | passes |
| `river_up` | 6 | 6 tracks in order through an opening for 6, the ends offset the other way | passes |
| `river_4` | 4 | 4 tracks in order through an opening for 4 | passes |
| `river_8` | 8 | 8 tracks in order through an opening for 8 | passes |
| `two_gaps` | 2 | two openings, two nets: one each | passes |
| `gaps_3_of_3` | 3 | 3 nets, 3 openings of one track each | passes |
| `gaps_4_of_4` | 4 | 4 nets, 4 openings of one track each | passes |
| `gaps_4_of_2` | 4 | 4 nets, 2 openings of one track each | passes |
| `gaps_5_of_3` | 5 | 5 nets, 3 openings of one track each | passes |
| `mouth_1` | 11 | the comb goes straight out on the front; each crosser passes under it on the back: 2 vias | passes |
| `mouth_3` | 13 | the comb goes straight out on the front; each crosser passes under it on the back: 6 vias | passes |
| `mouth_fixed` | 10 | every comb net can pass under the fixed track on the back if the vias are staggered | passes |
| `far_side` | 12 | every net can pass under the wall on the back, vias staggered | passes |
| `fenced_roomy` | 1 | fence 3.0 mm across: a via fits inside, so under and out | passes |
| `fenced_just` | 1 | fence 2.0 mm across: a via fits inside, so under and out | passes |
| `fenced_tight` | 1 | fence 1.8 mm across: no room for a via inside, so no way out | passes |
| `ball_grid_4` | 16 | 4 x 4 balls: the outer go straight out, the inner between them | passes |
| `hv_gap_fits` | 2 | centres may stand over 1.0 mm in the corridor; the pair needs 0.9 mm | passes |
| `hv_gap_too_narrow` | 2 | centres may stand over 0.8 mm in the corridor; the pair needs 0.9 mm | passes |
| `hv_gap_exact` | 2 | centres may stand over 0.9 mm in the corridor; the pair needs 0.9 mm | passes |
| `hv_two_high` | 2 | two battery-voltage nets need only the plain gap: 0.5 mm is enough | passes |
| `hv_exempt` | 2 | a gate-drive net is exempt from the wide gap: 0.5 mm is enough | passes |
| `hv_two_logic` | 2 | two logic nets need only the plain gap: 0.5 mm is enough | passes |
| `hv_plain_too_narrow` | 2 | two logic nets need 0.5 mm between centres; 0.4 is too little | passes |
| `width_thin_thin_fits` | 2 | tracks 0.2 + 0.2 mm wide through an opening 6 grid points across | passes |
| `width_thin_thin_short` | 2 | tracks 0.2 + 0.2 mm wide through an opening 5 grid points across | passes |
| `width_wide_thin_fits` | 2 | tracks 0.4 + 0.2 mm wide through an opening 7 grid points across | passes |
| `width_wide_thin_short` | 2 | tracks 0.4 + 0.2 mm wide through an opening 6 grid points across | passes |
| `width_wide_wide_fits` | 2 | tracks 0.4 + 0.4 mm wide through an opening 8 grid points across | passes |
| `width_wide_wide_short` | 2 | tracks 0.4 + 0.4 mm wide through an opening 7 grid points across | passes |
| `wide_made_narrow` | 2 | a 0.4 and a 0.2 track do not fit through 6 grid points; the router makes the wide one 0.2, and both do | passes |
| `thin_bus_wide_elsewhere` | 8 | seven thin tracks 0.5 mm apart, and one wide track well away: the wide one must not cost the thin ones room | passes |
| `bus_tight_off_03` | 8 | the tightest bus, its pads 0.03 mm off the grid's rows | passes |
| `bus_tight_off_07` | 8 | the tightest bus, its pads 0.07 mm off the grid's rows | passes |
| `bus_065` | 8 | eight tracks from pads 0.65 mm apart, which no 0.1 mm grid fits | passes |
| `pitch_change` | 8 | eight pads 0.5 mm apart to eight 1.27 mm apart, in the same order: a fan, no crossing | passes |
| `three_pad_bus` | 4 | four nets of three pads each, in rows: four straight tracks | passes |
| `tee_crossed` | 2 | a three-pad net in a row and one net across it: one crossing, two vias | passes |
| `quiet_unmarked` | 1 | the same net not marked as quiet: straight past the noisy track, 14 mm | passes |
| `quiet_keeps_off` | 1 | a quiet net moves 0.4 mm off its line to keep 1 mm from a noisy track | passes |
| `quiet_no_other_way` | 1 | a quiet net with no way but beside noisy copper: it still goes, 8 mm inside the band | passes |
| `noisy_and_quiet_together` | 2 | a clock and a sense line laid together: they part to 1 mm and more | passes |
| `cap_A` | 2 | one crossing: A is capped at no vias and gets none; B goes under or round | passes |
| `cap_B` | 2 | one crossing: B is capped at no vias and gets none; A goes under or round | passes |
| `yield_A` | 2 | one crossing: A stays on the front (it matters more), B goes under | passes |
| `yield_B` | 2 | one crossing: B stays on the front (it matters more), A goes under | passes |
| `pair_apart` | 2 | the same two nets, not a pair: one each side of the block, 14.5 mm each | passes |
| `pair_together` | 2 | a pair meets a block: both go round the same side, together | passes |
| `pair_straight` | 2 | a pair with nothing in the way, pads 1 mm apart: they close up to run side by side, within 0.5 mm of the same length | passes |
| `score_straight` | 1 | the score sheet on a straight track: detour 1.0, no vias | passes |
| `score_round_the_end` | 1 | the score sheet on the way round a wall: 17.4 mm for 12 direct, detour 1.45 | passes |
| `pin_row_3` | 3 | 3 nets past a row of four pins on 1 layer(s): room for 3 | passes |
| `pin_row_4_one_layer` | 4 | 4 nets past a row of four pins on 1 layer(s): room for 3 | passes |
| `pin_row_6_two_layers` | 6 | 6 nets past a row of four pins on 2 layer(s): room for 6 | passes |
| `pin_row_7_two_layers` | 7 | 7 nets past a row of four pins on 2 layer(s): room for 6 | passes |
| `to_pin` | 1 | a pad to a drilled pin, nothing between: straight, no via | passes |
| `to_pin_behind_wall` | 1 | to a drilled pin behind a wall on the front: one via, and in on the back | passes |
| `to_back_pad` | 1 | a pad on the front to a pad on the back: one via, straight | passes |
| `back_to_back` | 1 | two pads on the back: joined on the back, no via | passes |
| `screw_hole` | 1 | round a screw hole: 1.7 mm longer than straight, no via | passes |
| `edge_gap_fits` | 1 | an opening against the board's edge: room for a track 0.65 mm in | passes |
| `edge_gap_too_near` | 1 | an opening against the board's edge: too near the edge for any track | passes |
| `odd_places` | 6 | six straight tracks from pads that are all off the grid by odd amounts | passes |
| `header_2x5_on_grid` | 10 | a two-row connector, 1.4 mm pitch: the inner row leaves between the pads of the outer one | passes |
| `fpga_6x6_hand_exits` | 36 | 6 x 6 balls at the FPGA's real pitch (0.8 mm) and rules, one layer, the hand answer's ways out: every ball out, no via | passes |
| `fpga_4x4` | 16 | 4 x 4 balls at the FPGA's real pitch and rules, 1 layer(s), the ways out not chosen for it: every ball out | passes |
| `fpga_6x6_two_layers` | 36 | 6 x 6 balls at the FPGA's real pitch and rules, 2 layer(s), the ways out not chosen for it: every ball out | passes |
| `fpga_8x8_two_layers` | 64 | 8 x 8 balls at the FPGA's real pitch and rules, 2 layer(s), the ways out not chosen for it: every ball out | passes |
| `fpga_whole_in_its_area` | 156 | the FPGA's whole 16 x 16 grid with the board's ordinary rules outside and the finer ones only in an area round the grid, as on the board (156 nets): every one out | passes |
| `fpga_6x6_in_its_area` | 36 | the FPGA's whole 6 x 6 grid with the board's ordinary rules outside and the finer ones only in an area round the grid, as on the board (36 nets): every one out | passes |
| `fpga_whole_outer_3_rings` | 156 | the FPGA's whole 16 x 16 grid at its real pitch and rules, signals on the outer 3 rings as on the board (156 nets): every one out | passes |
| `header_2x5` | 10 | a two-row connector, 1.27 mm pitch: the inner row leaves between the pads of the outer one | passes |
| `header_2x5_off_013` | 10 | a two-row connector, 1.27 mm pitch: the inner row leaves between the pads of the outer one, the whole of it 0.013 mm off the grid | passes |
| `header_2x5_off_04` | 10 | a two-row connector, 1.27 mm pitch: the inner row leaves between the pads of the outer one, the whole of it 0.04 mm off the grid | passes |
| `header_2x5_off_07` | 10 | a two-row connector, 1.27 mm pitch: the inner row leaves between the pads of the outer one, the whole of it 0.07 mm off the grid | passes |
| `header_2x5_turned` | 10 | a two-row connector, 1.27 mm pitch: the inner row leaves between the pads of the outer one, turned a quarter | passes |
| `header_2x5_turned_off_03` | 10 | a two-row connector, 1.27 mm pitch: the inner row leaves between the pads of the outer one, the whole of it 0.03 mm off the grid, turned a quarter | passes |
| `ball_grid_6` | 36 | 6 x 6 balls on one layer: every ball out, the centre four through the middle gap of each side | passes |
| `straight_no_bend` | 1 | a straight track has no bend in it | passes |
| `slant_one_bend` | 1 | 16 across and 8 up: one slanting run and one straight, a single 45 degree bend, no staircase | passes |
| `corner_no_right_angle` | 1 | round the end of a wall: corners of 45 degrees, none of 90, four bends at most | passes |
| `bus_slant_tidy` | 8 | a slanting bus: every track bends once or twice, alike, none at 90 degrees | passes |
| `round_short_wall` | 1 | a short track in the way: 1.6 mm round its end beats two vias | passes |
| `under_long_wall` | 1 | a long track in the way: under it with two vias beats 7 mm round its end | passes |
| `swap_4_fewest_vias` | 4 | 4 nets reversed: exactly 6 vias, the fewest there can be | passes |
| `swap_8_fewest_vias` | 8 | 8 nets reversed: exactly 14 vias, the fewest there can be | passes |
| `plane_gap_crossed_square` | 1 | a gap in the plane right across: crossed square, 2 mm over it, and no longer for that | passes |
| `plane_gap_gone_round` | 1 | a gap in the plane with an open end near: the track goes round it, none of it over the gap | passes |
| `wide_stays_wide` | 1 | a 0.6 mm power track with room: it stays 0.6 mm | passes |
| `neck_down_in_channel` | 1 | a wide track through a narrow channel: narrow in the channel only, wide elsewhere | passes |
| `kelvin_sense` | 2 | a shunt's two sense lines beside a switching track: they move off it together and stay matched | passes |
| `pair_through_gap` | 2 | a pair through an opening for two, off their line: together, matched within 1.5 mm | passes |
| `sealed` | 1 | the second pad is walled in on every side | passes |
| `fenced_tight_says_why` | 1 | fence 1.8 mm across: no room for a via inside, so no way out | passes |
