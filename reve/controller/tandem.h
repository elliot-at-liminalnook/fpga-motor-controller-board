#ifndef REVE_TANDEM_H
#define REVE_TANDEM_H
/* Rigid rack test case. An independently supervised veto may latch a
   disagreement. This function cannot assert permission or carry a load.
   Inputs observed at the same local time within the declared uncertainty.
   The loader must identify a 6..16:1 transmission before use. */
typedef struct {
    unsigned n,valid,word,reported_us,shaft_us;
    int output_um;
} ETCapture;
typedef struct {
    unsigned sequence,last,repeat,error;
    int position,fraction,old[4],encoder[4],error_um,recent_um,previous_scale;
} ETandem;
enum { ED_INPUT=1,ED_CLOCK=2,ED_CONFIG=4,ED_STATE=8,ED_SPEED=16,ED_LAG=32,ED_ZERO=64 };
static inline int ed_pos(int x){return x<0?-x:x;}
static inline unsigned ed_compare(ETandem *s,int scale_q12,const ETCapture *x){
    if(!s)return ED_STATE;
    if(s->error)return s->error;
    if(!x || x->valid!=1u || x->word>=16384u ||
          x->output_um< -5000 || x->output_um>65000)return s->error=ED_INPUT;
    if(x->n!=s->sequence || s->sequence>=0xfffffffeu ||
          x->reported_us<440u || x->reported_us>560u ||
          x->shaft_us<440u || x->shaft_us>560u)return s->error=ED_CLOCK;
    if(scale_q12< -40000 || scale_q12>40000 || ed_pos(scale_q12)<12000 ||
          (s->sequence && scale_q12!=s->previous_scale))return s->error=ED_CONFIG;
    unsigned slot=s->sequence&3u;
    if(s->position< -100000 || s->position>100000 || s->fraction< -4095 || s->fraction>4095 || s->last>=16384u ||
          s->repeat>1u || s->old[slot]< -5000 || s->old[slot]>65000 ||
          s->encoder[slot]< -100000 || s->encoder[slot]>100000)return s->error=ED_STATE;
    if(!s->sequence && ed_pos(x->output_um)>200)return s->error=ED_ZERO;
    int counts=s->sequence?((int)x->word-(int)s->last):0;
    if(counts>8191)counts-=16384;
    if(counts< -8192)counts+=16384;
    // At most 1500 counts per 0.5 ms. An input far beyond the motion
    // envelope cannot be unwrapped uniquely. A whole lost turn is invisible.
    if(ed_pos(counts)>1500)return s->error=ED_SPEED;
    int correction=s->fraction+counts*scale_q12;
    int a=s->position+correction/4096;
    s->fraction=correction%4096;
    if(ed_pos(a)>100000)return s->error=ED_SPEED;
    int b=x->output_um;
    int da=a-s->encoder[slot],db=b-s->old[slot];
    s->position=a;
    s->error_um=b-a;
    s->recent_um=db-da;
    int bad=ed_pos(b-a)>280+ed_pos(a)/25 ||
             (s->sequence>=4u && ed_pos(db-da)>240+ed_pos(da)/25);
    s->last=x->word;s->old[slot]=b;s->encoder[slot]=a;
    s->sequence++;s->previous_scale=scale_q12;
    if(bad && s->repeat)return s->error=ED_LAG;
    s->repeat=bad?1u:0u;
    return 0;
}
#endif
