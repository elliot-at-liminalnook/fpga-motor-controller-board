// One force-to-motion law controls the entire advance. The estimated
// contact flag records an observation. It cannot enable a stronger push.
struct Feather : Return {
    double response=0.,proportion=0.,velocity=0.,integrator=0.;
    double neutral=0.,support_limit=0.;
    int count_gain=0;
    std::array<double,25> relative{};
    void load(std::istream& in) {
        if(!(in>>response>>proportion>>velocity>>support_limit)
            || !(response>=0. && response<500. && proportion>=0. && proportion<=4.
                 && velocity>=0. && velocity<=1.5 && support_limit>0. &&
                 support_limit<=plan.max_x))
            throw std::invalid_argument("small-force tracking");
        if(!(in>>count_gain) || (count_gain!=0 && count_gain!=25))
            throw std::invalid_argument("nominal profile");
        for(int i=0;i<count_gain;i++)
            if(!(in>>relative[i]) || !(relative[i]>=.20 && relative[i]<=2.))
                throw std::invalid_argument("nominal gain");
    }
    double compute(const Reading& r,double target,int j) {
        if(!count_gain)return act(r,target,j);
        // Only the nominal curve and the sampled position enter this
        // correction. The physical force table is private to the plant.
        double u=std::clamp(12.+4000.*r.position,0.,24.);
        int i=std::min(int(u),23);
        double factor=relative[i]+(u-i)*(relative[i+1]-relative[i]);
        double nominal=plan.force_constant;
        plan.force_constant=nominal*factor;
        double volts=act(r,target,j);
        plan.force_constant=nominal;
        return volts;
    }
    double act(const Reading& r,double target,int j) {
        if(response==0. || target<=0.)return Return::compute(r,target,j);
        const auto& c=plan;
        if(phase!=1 && phase!=2) {
            start=j;
            phase=1;
            arrived=-1;
            neutral=r.position;
            integrator=goal;
            confirm=0;
        }
        double pos=r.position;
        speed+=speed_weight*((j?(pos-previous)/frame:0.)-speed);
        previous=pos;
        estimate+=force_weight*(r.force-c.zeroed-estimate);
        if(r.serial!=last)confirm=(estimate>=c.arrival?std::min(100,confirm+1):0);
        last=r.serial;
        if(phase==1 && confirm>=int(c.count)) {
            phase=2;
            arrived=j;
        }
        // Divide by nominal stiffness only. This is a displacement
        // error in metres. The servo has no contact point or true load.
        double error=(target-estimate)/60.;
        double progress=c.launch?std::min(1.,(j-start+1)*frame/c.launch):1.;
        double ramp=square(progress)*(3.-2.*progress);
        double pace=c.poke*ramp;
        double v=cap(response*error,pace);
        double lead=proportion*error*ramp;
        // Track a moving point. Follow and total stroke limits also
        // bound a false or permanently low force reading.
        double ceiling=std::min(c.max_x,neutral+support_limit);
        double hi=std::min(ceiling,pos+c.follow);
        double lo=std::min(hi,std::max(-c.max_x,pos-c.follow));
        double desired=integrator+v*frame+lead;
        double next=std::clamp(desired,lo,hi);
        double step=cap(next-goal,frame*pace);
        goal=std::clamp(goal+step,lo,hi);
        // When constrained, do not accumulate more position error.
        double increment=v*frame;
        if((desired-goal)*increment>0.)increment-=cap(desired-goal,std::abs(increment));
        integrator=std::clamp(integrator+increment,lo,hi);
        effort=c.suspension*goal+c.k_position*(goal-pos)
             +c.d_position*(velocity*step/frame-speed);
        double old=command;
        command=cap((effort+trim)/c.force_constant,c.ceiling);
        return cap(c.resistance*command+c.shunt_gain*(command-r.amps)
                  +c.anticipate*c.lag*(command-old)/frame,c.bus);
    }
};
