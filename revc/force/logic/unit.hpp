#pragma once
#include "Vforce_current.h"

// Simulation adapter. Each axis has independent registers and self-test.
// The caller delivers the same conversion groups as to the C regulator.
// No pin interface, shared arbitration or independent stop is implied.
namespace touch {

struct Clocked {
    Vforce_current m;
    void tick() {
        m.clk=0; m.eval();
        m.clk=1; m.eval();
    }
    Clocked() {
        m.rst=1; m.hold=1; m.start=0;
        m.feed_window=m.strobe=m.center=m.nearest=m.slot=m.physical=0;
        m.sample_u=m.sample_v=m.sample_w=m.second_u=m.second_v=2048;
        m.ia=m.ib=m.ic=m.angle=m.angle_out=m.id_ref=m.iq_ref=0;
        m.kp=m.ki=m.open=m.ff=m.vd_set=0;
        for(int j=0;j<5;++j) tick();
        m.rst=0;
        for(int j=0;j<40;++j) tick();
        require(m.mul_checked && !m.mul_bad && !m.done,"multiplier startup");
    }
    ~Clocked() {m.final();}
    void update() {
        m.hold=0;
        m.start=!m.feed_window;
        tick();
        m.start=0;
        unsigned n=0;
        while(!m.done && n<70) {
            tick();
            ++n;
        }
        require(n==66 && m.done && m.mul_checked && !m.mul_bad,"RTL timing or arithmetic self-check");
        require(m.cmp_a<=900 && m.cmp_b<=900 && m.cmp_c<=900,"RTL compare");
    }

    void push(unsigned slot,const unsigned short* row) {
        m.slot=slot;
        m.sample_u=row[0];
        m.sample_v=row[1];
        m.sample_w=row[2];
        m.second_u=row[3];
        m.second_v=row[4];
        m.strobe=1;
        tick();
        m.strobe=0;
    }

    bool feed(const Loop& c,const original::Measurements& u,const int* check) {
        m.feed_window=1;
        m.center=int(c.clarke_center);
        m.nearest=int(c.nearest);
        m.physical=int(c.physical_adc);
        m.angle=u.angle;
        m.hold=0;
        // Leave the previous computation's done state before presenting
        // a new buffer. The fixture omits the remaining idle clocks.
        if(m.done) tick();
        for(int j=0;j<6;++j)push(j,u.raw[j]);
        unsigned n=0;
        while(!m.ready && !m.fault && n<23){tick();++n;}
        if(m.fault)return false;
        require(n==21 && m.ready,"sample accumulator timing");
        require(int16_t(m.word_u)==check[0] && int16_t(m.word_v)==check[1] &&
                int16_t(m.word_w)==check[2] &&
                unsigned(m.turn_out)==((u.angle+(c.nearest ? 32u : 0u))&65535u),
                "current preparation disagreement");
        return true;
    }

    template<class Drive>
    void run(const Loop& c,const original::Settings& s,const original::Measurements& u,Drive& out) {
        require(c.drive && !c.droop && !c.voltage && c.initial==0. && c.cap<c.span,
                "unsupported current law in RTL comparison");
        if(out.stop) {
            m.hold=1;
            out.q=out.d=0.;
            out.pwm.fill(0.);
            return;
        }
        int currents[3]={};
        for(unsigned i=0;i<s.n;++i) for(unsigned j=0;j<3;++j)
            currents[j]+=int(u.raw[i][j])-2048;
        // 80% of a signed 12-bit converter, re-expressed in signed Q15.
        int numerator=2*currents[0]-currents[1]-currents[2];
        const double unit_count=c.physical_adc ? 22. : 20.;
        for(int& x:currents) x=int(std::lround(clamp(x*unit_count/s.n,-32768.,32767.)));
        if(c.clarke_center)
            currents[0]=int(std::lround(clamp(numerator*unit_count/(3.*s.n),-32768.,32767.)));
        if(c.clarke_center || c.nearest || c.physical_adc) {
            require(s.n==6,"buffer mode requires six simultaneous groups");
            if(!feed(c,u,currents)) {
                out.stop|=128;
                out.q=out.d=0.;
                out.pwm.fill(0.);
                m.hold=1;
                return;
            }
        } else {
            m.ia=currents[0];
            m.ib=currents[1];
            m.ic=currents[2];
            m.angle=m.angle_out=u.angle;
        }
        m.iq_ref=int(std::lround(clamp(u.request_uA*1.e-6,-c.cap,c.cap)*32768./c.span));
        // Core multiplier uses floor(900/sqrt(3)) = 519.
        double unit=c.bus*519./(900.*c.span);
        long kp=std::lround(s.kp*4096./unit);
        long ki=std::lround(s.ki*32768./unit);
        require(kp>0 && kp<=32767 && ki>0 && ki<=32767,"RTL gains");
        m.kp=kp; m.ki=ki;
        update();
        out.q=int16_t(m.iq)*(c.span/32768.);
        out.d=int16_t(m.id)*(c.span/32768.);
        const unsigned cycles=unsigned(c.carrier);
        require(cycles && cycles<=5 && !(900%cycles),"carrier scale");
        const unsigned half=900/cycles, floor=(72+cycles-1)/cycles*cycles;
        const unsigned cmp[]={m.cmp_a,m.cmp_b,m.cmp_c};
        out.distributed=true;
        for(unsigned i=0;i<3;++i) {
            // The per-period exposure is exact for an unbroken frame of
            // equal length carrier cycles, including the floor at each rail.
            unsigned level=clamp(cmp[i],floor,900-floor);
            out.pwm[i]=level/900.;
            unsigned left=0;
            for(unsigned j=0;j<cycles;++j) {
                left+=level;
                out.commands[j][i]=(left/cycles)/double(half);
                left%=cycles;
            }
            require(!left,"PWM frame not balanced");
        }
    }
};
} // namespace touch
