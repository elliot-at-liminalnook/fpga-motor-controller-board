/* SPDX-License-Identifier: MIT
 * ABI smoke adapter and worked example. A deliberately simple textbook PI
 * current loop. NOT a competitor and NOT a result: it checks the bench. */
#include <math.h>
#include <string.h>
#include "bm_api.h"
static bm_board B; static bm_config C; static bm_cmd K; static bm_tele T;
static double Id, Iq, wprev, thprev, w, age, bias; static int have, planted_sign, open_duty, show, latch; static double dphase, ovq, ovd;
static void board(bm_board *b) { /* invented round numbers */
  *b = (bm_board){.pwm_hz=30000,.control_halves=2,.latch_halves=2,.sample_offset_s=0,.shunt_ohm=.0005,.csa_gain=20,.adc_vref=3.3,.csa_bias_v=1.65,
    .adc_bits=12,.current_channels=3,.vbus_scale=20,.deadtime_s=0,.max_duty=.95,.low_side_sense=0}; }
static int init(const bm_board *b, const bm_config *c) { B=*b; C=*c; memset(&K,0,sizeof K); Id=Iq=w=0; have=0; age=1e9; return 0; }
static int command(const bm_cmd *k) { if (k->mode>BM_TORQUE) return -1; K=*k; age=0; if (k->mode==BM_TORQUE) K.iq_a=k->torque_nm/C.kt_nm_a; return 0; }
static int step(const bm_obs *o, bm_out *u) {
  const double tick=B.control_halves*.5/B.pwm_hz, S=sqrt(3.)/2; memset(u,0,sizeof *u); age+=tick;
  double k=B.adc_vref/ldexp(1,B.adc_bits)/(B.shunt_ohm*B.csa_gain), i[3]; int v=C.phase_swap?2:1, q=3-v;
  i[0]=(o->adc_i[0]-C.adc_offset_code[0])*k; i[1]=(o->adc_i[v]-C.adc_offset_code[v])*k; i[2]=B.current_channels==3?(o->adc_i[q]-C.adc_offset_code[q])*k:-i[0]-i[1];
  double th=C.enc_sign*6.283185307179586*(o->enc+.5)/C.enc_cpr, d=have?remainder(th-thprev,6.283185307179586)/tick:0; thprev=th; w+=.1*(d-w); have=1;
  double e=C.pole_pairs*th+C.enc_elec_offset_rad+dphase, we=C.pole_pairs*w, vb=o->adc_vbus*B.adc_vref/ldexp(1,B.adc_bits)*B.vbus_scale;
  double a=(2*i[0]-i[1]-i[2])/3, b=(i[1]-i[2])/sqrt(3.), c=cos(e), s=sin(e), id=c*a+s*b, iq=c*b-s*a; T.id_a=id; T.iq_a=iq; T.vbus_v=vb; T.vel_rad_s=w;
  if (show==1) { T.id_a=o->aux; T.iq_a=o->enc2; } /* bench test only: expose the optional words */
  if (show==2) { T.id_a=o->enc; T.iq_a=o->enc_ok; } if (show==3) T.iq_a=o->adc_v_ok?fmax(o->adc_v[0],fmax(o->adc_v[1],o->adc_v[2])):-1; if (show==4) T.iq_a=o->adc_i[0];
  u->latch_halves=latch;
  if (K.mode==BM_STOP || age>C.watchdog_s) { Id=Iq=0; return 0; }
  double kp=6.283185307179586*C.current_bw_hz*C.l_h, ki=6.283185307179586*C.current_bw_hz*C.r_ohm*tick; if (planted_sign) iq=-iq;
  double vd=kp*(K.id_a-id)+Id-we*C.l_h*K.iq_a, vq=kp*(K.iq_a-iq)+Iq+we*(C.flux_wb+C.l_h*K.id_a), lim=(B.max_duty-.5)*2/sqrt(3.)*vb, m=hypot(vd,vq);
  if (m>lim) { vd*=lim/m; vq*=lim/m; } else { Id+=ki*(K.id_a-id); Iq+=ki*(K.iq_a-iq); }
  if (open_duty) { vd=ovd; vq=ovq; }
  e+=we*(B.sample_offset_s<0?-B.sample_offset_s:0)+we*(B.latch_halves+.5*B.control_halves)*.5/B.pwm_hz; c=cos(e); s=sin(e); a=(c*vd-s*vq)/vb; b=(s*vd+c*vq)/vb;
  double p[3]={a,-.5*a+S*b,-.5*a-S*b}, hi=fmax(p[0],fmax(p[1],p[2])), lo=fmin(p[0],fmin(p[1],p[2])), z=.5-.5*(hi+lo);
  u->duty[0]=p[0]+z; u->duty[v]=p[1]+z; u->duty[q]=p[2]+z; u->enable=1; return 0; }
static void tele(bm_tele *t) { *t=T; t->mode=K.mode; }
static int option(const char *k, double v) { if (!strcmp(k,"planted_sign")) { planted_sign=v!=0; return 0; } if (!strcmp(k,"planted_phase_rad")) { dphase=v; return 0; }
  if (!strcmp(k,"show_optional")) { show=v!=0; return 0; }
  if (!strcmp(k,"show_enc")) { show=2; return 0; } if (!strcmp(k,"show_volts")) { show=3; return 0; } if (!strcmp(k,"show_adc0")) { show=4; return 0; } if (!strcmp(k,"latch")) { latch=(int)v; return 0; }
  if (!strcmp(k,"open_vq")) { open_duty=1; ovq=v; return 0; } if (!strcmp(k,"open_vd")) { open_duty=1; ovd=v; return 0; } return -1; }
static const bm_api A={BM_ABI,"smoke","project-code","bench/smoke_adapter.c","MIT",board,init,command,step,tele,option};
const bm_api *bm_get_api(void) { (void)bias; (void)wprev; return &A; }
