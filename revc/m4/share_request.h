// Trial for n=6/7 with no digital zero correction. All three widths use
// half a 168 MHz timer tick. The actual timer in this trial is integer.
#pragma once
static inline __attribute__((always_inline)) unsigned centered(int sum,unsigned n) {
    int adjusted=sum+(sum<0 ? -(int)(n/2u):(int)(n/2u));
    return (unsigned)(2048+adjusted/(int)n);
}
static inline __attribute__((always_inline)) void report_request(
       const Settings* s,Result* out,unsigned seq,int sum_u,int sum_v,float demand) {
    unsigned short* x=out->wire;
    unsigned u=centered(sum_u,s->n),v=centered(sum_v,s->n);
    unsigned a=2u*out->pulse[0],b=2u*out->pulse[1],c=2u*out->pulse[2];
    // The report takes the exact limited request used for current error.
    float code=demand*(8.f/(s->units*(float)s->n));
    if(!(code>=-13200.f && code<=13200.f))return; // invalid zero packet
    int request=(int)(code+(code<0.f ? -.5f:.5f));
    x[0]=(unsigned short)seq;
    x[1]=(unsigned short)(seq>>16);
    x[2]=(unsigned short)(u|(v<<12));
    x[3]=(unsigned short)((v>>4)|(a<<8));
    x[4]=(unsigned short)((a>>8)|(b<<4));
    x[5]=(unsigned short)(c|0xb000u);
    x[6]=(unsigned short)request;
    const unsigned char* bytes=(const unsigned char*)x;
    unsigned crc=s->session;
    for(unsigned k=0;k<14;++k)
        crc=((crc<<8)&65535u)^s->polynomial[bytes[k]^(crc>>8)];
    x[7]=(unsigned short)crc;
}
