#include "../controller/cool.h"

unsigned screen(ECState *s, uint32_t sequence, unsigned okay, unsigned age,
          unsigned qualified, unsigned gear, unsigned assembly, float sensor, float *upper) {
    return ec_room(s,sequence,okay,age,qualified,gear,assembly,sensor,upper);
}
