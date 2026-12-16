// Local verification only. The clocked source replaces the current law,
// retaining the force bench, sensor stream, load and auxiliary limits.
#include "../bench/bench.cpp"

extern "C" int clocks(int n,int ni,const double* input,int no,double* output,
                      char* reason,unsigned limit) {
    try {
        using touch::require;
        require(n>0 && n<=1000000 && ni==9 && no==9,"clocked test dimensions");
        touch::Clocked logic;
        auto& m=logic.m;
        for(int j=0;j<n;++j) {
            const double* data=input+j*ni;
            for(int k=0;k<ni;++k)
                require(touch::whole(data[k],(k==3 || k==4)?0:-32768,
                          (k==3 || k==4)?65535:32767),"word out of range");
            m.ia=int(data[0]);m.ib=int(data[1]);m.ic=int(data[2]);
            m.angle=int(data[3]);m.angle_out=int(data[4]);
            m.iq_ref=int(data[5]);m.kp=int(data[6]);m.ki=int(data[7]);m.ff=int(data[8]);
            logic.update();
            double* out=output+j*no;
            out[0]=int16_t(m.iq);out[1]=int16_t(m.id);
            out[2]=int16_t(m.vq);out[3]=int16_t(m.vd);
            out[4]=m.cmp_a;out[5]=m.cmp_b;out[6]=m.cmp_c;
            out[7]=m.mul_checked;out[8]=m.mul_bad;
        }
        return 0;
    } catch(const std::exception& e) {
        std::snprintf(reason,limit,"%s",e.what());
        return 1;
    }
}
