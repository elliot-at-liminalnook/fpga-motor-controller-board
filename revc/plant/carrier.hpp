#pragma once
#include "permission.hpp"
#include "pins.hpp"
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>

namespace bench {
constexpr double pi=3.14159265358979323846;
constexpr double tick_s=1./36e6;
inline uint64_t line(bool x,uint64_t mask) { return x ? mask : 0; }
inline unsigned pwm_decode(uint64_t x) {
    unsigned g=0;
    for(unsigned i=0;i<12;i++) if (x & pins::pwm[i]) g|=1U<<i;
    return g;
}
inline uint16_t angle_word(double radians) {
    return uint16_t(std::lround(radians*(65536./(2*pi))));
}
inline int16_t amp_word(double amps) {
    return int16_t(std::clamp(std::nearbyint(amps*(32768./80.)),-32767.,32767.));
}
inline double word_amp(int16_t q) { return q*(80./32768.); }
inline uint32_t pack(int16_t a,int16_t b) {
    return uint16_t(a) | uint32_t(uint16_t(b))<<16;
}
template <typename T> inline uint16_t observed(const T& m,int index) {
    return uint16_t(m.observation[index/2]>>((index&1)*16));
}

// Test protocol. Compute the CRC by polynomial long division instead of
// mirroring the shift-register recurrence in the receiver.
inline uint32_t packet(uint16_t angle,uint8_t seq) {
    uint32_t w=uint32_t(angle)<<16 | uint32_t(seq)<<8;
    uint32_t r=w;
    for(int k=31;k>=8;k--) if (r&(1u<<k)) r^=0x107u<<(k-8);
    return w|r;
}
struct Encoder {
    unsigned ab=0;
    bool index=true, data=false, old_clock=true, bad_crc=false, stale=false;
    uint8_t tag=0;
    uint16_t joint=0;
    uint32_t bits=0;
    unsigned sent=32;
    void position(double rotor_rad,double joint_rad) {
        unsigned n=unsigned(std::lround(rotor_rad*(4096./(2*pi))))&4095u;
        // Repeat one four-state cycle at every line. Full-word Gray would
        // invert an A/B transition at every fourth edge.
        ab=((n&3)^((n&3)>>1));
        index=n==0;
        joint=angle_word(joint_rad);
    }
    void advance(bool clock) {
        if (old_clock && !clock) {
            if (sent==32) {
                if (!stale) ++tag;
                bits=packet(joint,tag)^unsigned(bad_crc);
                sent=0;
            }
            data=bool(bits>>31); bits<<=1; ++sent;
        }
        old_clock=clock;
    }
    uint64_t drive(unsigned axis) const {
        return line(ab&2,axis?pins::B_ENC_A:pins::A_ENC_A) |
               line(ab&1,axis?pins::B_ENC_B:pins::A_ENC_B) |
               line(index,axis?pins::B_ENC_Z:pins::A_ENC_Z) |
               line(data,axis?pins::B_ENC_D:pins::A_ENC_D);
    }
};
struct Bitstream {
    // Ideal density or an optional second-order error-feedback approximation.
    // The real modulator's internal state, idle tones and input noise differ.
    double q=.25, e1=0, e2=0;
    bool bit=false;
    unsigned clip_count=0;
    bool update(double voltage_mv,bool shaped=false) {
        double ratio=voltage_mv/64.;
        if (std::abs(ratio)>=1.) {
            q=.25; e1=e2=0;
            bit=(ratio>0) ^ ((++clip_count&127u)==0);
        } else if (shaped) {
            double input=std::clamp(ratio,-.98,.98);
            double v=input-2*e1+e2;
            bit=v>=0;
            e2=e1;
            e1=(bit?1.:-1.)-v;
        } else {
            q+=.5+.5*ratio;
            bit=q>=1.;
            q-=bit;
        }
        return bit;
    }
};
struct Carrier : Permission {
    Encoder enc[2];
    Bitstream sd[6];
    bool shaped=false;
    double sensor_mv[6]{};
    uint64_t broken_high=0, broken_low=0;
    uint64_t wire_sd=0;
    uint64_t scan=0, last_scan=0, old_pins=pins::SCAN_LOAD_SRC;
    unsigned gates=0, heartbeat=0;
    uint64_t force_scan=0;
    bool substitute_scan=false, configured=true;
    uint64_t read_status() const {
        const bool status[40]={
            PWM_IDLE,B_TOKEN,A_TOKEN,B_LIFE,A_LIFE,D2_PRESENT,D1_PRESENT,BRAKE_RAIL_OK,
            CURRENT_OK,HOT_OK,VOLT_OK,LOGIC_OK,REG_OK,AUX_OK,PG33,PG12,
            SECURED,configured,BW_BIAS_BAD,BV_BIAS_BAD,BU_BIAS_BAD,AW_BIAS_BAD,AV_BIAS_BAD,AU_BIAS_BAD,
            B_RUN,B_WD_OK,B_EXTERNAL,B_HELD,B_AUX_PWR_OK,B_PH_OK,B_DRV_OK,B_READY,
            A_RUN,A_WD_OK,A_EXTERNAL,A_HELD,A_AUX_PWR_OK,A_PH_OK,A_DRV_OK,A_READY};
        uint64_t result=0;
        for (int i=39;i>=0;i--) result=(result<<1)|unsigned(status[i]);
        return result;
    }
    uint64_t inputs() const {
        uint64_t w=wire_sd | enc[0].drive(0) | enc[1].drive(1) | line(scan&1,pins::SCAN_IN) |
            line(A_CLOSED,pins::READ_A_CLOSED) | line(B_CLOSED,pins::READ_B_CLOSED) |
            line(A_PUSH,pins::READ_A_PUSH) | line(B_PUSH,pins::READ_B_PUSH) |
            line(POR_OK,pins::READ_POR_OK) | line(GRANTED,pins::READ_GRANTED) |
            line(BOTH_OK,pins::READ_BOTH_OK) | line(WAITING,pins::READ_WAITING);
        return (w|broken_high)&~broken_low;
    }
    void step(uint64_t out) {
        using namespace pins;
        gates=pwm_decode(out);
        heartbeat=unsigned(bool(out&MOD_A_LIVE)) | (unsigned(bool(out&MOD_B_LIVE))<<1);
        A_REL_CMD=out&MOD_A_REL_CMD; B_REL_CMD=out&MOD_B_REL_CMD;
        Permission::step(heartbeat,gates,out&MOD_ARM_REQ);
        if ((out&~old_pins)&SAMPLE_CLK) {
            wire_sd=0;
            for (int i=0;i<6;i++)
                wire_sd|=line(sd[i].update(sensor_mv[i],shaped),sensor[i]);
        }
        enc[0].advance(out&A_SSI);
        enc[1].advance(out&B_SSI);
        if (!(out&SCAN_LOAD_SRC))
            last_scan=scan=substitute_scan?force_scan:read_status();
        else if ((out&~old_pins)&MOD_SCAN_CLK_SRC) scan>>=1;
        old_pins=out;
    }
};
} // namespace bench
