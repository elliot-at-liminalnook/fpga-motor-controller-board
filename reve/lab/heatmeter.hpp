// Included only in the instrumented copy inside namespace terminal.
// No input to the pulse or motion controllers. Store each leg separately.
struct HeatLog {
    double rising,falling,up_at,down_at,opening,closing,low_start,high_start;
    double high_2,low_2,steady_2,both_1,mid_A,mid_A2;
    double lo_V,hi_V,C_on_J,C_off_J,reverse_J,clamped_C,up_charge,down_charge;
    double overlap_hi,overlap_lo,max_A,high_1,low_1,chord_2;
    void begin(double amps){
        opening=amps;
        max_A=std::abs(amps);
    }
    void change(Transition e,const Node &n,const Shape &law,double amps,double volts,double time){
        if(e.part==1){
            if(e.high){rising=amps;up_at=time;}
            else {falling=amps;down_at=time;}
        } else if(e.part==2){
            double target=e.high?1.:0.;
            double energy=law.cap*volts*volts*(target*(law.charge(target)-n.q)
                         -law.primitive(target)+law.primitive(n.v));
            need(energy>=-1.e-13,"nonpassive capacitance");
            if(e.high){lo_V=n.v*volts;C_on_J=energy;}
            else {hi_V=n.v*volts;C_off_J=energy;}
        } else {
            if(e.high)high_start=time;
            else low_start=time;
        }
    }
    void gap(const Shape &law,double raw,double close,double volts,bool next){
        double charge=std::abs(raw-close)*volts*law.cap;
        reverse_J+=charge*volts*law.limit;
        clamped_C+=charge;
        if(next)up_charge+=charge;else down_charge+=charge;
    }
    void observe(const Node &n,double before,double after,double mean,double normalized,double volts,double width){
        chord_2+=.25*width*(before+after)*(before+after);
        double piece=width*mean*mean;
        mid_A+=width*mean;
        mid_A2+=piece;
        both_1+=width*std::abs(mean);
        if(n.target){high_2+=piece;high_1+=width*mean;}
        else {low_2+=piece;low_1+=width*mean;}
        if(!n.path)steady_2+=piece;
        if(n.path==2){
            double transferred=width*volts*(double(n.target)-normalized)*mean;
            if(n.target)overlap_hi+=transferred;
            else overlap_lo+=transferred;
        }
        max_A=std::max({max_A,std::abs(after),std::abs(mean)});
        closing=after;
    }
};
struct ThermalProbe {
    HeatLog *base=nullptr;
    int limit=0;
    int periods=0;
    HeatLog *take(){
        need(base && periods<limit,"missing heat history");
        return base+3*(periods++);
    }
};
static thread_local ThermalProbe junction_port;
extern "C" int heat_measured(HeatLog *out,int n,int width) {
    int count=junction_port.periods;
    if(width*sizeof(double)!=sizeof(HeatLog))return -1;
    junction_port={out,n,0};
    return count;
}
