# Licence of this folder

Everything in `openstack/second/vesc/` is **GPL-3.0-or-later**. It is compiled against the headers of the VESC firmware by
Benjamin Vedder and contributors (`vendor/bldc`, <https://github.com/vedderb/bldc>, commit 87253a999e5a1b48315ca1260bdeacd83d8dc847)
and linked with `adapters/vesc`, both GPL-3.0-or-later. The program it builds, `build/openstack_second/vescjoint`, is GPL-3.0-or-later too.
It also contains `studies/capstone/joint.hpp` and `bench/plant.hpp`, which are MIT and may be used under the GPL.

The rest of `openstack/second/` is MIT. It starts the program as a separate process and talks to it through a pipe: bus messages one way,
motor angle and gear torque the other. No VESC code or header is included or linked there. We read the GPL as allowing that, because the
two are separate programs. That is our reading, not legal advice.
