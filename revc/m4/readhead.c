#include "readhead.h"

void check_position(const ReadPacket* in, CurveState* state, ReadAnswer* out) {
    read_checked(in,state,out);
}
