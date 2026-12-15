#include <iostream>
#include <iomanip>
#include <string>
#include <sstream>
#include <vector>
#include <memory>
#include "../network/route.hpp"

using namespace transport;

int main() {
    std::cout<<std::setprecision(16);
    std::string name;
    unsigned id,mode,loss,frames;
    u64 mark;
    while(std::cin>>name>>id>>mode>>loss>>frames>>mark) {
        Limits profile{id,1,mode,Loss(loss),8.,20.,300.,32.,1250.,150.,5.,.01,20000};
        if(!profile.valid() || !frames || frames>10000)return 1;
        Axis link(profile,mark);
        for(unsigned i=0;i<frames;i++) {
            u64 now,time,session;
            unsigned bits,n;
            double position;
            if(!(std::cin>>now>>time>>session>>bits>>position>>n) || n>16)return 2;
            Health h{session,bool(bits&1),bool(bits&2),bool(bits&4),bool(bits&8),
                    bool(bits&16),bool(bits&32),bool(bits&64),bool(bits&128),position};
            if(bits&256)link=Axis(profile,link.highest);
            link.advance(now,time,h);
            std::ostringstream responses;
            for(unsigned j=0;j<n;j++) {
                std::string src;
                unsigned offset;
                if(!(std::cin>>offset>>src) || offset>=50 || src.size()%2 || src.size()>256)return 3;
                std::vector<byte> buf;
                for(std::size_t k=0;k<src.size();k+=2)
                    buf.push_back(byte(std::stoul(src.substr(k,2),nullptr,16)));
                auto status=link.accept(buf.data(),buf.size(),now+offset,time+offset);
                responses<<" "<<unsigned(status);
            }
            const auto& r=link.output;
            std::cout<<name<<" "<<i<<" "<<unsigned(link.state)<<" "<<unsigned(link.cause)
                <<" "<<link.highest<<" "<<link.used<<" "<<link.awaiting_support<<" "
                <<r.enabled<<" "<<r.applied<<" "<<r.q<<" "<<r.w<<" "<<r.tau<<" "
                <<r.stiffness<<" "<<r.damping<<" "<<n<<responses.str()<<"\n";
        }
    }
    return 0;
}
