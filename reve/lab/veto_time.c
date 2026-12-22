#include <stdint.h>
#ifndef UINT32_MAX
#define UINT32_MAX __UINT32_MAX__
#define UINT64_MAX __UINT64_MAX__
#endif
#include "../controller/land_check.h"
#include "../controller/rack.h"
typedef struct {
    EYCheck position;
    EXRack travel;
} Paired;
typedef struct {
    EGTour renewal;
    EVFrame reading;
    unsigned tick,word,beam,external;
    int32_t raw,applied;
} Signals;
typedef struct { unsigned reason,optical; } Trip;
_Static_assert(sizeof(Signals)==168,"test input");
_Static_assert(sizeof(Paired)==192,"test state");
void entry(const unsigned *profile,const Signals *in,Paired *p,Trip *out){
    (void)profile;
    unsigned j=in->tick;
    EYRead x={j,j%10u?0:&in->renewal,j%10u?0:&in->reading,in->raw,in->applied,in->external};
    out->reason=ey_reject(&p->position,&x);
    out->optical=ex_compare(&p->travel,j,1,in->word,in->beam,250,240);
}

#if defined(__arm__)
/* Clang emits two signed 64-bit divisions. This isolated harness has
   no runtime library. Supply the quotient in r0:r1 and signed remainder
   in r2:r3 for just these arguments. Never link as a general runtime.
   4 base-1024 digits suffice for the proven < 2^40 numerators.
   Each word to divide is below 249000*1024 < 2^28. */
__attribute__((noinline,used))
int64_t leg_divide(int64_t value,unsigned denominator,int32_t *rem){
    uint64_t v=value<0?0u-(uint64_t)value:(uint64_t)value;
    if(v>=(1ull<<40)||(denominator!=5 && denominator!=249000))__builtin_trap();
    unsigned r=0;
    uint64_t q=0;
    for(int j=30;j>=0;j-=10){
        unsigned a=(r<<10)|((v>>j)&1023u);
        unsigned b=a/denominator;
        r=a-b*denominator;
        q=(q<<10)|b;
    }
    *rem=value<0?-(int32_t)r:(int32_t)r;
    return value<0?-(int64_t)q:(int64_t)q;
}
__attribute__((naked,used)) void __aeabi_ldivmod(void){
    __asm__ volatile(
        "cmp r3,#0\n"
        "bne 1f\n"
        "push {r4,lr}\n"
        "sub sp,#8\n"
        "mov r3,sp\n"
        "bl leg_divide\n"
        "ldr r2,[sp]\n"
        "asrs r3,r2,#31\n"
        "add sp,#8\n"
        "pop {r4,pc}\n"
        "1: udf #0\n");
}
#endif
