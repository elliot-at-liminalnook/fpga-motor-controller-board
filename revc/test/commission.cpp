#include "../network/commission.hpp"
#include <iostream>
#include <stdexcept>

using namespace commission;

template<class T>
static void receive(T& a) {
    if(!std::cin.read(reinterpret_cast<char*>(a.data()),a.size()))throw std::logic_error("missing data");
}

int main() {
    while(std::cin.peek()!=EOF) {
        Binding ref;
        Slot left,right;
        Installed parts;
        Hello observed;
        Reservation reserve;
        std::array<byte,32> state;
        std::array<byte,48> first,next;
        receive(ref.approved);receive(ref.expected);receive(left);receive(right);
        receive(parts);receive(observed);receive(state);receive(first);receive(next);
        for(auto& prior:reserve.prev)receive(prior);
        for(auto& issued:reserve.issued)receive(issued);
        auto proof=unsigned(value(state.data(),4)),event=unsigned(value(state.data()+4,4));
        u64 previous=value(state.data()+8,8),reserved=value(state.data()+16,8);
        u64 session=value(state.data()+24,8);
        auto status=ref.qualify(left,right,parts,observed,proof);
        // Counterexample. A local "newest valid" fallback ignores the
        // separately accepted record and can use an older calibration.
        const Slot* newest=nullptr;
        for(const Slot* p:{&left,&right})if(sealed(*p) && (!newest || generation(*p)>generation(*newest)))newest=p;
        unsigned stale=newest && *newest!=ref.approved;
        Limits limits{ref.approved[5],ref.approved[6],1,Loss::hold,8.,20.,300.,
                     32.,1250.,1.,1.,.01,10000};
        Axis axis(limits,previous);
        unsigned enabled=0,loaded=0,after=0,accepted=0,start=0,zero=0;
        bool confirmed=reserve.current(ref.approved,previous,reserved,session);
        bool unguarded=status==Refusal::ok && reserved>previous && reserved==session;
        bool identity=status==Refusal::ok && confirmed;
        for(unsigned t=1950;t<=6100;t+=50) {
            // The power domain must veto independently even if this test
            // processor stops. Here the check is at the command boundary.
            if(t==4500) {
                if(event==1)parts[24]^=1;
                if(event==2)observed[28]^=1;
                if(event==3)proof=0;
                if(event==4)left[124]=right[124]=0;
                identity=identity && ref.qualify(left,right,parts,observed,proof)==Refusal::ok;
            }
            bool manual=event==5 || (event!=6 && t==2000);
            Health h{session,identity,true,true,true,true,true,event==7 && t==4500,manual,0.};
            axis.advance(t,t,h);
            if(t==2000 || t==3000) {
                const auto& q=t==2000?first:next;
                accepted+=axis.accept(q.data(),q.size(),t,t)==Admit::ok;
            }
            if(axis.output.enabled) {
                if(!enabled)start=t;
                ++enabled;
                if(axis.output.tau!=0.)++loaded;
                if(t>=4500)++after;
            } else if(axis.output.tau!=0.)++zero;
        }
        std::cout<<unsigned(status)<<" "<<stale<<" "<<accepted<<" "<<enabled<<" "
                 <<loaded<<" "<<after<<" "<<start<<" "<<zero<<" "<<confirmed<<" "<<unguarded<<" "<<axis.highest<<"\n";
    }
}
