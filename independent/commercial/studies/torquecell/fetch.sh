#!/usr/bin/env bash
# Fetch the public sources behind sources.csv into data/raw/torquecell (git-ignored). Prices change; the csv records what we saw on 2026-12-21.
cd "$(dirname "$0")/../../data/raw" && mkdir -p torquecell && cd torquecell || exit 2
g(){ curl -sSL -m 60 --max-filesize 60000000 -A "Mozilla/5.0" -o "$1" "$2" && echo "$1"; }
for a in 1902.05338 2603.16040 2510.10843 2605.24127 2503.19225 2609.33542; do g arxiv-$a.pdf https://arxiv.org/pdf/$a; done
for p in 6021961 5579968 13861608; do g PMC$p.xml "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=$p"; sleep 1; done
g tal220.pdf https://cdn.sparkfun.com/datasheets/Sensors/ForceFlex/TAL220M4M5Update.pdf
g tal221.pdf https://cdn.sparkfun.com/assets/9/9/a/f/3/TAL221.pdf
g ph3133.pdf https://cdn.robotshop.com/media/p/phi/rb-phi-118/pdf/datasheet-3133.pdf
g ph224.html 'https://www.phidgets.com/?prodid=224'
g hx711.pdf https://cdn.sparkfun.com/datasheets/Sensors/ForceFlex/hx711_english.pdf
g ads1220.pdf https://www.ti.com/lit/ds/symlink/ads1220.pdf
g ina333.pdf https://www.ti.com/lit/ds/symlink/ina333.pdf
g as5047p.pdf https://www.infineon.com/assets/row/public/documents/30/49/infineon-as5047p-datasheet-en.pdf
g ma600.pdf https://atta.szlcsc.com/upload/public/pdf/source/20250306/86DAD15CBC233476E6C868647F94541D.pdf
g ato.html https://www.ato.com/reaction-torque-sensor-flange-to-square-drive-2-to-200-nm
g mrt.html https://www.interfaceforce.com/products/torque-transducers/reaction/mrt-miniature-flange-style-reaction-torque-transducer/
g elkome.html https://shop.elkome.com/en/sensors/force-and-torgue-sensors/vaantomomenttianturi
