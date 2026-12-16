// Included only in the offline moving-finger comparison. Positive
// carriage travel raises the right contact and lowers the left one.
// Model the differential motion with a single electromechanical port.
struct SlideSpec {
    double enabled, start, sample, lag, zero, estimate, taper, support, rate;
    double pitch, gain_a, gain_b, head, distance, stage_scale;
    double mass, k, drag, motor, R, L, current_gain, output_gain, static_drop;
    double pause, active_end, ride, span;
    double gain_p, gain_d, gain_i, lead, cancel, smooth;
    double rub, turnaround, sign, freeze, fail_at;
    double nominal_k, nominal_R, temperature, curve[101];
    double coupling(double x) const {
        if(temperature<0.)return motor;
        double q=clamp(50.+x*10000.,0.,100.);
        int j=std::min(99,int(q));
        return curve[j]+(q-j)*(curve[j+1]-curve[j]);
    }
};
struct Scatter { double a,b,index,amps; };
struct Receipt {
    double travel,speed,current,voltage,ref,seen,ideal,index,filtered,velocity,command;
    double field,kinetic,elastic,heat,drive,reaction,trim,cut,valid,reading_a,reading_b,age;
    double reason,available,amp_read;
    double friction,stick_J,slide_J,feed;
};
static thread_local SlideSpec specimen{};
static thread_local std::vector<Scatter> imperfections;
static thread_local std::vector<Receipt> measurements;
extern "C" int configure_slide(int fields,const double *spec,int n,int noise,const double *data) {
    if(fields*sizeof(double)!=sizeof(SlideSpec) || n<=0 || n>=2000000 ||
        noise*sizeof(double)!=sizeof(Scatter))return -1;
    std::memcpy(&specimen,spec,sizeof(specimen));
    imperfections.resize(n);
    std::memcpy(imperfections.data(),data,sizeof(Scatter)*n);
    return 0;
}
extern "C" int read_slide(int n,int columns,double *data) {
    if(n!=int(measurements.size()) || sizeof(Receipt)!=columns*sizeof(double))return -1;
    std::memcpy(data,measurements.data(),sizeof(Receipt)*n);
    return 0;
}
struct ReportedPose {
    double a=0.,b=0.,index=0.;
    int stamp=-1;
};
// Two readers fixed to the common crosspiece. They view two marks on
// the object. The camera simulation has no access to the motor request.
struct Target {
    ReportedPose sample{},current{};
    void sense(int j,double turn,double height,double stroke,double report,const Scatter& d){
        const auto& p=specimen;
        if(j%int(p.sample)==int(p.lag) && sample.stamp>=0)
            current=sample;
        if(j%int(p.sample)==0 && j<p.pause){
            double gap=.5*p.distance*std::sin(turn+p.zero)-p.ride*stroke;
            auto convert=[&](double x){return std::nearbyint(x/p.pitch)*p.pitch;};
            // A sensor may continue issuing fresh packet numbers even
            // when its reported coordinates no longer change.
            if(j>=p.freeze){
                // Only the two optical outputs fail. The separately
                // captured slide count remains current at this instant.
                sample.stamp=j;sample.index=report;
            }
            else sample={convert(p.gain_a*(height-gap)+d.a),
                    convert(p.gain_b*(height+gap)+d.b),report,j};
            if(p.lag==0.)current=sample;
        }
    }
};

// The program only gets completed observations. It has no access
// to true angle, force, object mass, inertia, slip, stroke or current.
struct LevelLoop {
    double last=0.,velocity=0.,middle=0.,avg_error=0.,bias=0.,target=0.;
    double reference=0.,angle=0.,request=0.,ramp=0.;
    int stop=-1,reason=0;
    double ask(int j,const ReportedPose& image,double force_a,double force_b,
               double index,double current,double want,bool available) {
        const auto& p=specimen;
        angle=p.estimate+std::asin(clamp((image.b-image.a+2.*p.ride*image.index)/p.span,-.5,.5));
        // Both vertical readings carry gravity plus vertical acceleration.
        // Derive a tilt correction using only the current support estimate.
        double Y=.5*(force_a+force_b);
        double S=sin(p.taper),C=cos(p.taper);
        double X=(want-S*Y)/C;
        double D=C*Y-S*X;
        double aim=p.support && D>.35 ?
            clamp(-.5*(force_a-force_b)*S/D,-.01,.01):0.;
        target+=dt/(.025+dt)*(aim-target);
        bias+=dt/(.012+dt)*(force_b-force_a-bias);
        if(j<p.start || !p.enabled){last=index;return 0.;}
        velocity+=dt/(p.lead+dt)*((index-last)/dt-velocity);
        last=index;
        if(stop<0) {
            reason=(!available) | ((image.stamp<0 || j-image.stamp>3*p.sample)<<1)
                 | ((abs(index)>.00112)<<2) | ((abs(current)>.62)<<3)
                 | ((abs(velocity)>.035)<<4) | ((abs(angle)>.06)<<5)
                 | ((Y<.45)<<6) | ((abs(force_a-force_b)>1.0)<<7);
            if(reason)stop=j;
        }
        if(stop>=0)return 0.;
        double speed=clamp(.030*p.rate*(target-angle),-.0055,.0055);
        // Limit acceleration and prevent delayed angle observations
        // from driving the angular resonance of a suspended object.
        if(p.smooth>0.)ramp+=dt/(p.smooth+dt)*(speed-ramp);
        else ramp=speed;
        if(j<p.active_end)reference=clamp(reference+dt*ramp,-.001,.001);
        double e=reference-index;
        avg_error=clamp(avg_error+dt*e,-.45/120000.,.45/120000.);
        // Keep the original integral controller with delayed shear
        // cancellation available as a challenge. A compliant hold
        // lets opposing contact forces displace the carriage instead.
        double f=p.cancel*bias+300.*reference+p.gain_p*e-p.gain_d*velocity+p.gain_i*avg_error;
        request=clamp(f/p.nominal_k,-.44,.44);
        double v=p.nominal_R*request+3.0*(request-current);
        return .001*std::nearbyint(clamp(v,-4.5,4.5)*1000.);
    }
};
// Extra guide friction in the deliberately imperfect slide. A spring
// supports load until it reaches a dry sliding limit. Integrate through
// a change of direction, including partial sliding within one frame.
struct CarriageDrag {
    double force=0.,rest=0.,loss=0.;
    static constexpr double distance=.000015;
    double average(double dx,double limit,bool accept){
        double k=limit/distance;
        double change=k*dx;
        double end=clamp(force+change,-limit,limit);
        double value=.5*(end+force);
        if(std::abs(force+change)>limit && change!=0.){
            double run=(end-force)/change;
            value=end+.5*run*(force-end);
        }
        if(accept){
            loss+=limit*std::abs(dx-(end-force)/k);
            force=end;rest=.5*sq(end)/k;
        }
        return value;
    }
};
struct Differential {
    LevelLoop loop;
    Target image;
    CarriageDrag guide;
    double pending[64]={},feed=0.;
    double x=0.,i=0.,v=0.,delta=0.,mid=0.,power=0.,loss=0.,reaction=0.,exchange=0.;
    double load_a=0.,load_b=0.,observed=0.,voltage=0.,reading=0.;
    bool available=false;
    Differential() {
        const auto& p=specimen;
        require(whole(p.start,100.,1900000.) && whole(p.sample,1.,5000.) &&
             p.span>0. && p.distance>0. && whole(p.lag,0.,p.sample-1.) && p.pitch>0. && p.head>0. &&
             p.mass>.005 && p.k>0. && p.motor>0. && p.L>0. && p.R>0. &&
             p.rate>=0. && p.rate<=500. && p.lead>=0. && p.gain_i>=0. &&
             p.gain_p>0. && p.gain_d>=0. && p.smooth>=0. && p.smooth<=.15 &&
             whole(p.turnaround,0.,60.) && p.rub>=0. && p.rub<=.2 && abs(p.sign)==1. &&
             p.nominal_k>0. && p.nominal_R>0.,"differential test settings");
        measurements.clear();
    }
    void advance(int j,double theta,double z,double left,double right,
                  double want,bool fresh) {
        require(j>=0 && j<int(imperfections.size()),"optical observation length");
        const auto& p=specimen;
        available=fresh;
        auto d=imperfections[j];
        observed=p.head*std::nearbyint((x*p.stage_scale+d.index)/p.head);
        image.sense(j,theta,z,x,observed,d);
        reading=.0005*std::nearbyint((i*p.current_gain+d.amps)/.0005);
        double command=loop.ask(j,image.current,left,right,observed,reading,want,fresh);
        // Hold a mechanical latch at zero during the initial approach,
        // inspection, grip formation and the start of load transfer.
        if(!p.enabled || j<p.start)return;
        pending[j%64]=command;
        feed=pending[(j+64-int(p.turnaround))%64];
        voltage=loop.stop>=0 || j>=p.fail_at?0.:p.sign*feed*p.output_gain+p.static_drop;
        // Implicit midpoint solve for speed and current. The last
        // accepted shear is the external load over this 50 us frame.
        double gain=dt/(2.*p.L+dt*p.R);
        double idle=(1.-p.R*gain)*i+gain*voltage;
        // Position at the last decision is fixed for this sample.
        // Force and induced voltage use the same coupling in SI units.
        double motor=p.coupling(x);
        double rhs=2.*p.mass*v/dt+motor*idle-p.k*x+load_a-load_b;
        double denom=2.*p.mass/dt+.5*p.k*dt+p.drag+gain*sq(motor);
        double u=rhs/denom;
        if(p.rub>0.){
            for(int iter=0;iter<9;++iter)
                u=(rhs-guide.average(u*dt,p.rub,false))/denom;
            auto reaction_N=guide.average(u*dt,p.rub,true);
            require(std::abs(rhs-reaction_N-u*denom)<1.e-10,"slide friction balance");
        }
        double amps=idle-motor*gain*u;
        delta=u*dt;
        mid=x+.5*delta;
        x+=delta;
        i=2.*amps-i;
        v=2.*u-v;
        power+=voltage*amps*dt;
        loss+=(p.R*sq(amps)+p.drag*sq(u))*dt;
        reaction+=(load_a-load_b)*delta;
    }
    void save(int j,double a,double b) {
        load_a=a;
        load_b=b;
        exchange+=delta*(b-a);
        const auto& p=specimen;
        auto& h=image.current;
        measurements.push_back({x,v,i,voltage,loop.reference,loop.angle,loop.target,observed,
            loop.bias,loop.velocity,loop.request,.5*p.L*sq(i),.5*p.mass*sq(v),.5*p.k*sq(x),
            loss,power,reaction,exchange,double(loop.stop),double(h.stamp>=0),h.a,h.b,
            double(h.stamp>=0?j-h.stamp:-1),double(loop.reason),double(available),reading,
            guide.force,guide.rest,guide.loss,feed});
    }
};
