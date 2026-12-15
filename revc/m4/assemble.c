#include "pairing.h"
void receive(const CapturePacket *packet,Reader *history,Decoded *out) {
    reconstruct(packet,history,out);
}
