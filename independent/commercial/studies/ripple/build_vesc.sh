#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# The team's VESC 6 adapter with ONE setting changed: motor speed limit 200,000 electrical rpm, the most the
# maker's header allows (hwconf/trampa/vesc6/hw_60_core.h:440), instead of the default 100,000. A user sets this
# in VESC Tool; the adapter has no option for it. Output: build/ripple/libvesc_ripple.so (git-ignored).
# Run: bin/light studies/ripple/build_vesc.sh
set -euo pipefail
C="$(cd "$(dirname "$0")/../.." && pwd)"; mkdir -p "$C/build/ripple"; T="$C/build/ripple/build.sh"
sed -e "s#^HERE=.*#HERE=$C/adapters/vesc; C=$C#" -e 's#OUT="$C/build/vesc"#OUT="$C/build/ripple"#' \
  -e 's/-DUSE_STDPERIPH_DRIVER/& -DMCCONF_L_RPM_MAX=200000.0 -DMCCONF_L_RPM_MIN=-200000.0/' \
  -e 's/^  build vesc hwconf/  build vesc_ripple hwconf/' -e '/^  build vesc_edu/d' -e '/rig\.c/d' "$C/adapters/vesc/build.sh" >"$T"
grep -q MCCONF_L_RPM_MAX "$T" && grep -q 'build vesc_ripple' "$T"; bash "$T"
