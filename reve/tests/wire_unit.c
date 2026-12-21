#include "../controller/angle.h"
#include <assert.h>
#include <limits.h>

/* Reject invalid captures without overwriting the previous good record. */
int main(void) {
    _Static_assert(UINT_MAX==4294967295u,"32-bit serial and time");
    const uint8_t check_text[]="123456789";
    assert(e_angle_crc(check_text,9)==0xf4);
    EAngleWord word;
    uint8_t example[]={0xab,0x61};
    assert(!e_angle_decode(EA_AMT14,example,2,&word) && word.turn==8619*4 && word.bits==14);
    assert(!e_angle_decode(EA_AMT12,example,2,&word) && word.turn==2154*16 && word.bits==12);
    assert(!e_angle_decode(EA_OA_SIMPLE,example,2,&word) && word.turn==8619*4 && word.bits==12);
    assert(e_angle_decode(EA_OA_FULL,example,2,&word)==EA_LENGTH && word.bits==0);
    uint8_t zero[]={0,0};
    assert(!e_angle_decode(EA_AS5047,zero,2,&word) && word.turn==0);
    assert(e_angle_decode(EA_AMT14,zero,2,&word)==EA_INTEGRITY);
    uint8_t bad[]={0xc0,0};
    assert(e_angle_decode(EA_AS5047,bad,2,&word)==EA_DIAGNOSTIC);
    assert(e_angle_decode(0,bad,2,&word)==EA_FORMAT);
    uint8_t full[]={0xfe,0x4f,0xff,0xab,0};
    full[4]=(uint8_t)e_angle_crc(full,4);
    assert(e_angle_decode(EA_OA_FULL,full,5,&word)==EA_DIAGNOSTIC);
    full[1]=0x1f;full[4]=(uint8_t)e_angle_crc(full,4);
    assert(e_angle_decode(EA_OA_FULL,full,5,&word)==EA_FORMAT);
    full[1]=0x0f;full[4]=(uint8_t)e_angle_crc(full,4);
    assert(!e_angle_decode(EA_OA_FULL,full,5,&word));
    assert(word.bits==12 && word.turn==4094*16 && word.thermistor==0xabff && word.temperature_present);
    EAngleArrival a={EA_AS5047,UINT_MAX,UINT_MAX-20u,UINT_MAX-15u,2,0,{0x3f,0xff}};
    EAngleHistory h={0};
    assert(!e_angle_push(&h,&a,EA_AS5047,a.received+2,9,55,256));
    assert(h.valid && h.last.turn==65532u);
    assert(e_angle_push(&h,&a,EA_AS5047,a.received+2,9,55,256)==EA_ORDER);
    a.data[0]=a.data[1]=0;
    ++a.serial; a.capture+=50; a.received+=50;
    assert(!e_angle_push(&h,&a,EA_AS5047,a.received+2,9,55,256));
    assert(h.when==29u && h.last.turn==0u && h.serial==0);
    ++a.serial; a.capture+=50; a.received+=50;
    a.data[0]=3;
    assert(e_angle_push(&h,&a,EA_AS5047,a.received,9,55,256)==EA_RATE);
    a.data[0]=0;
    assert(e_angle_push(&h,&a,EA_AS5047,a.received+5,9,55,256)==EA_TIME);
    assert(e_angle_push(&h,&a,EA_AS5047,a.capture+1,9,55,256)==EA_TIME);
    assert(e_angle_push(&h,&a,EA_AS5047,a.received,9,45,256)==EA_TIME);
    assert(e_angle_push(&h,&a,EA_AMT14,a.received,9,55,256)==EA_PORT);
    assert(e_angle_push(&h,0,EA_AS5047,a.received,9,55,256)==EA_MISSING);
    a.bus_error=1;
    assert(e_angle_push(&h,&a,EA_AS5047,a.received,9,55,256)==EA_PORT);
    assert(h.when==29u && h.last.turn==0u && h.serial==0);
    a.bus_error=0;
    /* Legitimate rest and identical stale samples are indistinguishable. */
    assert(e_angle_push(&h,&a,EA_AS5047,a.received,9,55,256)==EA_GOOD);
    return 0;
}
