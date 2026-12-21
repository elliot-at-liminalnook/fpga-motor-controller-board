#ifndef E_DISPATCH_CASE_H
#define E_DISPATCH_CASE_H
#include "../controller/dispatch.h"
#include "../controller/linearize.h"

enum { ECASE_BLOCK, ECASE_ANGLE, ECASE_STEP, ECASE_RAW, ECASE_MAPPED };

typedef struct {
    EProgram p;
    ECorrection codes;
} AxisConfig;

typedef struct {
    EMessage m;
    unsigned task,slot;
    unsigned short raw[25][3];
} AxisCall;

typedef struct {
    unsigned status;
    EApplied result;
    EIntegral reduced;
} AxisReport;

static inline void snapshot(const AxisConfig *d,const AxisCall *in,EMachine *s,AxisReport *a) {
    const EProgram *p=&d->p;
    EApplied *y=&a->result;
    switch(in->task) {
        case ECASE_BLOCK:a->status=e_three(p,&in->m,s,y);return;
        case ECASE_ANGLE:a->status=e_angle_work(p,&in->m,s,y);return;
        case ECASE_STEP:a->status=e_one(p,&in->m,in->slot,s,y);return;
        case ECASE_RAW:
        case ECASE_MAPPED: {
            ECalibration cal=p->cycle.cal;
            EIntegral *z=&a->reduced;
            e_begin(z);
            cal.count=25;
            cal.rail=in->task==ECASE_RAW?2048:65536;
            for(unsigned k=0;k<25u;k++) {
                int lane[3];
                for(unsigned j=0;j<3;j++) {
                    int value=(int)in->raw[k][j]-2048;
                    lane[j]=in->task==ECASE_RAW ? value:e_correct(&d->codes,j,value);
                }
                e_measure(z,&cal,lane);
            }
            a->status=z->clip;return;
        }
        default:a->status=e_abort(s,y,E_PROFILE);
    }
}
#endif
