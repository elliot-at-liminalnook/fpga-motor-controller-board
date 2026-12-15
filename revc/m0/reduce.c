// Read the ADC banks at the end of local sampling. The report from the
// motor CPU can still be in flight. Carry a window identity through both
// stages. Each reduction starts with an independently latched epoch.
typedef struct {
    unsigned cycle, flags;
    unsigned short adc[75];
} Bank;

typedef struct {
    unsigned cycle,bad,a,b,zero;
} Reduction;

static inline __attribute__((always_inline)) unsigned reduce_group(
        const unsigned short* samples,unsigned count,unsigned* invalid) {
    unsigned total=0,bad=0;
    for(unsigned i=0;i<count;++i) {
        unsigned word;
        __builtin_memcpy(&word,__builtin_assume_aligned(samples+2*i,4),sizeof(word));
        bad|=(word&0xf000f000u)|((word-0x00010001u)&0x80008000u)
            |((word+0x00010001u)&0x10001000u);
        total+=word;
    }
    *invalid|=bad;
    return total;
}
void reduce(const Bank* input,Reduction* output) {
    unsigned error=input->flags^3u;
    unsigned first=reduce_group(input->adc,12,&error);
    unsigned second=reduce_group(input->adc+24,13,&error);
    unsigned middle=reduce_group(input->adc+50,12,&error);
    unsigned last=input->adc[74];
    output->cycle=input->cycle;
    output->bad=error|(last-1u>=4094u);
    output->a=(first&65535u)+(second&65535u);
    output->b=(first>>16)+(second>>16);
    output->zero=(middle&65535u)+(middle>>16)+last;
}
