/* Known arithmetic and a separate, deliberately wrong host record. */
#include <stdint.h>
void entry(const float *gain,const float *raw,float *total,uint32_t *out) {
    float u=*gain * *raw;
    *total+=u;
    *out=(uint32_t)(*total*32.f);
}
