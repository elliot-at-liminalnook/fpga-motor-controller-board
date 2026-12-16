// Included inside the temporary stylus namespace. A surface suspended by
// two springs can translate and rotate. A narrow object supports it at
// one point. Prescribed movement of that point can supply or remove work.
struct Tilt {
    double inertia=0.,guide=0.,viscous=0.,radius=0.;
    double start=0.,end=0.,begin=0.,length=0.;
    double q=0.,omega=0.,lever=0.,sine=0.,cosine=1.,rate=0.;
    double x[2]{},v[2]{},f[2]{};
    double losses=0.,moment=0.,roll=0.;
    void read(std::istream& in) {
        if(!(in>>inertia>>guide>>viscous>>radius>>start>>end>>begin>>length) ||
           !(inertia>0. && guide>=0. && viscous>=0. && radius>0. &&
             std::abs(start)<=.005 && std::abs(end)<=.005 && length>0. && begin>=0.))
            throw std::invalid_argument("rotating pad");
        lever=start;
    }
    double arm(double t,double& speed)const{
        double a=std::clamp((t-begin)/length,0.,1.);
        speed=(end-start)*6.*a*(1.-a)/length;
        return start+(end-start)*a*a*(3.-2.*a);
    }
    double angular_energy()const{return .5*(inertia*square(omega)+guide*square(q));}
    double retreat(double t)const{
        double unused;
        return arm(t,unused)*std::sin(q);
    }
    double edge()const{return radius*std::sin(q);}
    template<class T>
    double support(T& tool,double z,double speed,double t) {
        lever=arm(t,rate);
        sine=std::sin(q);cosine=std::cos(q);
        losses=viscous*square(omega);
        for(int j=0;j<2;++j) {
            double a=j?-radius:radius;
            x[j]=z+a*sine;
            v[j]=speed+a*cosine*omega;
            f[j]=.5*tool.normal(x[j],v[j]);
            losses+=.5*(tool.p.loss*square(v[j])+
                        (x[j]>tool.p.support?tool.p.catch_b*square(std::max(0.,v[j])):0.));
        }
        return f[0]+f[1];
    }
    void advance(double reaction,double dt) {
        // q increases when the positive edge is pushed toward the carrier.
        moment=cosine*(lever*reaction-radius*(f[0]-f[1]))-guide*q-viscous*omega;
        omega+=dt*moment/inertia;
        q+=dt*omega;
        roll-=dt*reaction*rate*sine;
    }
};
