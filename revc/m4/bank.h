#pragma once

// Five independent 16-bit DMA channels. Each cycles over 2*N samples.
// The channel order is fixed in the fixture. This packet holds a snapshot
// of the status and count registers, not the device's register layout.
typedef struct {
    unsigned sequence,enable,angle,ready;
    int request_uA,timed_span;
    unsigned age;
    unsigned dma,adc_bad,left[5];
    sample ring[5*2*20];
} SampleBank;

static inline unsigned window_ready(const SampleBank* in,unsigned n) {
    // Sequence one ends at half transfer on all channels. Sequence two
    // ends at complete transfer and the hardware reloads a count of 2*N.
    unsigned bank=(in->sequence-1u)&1u;
    unsigned expected=bank ? 0x22222u:0x44444u;
    unsigned wrong=(in->dma&0xeeeeeu)^expected;
    unsigned remaining=n*(bank+1);
    for(unsigned j=0;j<5;++j)wrong|=in->left[j]^remaining;
    return !(wrong|in->adc_bad);
}

// Both 16-bit lanes must contain samples in [1,4094]. If an invalid
// lane propagates a borrow or carry into its neighbor, it already causes
// rejection. The check includes all high bits of a damaged sample.
static inline unsigned rail_pair(unsigned pair) {
    const unsigned one=0x00010001u;
    return (pair&0xf000f000u)|((pair-one)&0x80008000u)|((pair+one)&0x10001000u);
}

static inline unsigned sum_scalar(const SampleBank* in,unsigned n,int v[5]) {
    unsigned bank=(in->sequence-1u)&1u;
    unsigned bad=0;
    for(unsigned j=0;j<5;++j) {
        const sample* p=in->ring+(2*j+bank)*n;
        int sum=0;
        for(unsigned k=0;k<n;++k) {
            unsigned a=p[k];
            bad|=(a-1u)>=4094u;
            sum+=(int)a;
        }
        v[j]=sum-(int)n*2048;
    }
    return bad;
}

static inline unsigned sum_pairs(const SampleBank* in,unsigned n,int v[5]) {
    if(n&1u)return sum_scalar(in,n,v);
    unsigned bank=(in->sequence-1u)&1u;
    unsigned bad=0;
    for(unsigned j=0;j<5;++j) {
        const sample* p=in->ring+(2*j+bank)*n;
        unsigned sum=0;
        for(unsigned k=0;k<n;k+=2) {
            unsigned both;
            __builtin_memcpy(&both,__builtin_assume_aligned(p+k,4),sizeof(both));
            bad|=rail_pair(both);
            // The largest valid half sum is 10*4094. A carry out
            // of either lane can only occur in a rejected window.
            sum+=both;
        }
        v[j]=(int)((sum&65535u)+(sum>>16))-(int)n*2048;
    }
    return bad;
}
