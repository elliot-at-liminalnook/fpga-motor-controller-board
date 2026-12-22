#!/usr/bin/env bash
# Downloads the raw recordings, about 2.3 GB, and checks every file. Nothing downloaded is run. SPDX-License-Identifier: MIT
set -eu; H=$(cd "$(dirname "$0")" && pwd); R=$H/../../data/raw/reality; mkdir -p "$R"/{nist,ur,grandtour}; cd "$R"; UA="Mozilla/5.0"
G=https://huggingface.co/datasets/leggedrobotics/grand_tour_dataset/resolve/af6b6dd6f91696f8ec8c98134e195514834911b2      # licence on the dataset card: MIT
U=https://raw.githubusercontent.com/UniversalRobots/Universal_Robots_ROS2_Description/b8de82c3158ee0054d13e33bf4419806996674a1     # BSD-3-Clause
while read -r sha f; do
  [ -s "$f" ] && echo "$sha  $f" | sha256sum -c --quiet 2>/dev/null && continue
  case $f in
    grandtour/*) mkdir -p "$(dirname "$f")"; m=$(basename "$(dirname "$f")"); curl -fsL "$G/$m/data/anymal_state_actuator.tar" -o "$f";;
    ur/LICENSE) curl -fsL "$U/LICENSE" -o "$f";;
    ur/*) curl -fsL "$U/config/ur5/$(basename "$f")" -o "$f";;
    nist/*) curl -fsL -A "$UA" "https://www.nist.gov/document/$(basename "$f")" -o "$f";;                                  # nist.gov/open/license: public
  esac; echo "$sha  $f" | sha256sum -c --quiet
done < "$H/raw.sha256"; echo "all files match raw.sha256"
