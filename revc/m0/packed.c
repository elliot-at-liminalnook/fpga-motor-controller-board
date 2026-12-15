// A window has two phase streams and one reference stream. The sum of
// thirteen valid 12-bit codes fits within each 16-bit lane. Contents of
// rejected windows are ignored by the caller.
typedef struct {
    unsigned cycle, flags;
    unsigned short adc[75];
} Bank;
typedef struct {
    unsigned cycle,bad,a,b,zero;
} Reduction;

static inline __attribute__((always_inline)) unsigned rail_bits(unsigned x) {
    // Nonzero high nibble, borrow from zero, carry from 4095. A carry
    // across halves requires an invalid low code that already rejects.
    return x|(x-0x00010001u)|(x+0x00010001u);
}
static inline __attribute__((always_inline)) unsigned group_sum(
        const unsigned short *raw,unsigned count,unsigned *flags) {
    unsigned sum=0,high=0;
    for(unsigned k=0;k<count;++k) {
        unsigned x;
        __builtin_memcpy(&x,__builtin_assume_aligned(raw+2*k,4),sizeof(x));
        high|=rail_bits(x);
        sum+=x;
    }
    *flags|=high;
    return sum;
}
void reduce(const Bank* src,Reduction* dst) {
    unsigned flags=0;
    unsigned a=group_sum(src->adc,12,&flags);
    unsigned b=group_sum(src->adc+24,13,&flags);
    unsigned z=group_sum(src->adc+50,12,&flags);
    unsigned last=src->adc[74];
    dst->cycle=src->cycle;
    // Test the two high nibbles once for all 37 words.
    dst->bad=(src->flags^3u)|(flags&0xf000f000u)|(last-1u>=4094u);
    dst->a=(a&65535u)+(b&65535u);
    dst->b=(a>>16)+(b>>16);
    dst->zero=(z&65535u)+(z>>16)+last;
}
