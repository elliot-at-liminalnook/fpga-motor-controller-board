// Batched host wrapper for the controller's actual receiver.
#include "../controller/angle.h"

extern "C" int wire_receive(const uint8_t *data, unsigned stride, unsigned count,
                             unsigned kind, uint16_t *records) {
    if (!data || !records || !count || count>2000000 || !stride || stride>5) return 1;
    for(unsigned i=0;i<count;++i) {
        EAngleWord word{};
        unsigned code=e_angle_decode(kind,data+i*stride,stride,&word);
        auto *p=records+5*i;
        p[0]=uint16_t(code);
        p[1]=word.turn;
        p[2]=word.thermistor;
        p[3]=word.bits;
        p[4]=word.temperature_present;
    }
    return 0;
}
