// Model the thin covering and the object in series. All coating mass
// stays on the plate in this slow limit. No direct velocity term can
// reach the object without compressing the layer first.
struct Gel {
    #include "indent.inc"
    double unit=0.,scale=0.,object=0.,rate=0.;
    double loss=0.,largest=0.;
    int mode=0;
    void prepare(std::istream& in){
        if(!(in>>mode>>unit>>scale>>rate) || !(mode>=1 && mode<=3 &&
            unit>0. && scale>0. && rate>=0.))throw std::invalid_argument("coating");
    }
    double load(double d,bool energy=false)const{
        if(d<=0.)return 0.;
        double x=d/unit;
        auto& table=curves[mode-1];
        if(x<=std::ldexp(1.,low_power)){
            double z=std::ldexp(x,-low_power);
            double f=scale*table[0].force*z*std::sqrt(z);
            return energy?f*d/2.5:f;
        }
        double q=(std::log2(x)-low_power)*divisions;
        if(!(q>=0. && q<npoints-1.))throw std::logic_error("layer depth");
        int j=int(q);
        auto node=table[j];
        double f=node.force*std::exp2((q-j)*node.power/divisions);
        if(!energy)return scale*f;
        double b=std::exp2(double(j)/divisions+low_power);
        return scale*unit*(node.energy+(f*x-node.force*b)/(1.+node.power));
    }
    double stored(double d,const Properties& p)const{
        return load(d-object,true)+.5*p.wall*object*object;
    }
    double press(double d,double speed,double dt,const Properties& p){
        double x=d-object;
        double elastic=load(x);
        largest=std::max(largest,x);
        if(p.drag<=0. || p.wall*dt>p.drag*.2)throw std::logic_error("object time step");
        double relative=speed-(elastic-p.wall*object)/p.drag;
        double extra=std::max(0.,relative)*rate*elastic/(1.+rate*elastic/p.drag);
        double force=elastic+extra;
        // Integrate the linear object at fixed applied force over dt.
        double dx=(force/p.wall-object)*(-std::expm1(-dt*p.wall/p.drag));
        double work=(force-p.wall*(object+.5*dx))*dx;
        object+=dx;
        loss=work+extra*std::max(0.,relative-extra/p.drag)*dt;
        return force;
    }
};
