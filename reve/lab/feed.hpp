#pragma once
// External feed + DC-link. The winding step remains in the original fixture.
// Circuit quantities in SI. Cable current positive into the drive.
namespace feed {
using namespace rotation;
using rotation::Winding;
using rotation::Interval;
constexpr double inf=1.e50;
struct Config {
    double volts,after,start,gap,L,R,cap,esr,aux,trip,high,low,
           latency,permit,refine,resolution,alarm;
};
struct Meter {
    double elapsed,cap,terminal,amp,minimum,maximum,draw,reverse,peak,exposure,
       input,wire,resist,stored,coil,active,control,breakage,error,trigger,when,reason,
       omega,angle,q,u,flux,current_at_event,voltage_at_event;
};
struct Trace {
    double end,cap,terminal,line,source,line2,ripple2,bridge2,low,high,
           forward,reverse,wave,cells,duration;
};
struct Detail {
    double age,source,draw,amp,cap,vbus,phase,alarm;
};
struct Break {int reason;};

struct Local {
    Config c;
    Meter m;
    Trace current;
    Trace *ticks=nullptr;
    Detail *series=nullptr;
    int lines=0,length=0,space=0,points=0;
    bool hit=false;
    double ceiling=inf,previous=0.;
    void start(const Config &settings,Trace *output,int count,Detail *scope,int size) {
        need(settings.volts>0. && settings.L>=0. && settings.R>=0. && settings.cap>0.
            && settings.esr>=0. && settings.aux>=0. && settings.start>=0.
            && settings.refine>=1. && settings.latency>=0. && settings.resolution>0.
            && settings.low>=0. && settings.high>settings.low && settings.trip>0.
            && output && count>0 && (scope || !size),"feed settings");
        *this=Local{};
        c=settings;ticks=output;length=count;series=scope;space=size;
        m.cap=m.terminal=m.minimum=m.maximum=previous=c.volts;
        m.when=-1.;
        current.low=c.volts;current.high=c.volts;
    }
    double read() {
        double before=previous;
        previous=m.terminal;
        return before;
    }
    void alarm(double t,int cause) {
        if(m.trigger)return;
        m.trigger=cause;m.when=t;ceiling=t+c.latency;
    }
    void observe(double t,const Winding &w,Point p){
        m.elapsed=t;m.q=w.state.real();m.u=w.state.imag();
        m.angle=std::atan2(p.y,p.x);m.omega=p.speed;m.flux=w.field();
        double peak=top(w.state*C(p.x,p.y));
        m.peak=std::max(m.peak,peak);
        if(hit)m.exposure=std::max(m.exposure,peak);
    }
    void finish(int k) {
        need(k<length && std::abs(current.duration-tick)<1.e-12,"short feed tick");
        current.end=m.elapsed;current.cap=m.cap;current.terminal=m.terminal;current.line=m.amp;
        ticks[k]=current;
        current={};current.low=current.high=m.terminal;
    }
    // Supply the signed power into an ideal bridge including edge volt-seconds.
    // For fixed pole fractions, the midpoint motor load in amperes is affine
    // in terminal voltage. Solve it together with line current and link charge.
    static double motor(const Winding &w,Point f,double dt,const Phases &mean,
                        double &slope) {
        C axis(f.x,f.y);
        C pole=switched::space(mean)*std::conj(axis);
        C magnet=C(f.A,f.B)*std::conj(axis);
        double h=.5*dt,rate=f.speed*w.pair;
        double a=w.Lq+h*w.R,b=-h*rate*w.Lu,k=h*rate*w.Lq,d=w.Lu+h*w.R;
        double ux=w.Lq*w.state.real()-h*f.speed*magnet.real();
        double uy=w.Lu*w.state.imag()-h*f.speed*magnet.imag();
        double scale=1.5/(a*d-b*k);
        double x=scale*(d*pole.real()-k*pole.imag());
        double y=scale*(a*pole.imag()-b*pole.real());
        slope=h*(x*pole.real()+y*pole.imag());
        return x*ux+y*uy;
    }
    void interrupt(double t) {
        hit=true;
        m.current_at_event=m.amp;m.voltage_at_event=m.cap;
        if(c.gap) {
            // A different contact at the branch inlet opens. Account for the
            // energy still on the cable side. Its voltage is a separate test.
            m.breakage=.5*c.L*m.amp*m.amp;
            m.amp=0.;
        }
        if(c.permit>=0. && t+c.permit<ceiling) {
            m.trigger=4.;m.when=t;ceiling=t+c.permit;
        }
    }
    void calculate(double t,double dt,Winding &w,Point mid,Point end,
                   Phases mean,Phases &volts,Interval &stats,double &rail) {
        double h=.5*dt;
        double source=hit?c.after:c.volts;
        bool open=hit&&c.gap;
        double m0=0.,mg=0.,load=0.;
        double net=stats.net;
        if(c.L>0.) {
            m0=motor(w,mid,dt,mean,mg);
            double a=open?0.:(c.L*m.amp+h*source)/(c.L+h*c.R);
            double b=open?0.:h/(c.L+h*c.R);
            double z=c.esr+h/c.cap;
            double v=(m.cap+z*(a-m0-c.aux))/(1.+z*(b+mg));
            double i=a-b*v;
            load=m0+mg*v;
            double ripple=i-load-c.aux;
            rail=v;
            for(int u=0;u<3;u++)volts[u]=mean[u]*v;
            double after=2.*i-m.amp;
            m.input+=dt*i*source;
            m.wire+=dt*i*i*c.R;
            m.resist+=dt*ripple*ripple*c.esr;
            m.control+=dt*c.aux*v;
            m.amp=after;m.cap+=dt*ripple/c.cap;
            m.coil=.5*c.L*after*after;
            m.stored=.5*c.cap*(m.cap-c.volts)*(m.cap+c.volts);
            m.terminal=m.cap+c.esr*(m.amp-load-c.aux);
            m.maximum=std::max({v,m.maximum,m.terminal});
            m.minimum=std::min({v,m.minimum,m.terminal});
            m.draw=std::max(m.draw,after);
            m.reverse=std::min(m.reverse,after);
            current.source+=dt*i*source;
            current.line2+=dt*i*i;
            current.ripple2+=dt*ripple*ripple;
            current.bridge2+=dt*load*load;
            current.high=std::max({current.high,v,m.terminal});
            current.low=std::min({current.low,v,m.terminal});
            current.forward=std::max(current.forward,after);
            current.reverse=std::min(current.reverse,after);
            current.wave=std::max(current.wave,std::abs(load));
        }
        auto state=w.state;
        w.step(dt,mid,volts,stats);
        double midpeak=top(.5*(w.state+state)*C(mid.x,mid.y));
        m.peak=std::max(m.peak,midpeak);
        if(hit)m.exposure=std::max(m.exposure,midpeak);
        m.active+=stats.net-net;
        current.duration+=dt;
        current.cells+=1.;
        observe(t+dt,w,end);
        if(c.L>0.) {
            double residual=m.input-m.control-m.wire-m.resist-m.stored-m.coil-m.active-m.breakage;
            m.error=std::max(m.error,std::abs(residual));
            if(c.alarm && std::abs(m.amp)>=c.trip)alarm(t+dt,1);
            if(m.terminal<c.low)alarm(t+dt,2);
            if(m.terminal>c.high)alarm(t+dt,3);
            if(hit && points<space)series[points++]={t+dt-c.start,source,load,m.amp,m.cap,
                                    m.terminal,top(w.state*C(end.x,end.y)),m.trigger};
            if(t+dt>=ceiling-1.e-15)throw Break{int(m.trigger)};
            if(m.terminal<7. || m.terminal>76. || std::abs(m.amp)>1200.)throw Break{5};
        }
    }
};
static thread_local Local node;
extern "C" int feed_start(const double *src,int cfg,int n,int width,Trace *out,
                                      int count,int columns,Detail *scope) {
    if(!src || sizeof(Config)!=cfg*sizeof(double) || width*sizeof(double)!=sizeof(Trace)
        || columns*sizeof(double)!=sizeof(Detail))return -1;
    Config z{};
    std::memcpy(&z,src,sizeof(z));
    try {node.start(z,out,n,scope,count);}
    catch(const std::exception &) {return -2;}
    return 0;
}
extern "C" int feed_end(double *out,int n) {
    if(!out || sizeof(Meter)!=n*sizeof(double))return -1;
    std::memcpy(out,&node.m,sizeof(Meter));
    return node.points;
}
}
