#pragma once
#include "axis.hpp"
#include "link.hpp"
#include "normal.hpp"
#include "table.hpp"

namespace touch {
inline void assembly(int nw,const double* world,int nc,const double* loop,
        int nt,const double* maps,int n,int ni,const double* input,int no,double* output,
        int ns,const double* skin,int nb,const double* body,int nm,const double* path,
        int nsensor,const double* sensor,int nr,const double* rule,
        int nq,double* capture) {
    require(nt>=512 && nt<=1048576 && n>0 && n<=2000000, "grasp dimensions");
    require(nq==int(sizeof(Capture)/sizeof(double)) && no==int(sizeof(Trace)/sizeof(double)),
            "grasp output schema");
    for(int j=0;j<6*nt;++j) require(std::isfinite(maps[j]),"table entry");
    auto wl=unpack<World>(world,nw),wr=unpack<World>(world+nw,nw);
    const auto cl=unpack<Loop>(loop,nc),cr=unpack<Loop>(loop+nc,nc);
    check(wl,cl);
    check(wr,cr);
    require(!wl.rim && !wr.rim,"block with shear does not model a tilting contact");
    const Object o=unpack<Object>(body,nb);
    Block object(o,unpack<Shear>(skin,ns),unpack<Shear>(skin+ns,ns));
    object.left_face.apply(wl);
    object.right_face.apply(wr);
    Axis left(wl,cl,{maps,nt},{maps+nt,nt},{maps+2*nt,nt});
    Axis right(wr,cr,{maps+3*nt,nt},{maps+4*nt,nt},{maps+5*nt,nt});
    const double* other=input+n*ni;
    const auto settings=unpack<Tactile>(sensor,nsensor);
    const auto mode=unpack<Routine>(rule,nr);
    require(!(mode.arm && o.isolated),"pickup needs physical grip");
    Instruments meter(settings);
    require(whole(settings.bind,0.,2.) && !(settings.bind && o.isolated),"grasp feedback mode");
    Link sensor_l(settings,wl,settings.orient_a),sensor_r(settings,wr,settings.orient_b);
    require(!object.tilted || (settings.bind==2. && !mode.arm),
        "tilted contact requires both beams and prescribed lift");
    int recent=0;
    Pickup pilot(mode);
    Opposed steering(mode);
    Normals normals(mode);
    TableReturn placement(mode);
    require(!mode.place_at || (settings.bind==2. && !mode.arm),
            "placement needs tactile measurements");
    require(!mode.normal_goal || (settings.bind==2. && mode.common_stroke && steering.active()),
            "normal projection needs two coupled sensors and common prediction");
    const auto init_l=unpack<Frame>(input,ni),init_r=unpack<Frame>(other,ni);
    for(int j=0;j<n;++j) {
        Frame p=unpack<Frame>(input+j*ni,ni),r=unpack<Frame>(other+j*ni,ni);
        Motion trajectory=unpack<Motion>(path+j*nm,nm);
        pilot.frame(j,p,r,trajectory);
        placement.command(j,trajectory,sensor_l.reading,sensor_r.reading,
                          recent ? j-recent : -1);
        double correction=normals.apply(p.target,sensor_l.reading,sensor_r.reading,
                                        recent ? j-recent : -1,j);
        steering.steer(p,r,left.control,right.control,correction);
        if(o.translation) {
            require(!p.external && !r.external &&
                p.surface==init_l.surface && r.surface==init_r.surface,"free block needs fixed thickness");
        }
        p.surface+=object.midpoint();
        r.surface-=object.midpoint();
        // Keep the primary loop in the drive frame. Rotate only the
        // physical relative motion and forces. Use the last known spring
        // deflection and current midpoint prediction at this interface.
        double dx_l=0.,dx_r=0.;
        if(object.tilted) {
            const double relative=object.relative(trajectory);
            p.surface-=object.left_face.s/object.left_face.c*(relative-sensor_l.stroke);
            r.surface-=object.right_face.s/object.right_face.c*(relative-sensor_r.stroke);
            dx_l=left.p.joint.face.z+dt*object.side_speed();
            dx_r=right.p.joint.face.z-dt*object.side_speed();
        }
        if(settings.bind) {
            require(p.offset_mm==init_l.offset_mm && r.offset_mm==init_r.offset_mm,
                    "two-way model needs fixed contact position on each beam");
            sensor_l.drive(p);
            sensor_r.drive(r);
        }
        const double transient=pilot.allowance(j);
        double cap=steering.forecast(),compression=steering.compression();
        Trace l=left.step(p,transient,steering.scale(true),cap,compression);
        Trace h=right.step(r,transient,steering.scale(false),cap,compression);
        double a=0.,b=0.;
        if(settings.bind) {
            a=sensor_l.move(left,l);
            b=sensor_r.move(right,h);
        }
        double port=l.lateral_work+h.lateral_work;
        if(object.tilted) {
            // Store force normal to the object as the physical truth.
            object.left_face.normal(l);
            object.right_face.normal(h);
            dx_l=l.finger-dx_l;
            dx_r=h.finger-dx_r;
        }
        auto state=object.move(trajectory,l.actual,h.actual,l.work+h.work-port,a,b,dx_l,dx_r);
        if(object.tilted) {
            // The shear contribution reaches the next integration frame
            // just like the shear applied to the sensing section.
            left.p.joint.shear_x=-object.left_face.s*state.tangential_a;
            right.p.joint.shear_x=-object.right_face.s*state.tangential_b;
        }
        if(settings.bind) {
            state.applied_a=p.tangent;
            state.applied_b=r.tangent;
            state.side_a=p.side_read;
            state.side_b=r.side_read;
            state.side_age=recent ? (j-recent)*dt : -1.;
            sensor_l.load=state.shear_a;
            sensor_r.load=state.shear_b;
            state.bend_a=sensor_l.stroke;
            state.bend_b=sensor_r.stroke;
            state.orthogonal_J=sensor_l.stored+sensor_r.stored;
            if(settings.bind==2.)
                state.reciprocity_J=port+state.bend_J-state.orthogonal_J;
        }
        placement.report(state);
        state.correction_N=correction;
        state.normal_valid=normals.fresh;
        state.active_speed=transient;
        steering.report(state);
        steering.receive(l,h,cl,cr);
        if(mode.arm || settings.bind) {
            auto packet=meter.observe(j+1,state,l.corrected,h.corrected);
            if(packet.tick && packet.optic) {
                state.view_tick=packet.tick;
                state.view_m=packet.travel;
            }
            if(mode.arm) {
                pilot.report(state);
                pilot.receive(packet);
            }
            if(settings.bind && packet.tick) {
                sensor_l.reading=packet.a.shear;
                sensor_r.reading=packet.b.shear;
                recent=packet.tick;
            }
        }
        store(l,no,output+j*no);
        store(h,no,output+(n+j)*no);
        double* dst=capture+j*nq;
        std::memcpy(dst,&state,sizeof(state));
        for(int i=0;i<nq;++i) require(std::isfinite(dst[i]),"nonfinite block state");
    }
}
} // namespace touch

extern "C" int grasp(int nw,const double* world,int nc,const double* loop,
        int nt,const double* maps,int n,int ni,const double* input,int no,double* output,
        int ns,const double* skin,int nb,const double* body,int nm,const double* path,
        int nsensor,const double* sensor,int nr,const double* rule,
        int nq,double* capture,char* reason,unsigned limit) {
    try {
        touch::assembly(nw,world,nc,loop,nt,maps,n,ni,input,no,output,ns,skin,
                        nb,body,nm,path,nsensor,sensor,nr,rule,nq,capture);
        return 0;
    } catch(const std::exception& e) {
        std::snprintf(reason,limit,"%s",e.what());
        return 1;
    }
}
