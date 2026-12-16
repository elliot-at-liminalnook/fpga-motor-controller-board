// Signed normal load. Follow the larger-radius equilibrium branch at
// prescribed displacement, including a tensile interval on withdrawal.
struct Bond {
    struct Entry {double d,f,positive,u,r,g,stretch;};
    std::array<Entry,2200> points{};
    int count=0,index=0,joins=0,tears=0;
    double charge=0.,lost=0.,object=0.,loss=0.,largest=0.;
    bool linked=false;
    void prepare(std::istream& in){
        if(!(in>>count>>charge) || count<4 || count>int(points.size()) || charge<0.)
            throw std::invalid_argument("branch header");
        for(int j=0;j<count;++j){
            auto& a=points[j];
            if(!(in>>a.d>>a.f>>a.positive>>a.u>>a.r>>a.g>>a.stretch) ||
                a.positive<0. || a.positive<a.f-1.e-15 || (j && a.d<=points[j-1].d))
                throw std::invalid_argument("branch entry");
        }
        if(points[0].d>0. || points[0].u<0.)throw std::invalid_argument("branch origin");
    }
    int find(double x)const{
        int i=index;
        while(i>0 && points[i].d>x)--i;
        while(i<count-2 && points[i+1].d<x)++i;
        if(x>points[count-1].d)throw std::logic_error("branch extent");
        return i;
    }
    double stored(double d,const Properties& p)const{
        double elastic=.5*p.wall*object*object;
        if(!linked)return elastic;
        double x=std::max(points[0].d,d-object);
        int i=find(x);
        auto& a=points[i];
        auto& b=points[i+1];
        double r=x-a.d;
        return elastic+a.u+r*(a.f+.5*r*(b.f-a.f)/(b.d-a.d));
    }
    double press(double d,double dt,const Properties& p,Line& row){
        double x=d-object,force=0.,change=0.;
        if(!linked && x>0.){linked=true;change=charge;++joins;}
        else if(linked && x<points[0].d){linked=false;change=points[0].u;++tears;}
        lost+=change;
        if(linked){
            index=find(x);
            auto& a=points[index];
            auto& b=points[index+1];
            double w=(x-a.d)/(b.d-a.d);
            force=a.f+w*(b.f-a.f);
            double positive=a.positive+w*(b.positive-a.positive);
            largest=std::max(largest,x);
            row.push+=dt*positive;
            row.crush=std::max(row.crush,positive);
            row.patch=std::max(row.patch,a.r+w*(b.r-a.r));
            row.extent=std::max({row.extent,a.g+w*(b.g-a.g),a.stretch+w*(b.stretch-a.stretch)});
        }
        if(p.drag<=0. || p.wall*dt>p.drag*.2)throw std::logic_error("object time step");
        double dx=(force/p.wall-object)*(-std::expm1(-dt*p.wall/p.drag));
        loss=(force-p.wall*(object+.5*dx))*dx+change;
        object+=dx;
        row.join=joins;row.tear=tears;row.lost=lost;
        return force;
    }
};
