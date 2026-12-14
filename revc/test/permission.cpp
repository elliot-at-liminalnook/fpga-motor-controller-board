#include "../plant/permission.hpp"
#include <cstdio>
#include <cstdlib>
#include <utility>
using namespace bench;
#define CHECK(x) do{if (!(x)) { std::fprintf(stderr,"check failed %s line %d\n",#x,__LINE__);std::exit(1);}}while(0)

static Logic openproof() {
    Logic p;
    p.valid_inputs(); p.A_WD_OK=p.B_WD_OK=true;
    p.settle();
    CHECK(p.A_PROVING && p.B_PROVING && !p.WAKE && !p.GRANTED);
    p.A_TEST_RC=p.B_TEST_RC=true;
    p.settle();
    CHECK(p.A_PROVED && p.B_PROVED);
    return p;
}
static void close(Logic& p) {
    p.A_STOP=p.B_STOP=true; p.A_TEST_RC=p.B_TEST_RC=false;
    p.settle();
}
static void press(Logic& p,int which=3) {
    p.A_KEY=which&1; p.B_KEY=which&2; p.settle();
    p.A_KEY=p.B_KEY=false; p.settle();
}
static void run(Logic& p) {
    p.ARM_REQ=true; p.settle();
    p.A_ARM_RC=p.B_ARM_RC=true; p.settle();
}
static Logic enabled() {
    auto p=openproof();
    close(p);
    CHECK(p.BOTH_OK && !p.WAITING && !p.GRANTED && p.WAKE);
    press(p);
    CHECK(p.WAITING && !p.A_PROVED && !p.B_PROVED && !p.GRANTED);
    run(p);
    CHECK(!p.WAITING && p.GRANTED && p.A_ALLOW && !p.B_DENY);
    return p;
}
struct Item { bool Logic::*p; bool bad; };
#define LOW(x) { &Logic::x,false }
#define HIGH(x) { &Logic::x,true }
static Item trips[] {
    LOW(POR_OK),LOW(AUX_OK),LOW(PG12),LOW(PG33),LOW(REG_OK),LOW(LOGIC_OK),LOW(BRAKE_RAIL_OK),
    LOW(VOLT_OK),LOW(A_AUX_PWR_OK),LOW(B_AUX_PWR_OK),LOW(A_PH_OK),LOW(B_PH_OK),
    LOW(CURRENT_OK),LOW(HOT_OK),LOW(A_WD_OK),LOW(B_WD_OK),LOW(A_EXTERNAL),LOW(B_EXTERNAL),
    LOW(MOD_DONE),LOW(A_READY),LOW(B_READY),LOW(A_DRV_OK),LOW(B_DRV_OK),
    LOW(A_STOP),LOW(B_STOP),HIGH(AU_BIAS_BAD),HIGH(AV_BIAS_BAD),HIGH(AW_BIAS_BAD),
    HIGH(BU_BIAS_BAD),HIGH(BV_BIAS_BAD),HIGH(BW_BIAS_BAD),LOW(ARM_REQ)
};
static Item initial_only[]{LOW(A_HELD),LOW(B_HELD),LOW(D1_PRESENT),LOW(D2_PRESENT)};
static void no_permit(Logic& p) {
    CHECK(!p.GRANTED && !(p.A_ALLOW && !p.B_DENY) && !p.A_REL_INT && !p.B_REL_INT);
}
static void permuted_contacts() {
    for (auto item:trips) {
        auto p=enabled();
        p.A_REL_CMD=p.B_REL_CMD=true; p.settle();
        CHECK(p.A_REL_INT && p.B_REL_INT);
        p.*item.p=item.bad; p.settle();
        CHECK(!p.A_ALLOW && p.B_DENY);
        no_permit(p);
        p.*item.p=!item.bad; p.settle(); no_permit(p);
        // Neither a repeated request nor pressing the key alone earns new proof.
        p.ARM_REQ=p.A_ARM_RC=p.B_ARM_RC=false; p.settle();
        press(p); run(p); no_permit(p);
    }
    for (auto item:initial_only) {
        auto p=openproof(); close(p);
        p.*item.p=false; p.settle();
        press(p); run(p); no_permit(p);
        p=enabled(); p.*item.p=false; p.settle();
        CHECK(p.GRANTED && !p.SECURED);
    }
    for (int gate=0;gate<12;gate++) {
        auto p=openproof(); close(p);
        p.pwm(1<<gate); p.settle();
        CHECK(!p.PWM_IDLE);
        press(p); p.pwm(0); p.settle(); run(p); no_permit(p);
    }
    for (int key=0;key<3;key++) {
        auto p=openproof(); close(p); press(p,key); run(p);
        // One key can grant only one permission. Observe isolation.
        CHECK(p.A_ALLOW==bool(key&1) && (!p.B_DENY)==bool(key&2));
        no_permit(p);
    }
    auto p=openproof(); close(p); p.A_KEY=p.B_KEY=true; p.settle();
    run(p); no_permit(p);
    p.A_KEY=p.B_KEY=false; p.settle(); no_permit(p);
    p=Logic{}; p.valid_inputs(); p.A_WD_OK=p.B_WD_OK=true; close(p);
    press(p); run(p); no_permit(p);
}
struct Timed {
    Permission hw;
    unsigned t=0;
    bool arm=false;
    void tick(unsigned channels=3) {
        hw.step((t%1800<900)?channels:0,0,arm); ++t;
    }
    void duration(unsigned us) { for(unsigned i=0;i<36*us;i++) tick(); }
    unsigned until(bool Logic::*flag,bool level,unsigned max_us=10000,unsigned live=3) {
        unsigned start=t;
        while (hw.*flag!=level && t-start<36*max_us) tick(live);
        CHECK(hw.*flag==level);
        return t-start;
    }
};
int main() {
    permuted_contacts();
    Timed t;
    unsigned proof=t.until(&Logic::A_PROVED,true);
    double expect=-4700.*std::log(1.-.55);
    CHECK(std::abs(proof/36.-expect)<3.);
    t.hw.close=3; t.duration(10); CHECK(t.hw.BOTH_OK);
    t.hw.key=3; unsigned pushed=t.until(&Logic::A_PUSH,true); t.duration(1400);
    CHECK(!t.hw.WAITING && t.hw.B_TOKEN && !t.hw.GRANTED);
    t.hw.key=0; unsigned released=t.until(&Logic::WAITING,true);
    t.arm=true; unsigned grant=t.until(&Logic::GRANTED,true,50);
    CHECK(std::abs(grant/36.-expect/470.)<.03);
    auto r=t;
    r.hw.close=1; unsigned stop=r.until(&Logic::GRANTED,false,20);
    r.hw.close=3; r.duration(50); no_permit(r.hw);
    auto w=t; unsigned w0=w.hw.watch[0].remain;
    unsigned loss=w.until(&Logic::GRANTED,false,250,2);
    CHECK(loss==w0); w.duration(200); no_permit(w.hw);
    // Sweep the age of the interrupt. At least one watchdog expires
    // independently of the other channel when that heartbeat stops.
    unsigned mn=~0u,mx=0;
    for(unsigned i=0;i<1800;i+=10) {
        auto s=t; unsigned d=s.until(&Logic::GRANTED,false,250,1);
        mn=std::min(mn,d); mx=std::max(mx,d);
        for(unsigned j=0;j<10;j++) t.tick();
    }
    CHECK(mx<=t.hw.wd_ticks && mn>=t.hw.wd_ticks-1800 && mx-mn>=1780);
    std::printf("{\"static_trips\":%zu,\"startup_only\":%zu,\"stuck_pwm\":12,"
                "\"key_and_stop_negatives\":5,\"ticks_per_us\":36,"
                "\"proof\":%u,\"button_on\":%u,\"button_off\":%u,"
                "\"grant\":%u,\"open_contact\":%u,\"watchdog_loss_range\":[%u,%u],"
                "\"watchdog_offsets\":180}\n",
                sizeof trips/sizeof(Item),sizeof initial_only/sizeof(Item),
                proof,pushed,released,grant,stop,mn,mx);
}
