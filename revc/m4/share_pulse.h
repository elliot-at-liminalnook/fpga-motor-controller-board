// Offline proposal. Seven 16-bit words, least significant byte first
// within each word for the integrity calculation. The eighth word is
// local padding. No receiver is to accept a missing or partial report.
#pragma once
static inline __attribute__((always_inline)) void report_width(
       const Settings* s,Result* out,unsigned seq,int sum_u,int sum_v) {
    unsigned short* x=out->wire;
    unsigned u=((unsigned)(sum_u+2048*(int)s->n)+s->n/2u)/s->n;
    unsigned v=((unsigned)(sum_v+2048*(int)s->n)+s->n/2u)/s->n;
    // Division is fixed at 16 in this experiment. Compress the issued
    // counts to half an ordinary clock. The full pulse changes by one.
    unsigned a=(out->pulse[0]+4u)>>3;
    unsigned b=(out->pulse[1]+4u)>>3;
    unsigned c=(out->pulse[2]+4u)>>3;
    x[0]=(unsigned short)seq;
    x[1]=(unsigned short)(seq>>16);
    x[2]=(unsigned short)(u|(v<<12));
    x[3]=(unsigned short)((v>>4)|(a<<8));
    x[4]=(unsigned short)((a>>8)|(b<<4));
    x[5]=(unsigned short)(c|0xa000u);
    const unsigned char* bytes=(const unsigned char*)x;
    unsigned crc=s->session;
    for(unsigned k=0;k<12;++k)
        crc=((crc<<8)&65535u)^s->polynomial[bytes[k]^(crc>>8)];
    x[6]=(unsigned short)crc;
}
