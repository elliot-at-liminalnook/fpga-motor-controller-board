#pragma once
/* Disposable measurement ports on the offline plant, no return path to
   the primary control. The electronic comparator receives integral codes
   only. Keep the physics and failure injections separate from that API. */
namespace evidence {
using namespace rotation;
struct Port {
    field::Filter secondary;
    Converter meter;
    int *channels;
    double *prepared;
    unsigned available,done;
    void take(int frame,int sample,const int *u) {
        need(frame>=0 && sample>=0 && sample<75 && (unsigned)frame<available,"range");
        int *out=&channels[(frame*75+sample)*6];
        for(int j=0;j<3;j++) {
            out[j]=u[j];
            out[j+3]=meter.code(secondary.y[j],j);
        }
    }
    void write(unsigned row, double angle, double flux, double primary) {
        need(row==done && row<available*3,"pulse order");
        prepared[3*row]=angle;prepared[3*row+1]=flux;prepared[3*row+2]=primary;
        done++;
    }
};
static thread_local Port port;
extern "C" int tap_reads(int *output,double *planned,unsigned frames,const double *t,
                         unsigned long long seed) {
    if(!output || !planned || frames==0 || frames>100000 || !t)return 0;
    if(!(t[0]>=0. && t[0]<5. && t[1]>.01 && t[1]<=8. && t[2]>.01 &&
         t[2]<2. && std::abs(t[1]-t[2])>.001 && t[3]>.1 && t[3]<500. &&
         t[4]>=0. && t[4]<100.))return 0;
    port.secondary={t[0]*1.e-6,t[1]*1.e-6,t[2]*1.e-6};
    port.secondary.check();
    port.meter=Converter{};
    port.meter.full=t[3];port.meter.white=t[4];port.meter.state=seed;
    for(int j=0;j<3;j++) {
        port.meter.gain[j]=t[5+j];port.meter.bias[j]=t[8+j];
    }
    port.channels=output;port.prepared=planned;
    port.available=frames;port.done=0;
    return 1;
}
extern "C" unsigned tapped() {return port.done;}
}
