#pragma once
// Current report from the same converted values that drove the controller.
// This experiment uses uncorrected nominal zeros. Calibration must have
// an independent meaning at the receiver before supporting other zeros.
static inline unsigned mean_phase(int sum) {
    unsigned a=(unsigned)(sum<0 ? -sum:sum);
    unsigned mean=(a+CHANNEL_GROUPS/2u)/CHANNEL_GROUPS;
    return sum<0 ? 2048u-mean:2048u+mean;
}
static inline unsigned crc_next(const Settings* s,unsigned crc,unsigned byte) {
    return ((crc<<8)&65535u)^s->crc[(byte^(crc>>8))&255u];
}
static inline __attribute__((always_inline)) void send_phase(const Settings* s,Result* y,unsigned seq,
                              int a,int b) {
    unsigned word=mean_phase(a)|(mean_phase(b)<<12)|(seq<<24);
#ifdef EXPLICIT_COUNT
    unsigned c=s->context;
#else
    unsigned c=s->context^(seq>>24);
#endif
    c=crc_next(s,c,word);
    c=crc_next(s,c,word>>8);
    c=crc_next(s,c,word>>16);
    c=crc_next(s,c,word>>24);
    c=crc_next(s,c,seq>>8);
    c=crc_next(s,c,seq>>16);
    y->wire[0]=word;
#ifdef EXPLICIT_COUNT
    c=crc_next(s,c,seq>>24);
#ifdef HALFWORDS
    // Six 12-bit frames in six aligned halfwords. The first two fields
    // are the complete U and V reports. No byte reassembly is needed.
    y->wire[0]=(word&4095u)|((word&0xfff000u)<<4);
    y->wire[1]=(seq&4095u)|((seq&0xfff000u)<<4);
    y->wire[2]=(seq>>24)|((c&15u)<<8)|((c>>4)<<16);
#else
    y->wire[1]=(seq>>8)|(c<<24);
    y->wire[2]=c>>8;
#endif
#else
    y->wire[1]=((seq>>8)&65535u)|(c<<16);
#endif
}
