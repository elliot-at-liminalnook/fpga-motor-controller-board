// Trial contract between the epoch scheduler and the capture reader.
// A missing or unrecognized word cannot represent a valid duration.
// Each pair of codewords differs in at least 16 positions.
#pragma once
#define STEADY_CODE 0x5aa55aa5u
#define SHORT_CODE  0x3cc33cc3u
#define LONG_CODE   0xc33cc33cu

static inline unsigned decode_spacing(unsigned word) {
    switch(word) {
        case STEADY_CODE:return 8400u;
        case SHORT_CODE:return 8396u;
        case LONG_CODE:return 8404u;
        default:return 0u;
    }
}
