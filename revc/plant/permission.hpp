#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <stdexcept>

// One step per 36 MHz board clock period, even when the FPGA stops.
namespace bench {
constexpr double ns_per_tick=1000./36.;
struct Logic {
    #include "permission.inc"
    void valid_inputs() {
        AUX_OK=LOGIC_OK=REG_OK=BRAKE_RAIL_OK=VOLT_OK=PG12=PG33=POR_OK=true;
        MOD_DONE=CURRENT_OK=HOT_OK=A_EXTERNAL=B_EXTERNAL=true;
        A_HELD=B_HELD=D1_PRESENT=D2_PRESENT=true;
        A_AUX_PWR_OK=B_AUX_PWR_OK=A_PH_OK=B_PH_OK=true;
        A_DRV_OK=B_DRV_OK=A_READY=B_READY=true;
    }
    void pwm(unsigned g) {
        AU_PWML=g&1; AV_PWML=g&2; AW_PWML=g&4;
        AU_PWMH=g&8; AV_PWMH=g&16; AW_PWMH=g&32;
        BU_PWML=g&64; BV_PWML=g&128; BW_PWML=g&256;
        BU_PWMH=g&512; BV_PWMH=g&1024; BW_PWMH=g&2048;
    }
};
// Voltages as fractions of logic supply. Inputs and outputs are ideal
// sources except for the fitted resistors. Leakage, contact resistance,
// line capacitance and gate propagation are not represented here.
struct RC {
    double voltage=0;
    bool high=false;
    bool update(double target,double k,double rising=.57,double falling=.31) {
        voltage+=(target-voltage)*k;
        if (high && voltage<falling) high=false;
        else if (!high && voltage>rising) high=true;
        return high;
    }
    static double step(double ns) { return -std::expm1(-ns_per_tick/ns); }
    template<int pf> bool contact(bool closed) {
        constexpr double top=660., bottom=4700.;
        static const double on=step((top*bottom/(top+bottom))*pf*.001);
        static const double off=step(bottom*pf*.001);
        return update(closed ? bottom/(top+bottom) : 0.,closed?on:off);
    }
};
struct Watch {
    unsigned remain=0;
    bool old=false;
    bool tick(bool signal,bool power,unsigned duration) {
        if (!power) remain=0;
        else if (signal && !old) remain=duration;
        else if (remain) --remain;
        old=signal;
        return remain!=0;
    }
};
struct Permission : Logic {
    // 15 nF, 10 kohm, trial coefficient 0.98. No guaranteed tolerance.
    unsigned wd_ticks=147*36;
    unsigned close=0, key=0, external=3, supported=3;
    RC contact[2], button[2], partner[2], hold[2], proof[2], request[2];
    Watch watch[2];
    double test_k=RC::step(4.7e6), arm_k=RC::step(10000.);
    double high_trip=.55, low_trip=.31;
    Permission() {
        valid_inputs();
        A_EXTERNAL=B_EXTERNAL=A_HELD=B_HELD=false;
        settle();
    }
    void step(unsigned heartbeat,unsigned gates,bool arm) {
        A_WD_OK=watch[0].tick(heartbeat&1,POR_OK,wd_ticks);
        B_WD_OK=watch[1].tick(heartbeat&2,POR_OK,wd_ticks);
        A_STOP=contact[0].contact<1000>(close&1);
        B_STOP=contact[1].contact<1000>(close&2);
        A_KEY=button[0].contact<1000000>(key&1);
        B_KEY=button[1].contact<1000000>(key&2);
        A_EXTERNAL=partner[0].contact<1000>(external&1);
        B_EXTERNAL=partner[1].contact<1000>(external&2);
        A_HELD=hold[0].contact<1000>(supported&1);
        B_HELD=hold[1].contact<1000>(supported&2);
        ARM_REQ=arm;
        pwm(gates);
        A_TEST_RC=proof[0].update(A_PROVING,test_k,high_trip,low_trip);
        B_TEST_RC=proof[1].update(B_PROVING,test_k,high_trip,low_trip);
        A_ARM_RC=request[0].update(ARM_REQ,arm_k,high_trip,low_trip);
        B_ARM_RC=request[1].update(ARM_REQ,arm_k,high_trip,low_trip);
        settle();
    }
};
} // namespace bench
