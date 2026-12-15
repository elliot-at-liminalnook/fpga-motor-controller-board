#pragma once
#include <array>

// Host-side contact hypothesis. It reads a sampled signal from the wall.
// It never reads a future contact, impact velocity, true stiffness or
// actual joint state when selecting the fallback reference.
struct HandStop {
    int policy=0,delay=0,at=-1;
    double scale=1.,threshold=0.,bias=0.,maximum=0.,withdraw=0.;
    double gain=1.,h=0.,e=0.,seen=0.,true_force=0.;
    std::array<double,20> queue{};
    servo::Target want_h{},want_e{};

    void setup(limb::Mechanism& m) {
        require(bool(std::cin>>policy>>scale>>m.barrier>>threshold>>gain>>bias>>maximum>>delay>>withdraw),
                "contact assumptions");
        require(policy>=0 && policy<=2 && scale>0. && scale<=1. && m.barrier>0. &&
                threshold>0. && maximum>=threshold && gain>=0. && delay>=0 &&
                delay<int(queue.size()) && withdraw>=0.,"bad contact settings");
    }
    void update(int j,const limb::Mechanism& arm,unsigned h_word,unsigned e_word,
                servo::Target& a,servo::Target& b) {
        const double depth=arm.body.height(arm.q)-arm.barrier;
        const double speed=arm.body.vertical(std::cos(arm.q.h),std::cos(arm.q.h+arm.q.e)).dot(arm.w);
        true_force=depth>0.?depth*arm.contact+std::max(0.,speed)*arm.damping:0.;
        // One 2 kHz position task. Only this quantized, delayed reading
        // and already delivered output encoders go to the response.
        int k=j/10,n=int(queue.size());
        double scaled=std::clamp(true_force*gain+bias,0.,maximum);
        queue[k%n]=std::round(scaled*20.)*.05;
        seen=queue[(k+n-delay)%n];
        if(policy && at<0 && seen>=threshold) {
            at=j;
            // This study stays within half a turn of the start.
            h=servo::quantum*servo::Controller::delta(uint16_t(h_word),0);
            e=servo::quantum*servo::Controller::delta(uint16_t(e_word),0);
        }
        if(at>=0) {
            // A positive withdrawal in metres reduces both joint targets
            // in their original 2:1 ratio using the initial Jacobian.
            double step=policy==2 ? withdraw/.48:0.;
            a={h-step,0.,0.,0.};
            b={e-step*.5,0.,0.,0.};
        } else {
            a={scale*a.q,scale*a.w,scale*a.a,0.};
            b={scale*b.q,scale*b.w,scale*b.a,0.};
        }
        want_h=a;want_e=b;
    }
    void emit(std::ostream& out,int frame) const {
        out<<" "<<frame<<" "<<true_force<<" "<<seen<<" "<<at<<" "<<want_h.q<<" "<<want_e.q;
    }
};
