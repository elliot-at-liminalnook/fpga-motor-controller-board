// Offline candidate for 3 centered carriers per update. Time is in counts
// of a 1400-count half-period with 12 fractional bits, on the high leg.
// The caller must suppress drive whenever permission is absent or the
// return is zero. A zero placeholder is not a command to drive the lows.
#ifndef REVC_CARRY_H
#define REVC_CARRY_H

enum { ticks_min=112, ticks_max=1288, ticks_unit=4096 };
typedef struct { int remainder[3]; unsigned mode; } Carry;
typedef struct { unsigned width[3][3]; } Sequence;

static inline unsigned voltage_counts(Carry *s, unsigned permission,
                                      unsigned mode, const unsigned value[3],
                                      Sequence *out) {
    unsigned bad=(permission!=1u) | ((mode!=1u) & (mode!=3u)) |
                 ((s->mode!=0u) & (s->mode!=mode));
    for(unsigned j=0;j<3;++j) {
        bad |= value[j] < ticks_min*ticks_unit || value[j] > ticks_max*ticks_unit;
        bad |= s->remainder[j] < -ticks_unit/2 || s->remainder[j] >= ticks_unit/2;
        bad |= s->mode==0u && s->remainder[j]!=0;
    }
    if (bad) {
        s->mode=0;
        for(unsigned j=0;j<3;++j) {
            s->remainder[j]=0;
            for(unsigned k=0;k<3;++k)out->width[k][j]=0;
        }
        return 0;
    }
    s->mode=mode;
    for(unsigned j=0;j<3;++j) {
        // With bounded inputs sum lies in [456704, 15828991].
        int sum=(int)(mode*value[j])+s->remainder[j];
        unsigned count=(unsigned)(sum+ticks_unit/2)/ticks_unit;
        s->remainder[j]=sum-(int)(count*ticks_unit);
        unsigned edge=mode==3u ? (count+1u)/3u : count;
        out->width[0][j]=edge;
        out->width[1][j]=mode==3u ? count-2u*edge : count;
        out->width[2][j]=edge;
    }
    return 1;
}
#endif
