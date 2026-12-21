/* Deliberately distort the two transfers in a disposable physical model.
   Parameter changes occur on individual samples. A zero factor means the
   output has returned to its center code. Only this fixture can set them. */
#pragma once
namespace gain_event {
static thread_local const double *table;
static thread_local unsigned length;
static thread_local unsigned active;
// ABI input points into the experiment-owned gain trajectory.
extern "C" void pattern(const double *a,unsigned count,unsigned mode) {
    table=a;length=count;active=mode;
}
static int value(int code,unsigned i) {
    rotation::need(i<length && table,"injection sequence exhausted");
    const double v=table[i];
    rotation::need(v>=0. && v<=1.5,"invalid injected value");
    return int(std::clamp(std::round(code*v),-2048.,2047.));
}
static void inject(unsigned frame,unsigned sample,int *front) {
    unsigned n=75*frame+sample;
    int *out=&evidence::port.channels[6*n];
    for(int j=0;j<3;j++) {
        if(active&1u)out[j]=front[j]=value(front[j],n);
        if(active&2u)out[j+3]=value(out[j+3],n);
    }
}
}
