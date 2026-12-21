/* Replays one pure calculation. Native and Arm targets share this header. */
#include "dispatch_case.h"
void entry(const AxisConfig *cfg,const AxisCall *in,EMachine *s,AxisReport *a) {
    snapshot(cfg,in,s,a);
}
