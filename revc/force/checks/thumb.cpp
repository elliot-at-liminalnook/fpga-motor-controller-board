// Run the whole plant inside the same restricted environment as Unicorn.
// The only emulated instructions are the original function with PWM carry.
#include <unicorn/unicorn.h>
#include <array>
#include <stdexcept>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <fstream>
#include <vector>
#include <iostream>
#include "revc/force/bench/bench.cpp"

namespace {
std::ifstream request("in.bin",std::ios::binary);
std::ofstream response("out.bin",std::ios::binary);
using A=std::vector<double>;

void read(void* p,size_t n) {
    if(!request.read(static_cast<char*>(p),n))throw std::logic_error("missing input");
}
A load(size_t n) {
    A v(n);
    read(v.data(),n*sizeof(double));
    return v;
}
void send(const A& v) {
    if(!response.write(reinterpret_cast<const char*>(v.data()),v.size()*sizeof(double)))
        throw std::logic_error("cannot write simulation");
}
}

int main() {
    struct Shape {int axes,nw,nc,nt,n,ni,no,ns,nb,nm,nf,nr,nq;} d;
    static_assert(sizeof(d)==13*4);
    read(&d,sizeof(d));
    const auto [axes,nw,nc,nt,n,ni,no,ns,nb,nm,nf,nr,nq]=d;
    if((axes!=1 && axes!=2) || n<1 || n>200000 || nt<512 || nt>1048576)
        throw std::logic_error("unsupported trial size");
    for(int k:{nw,nc,ni,no,ns,nb,nm,nf,nr,nq})
        if(k<0 || k>512)throw std::logic_error("unsupported column count");
    const auto w=load(axes*nw), c=load(axes*nc), map=load(axes*3*nt), x=load(axes*n*ni);
    A y(axes*n*no), capture(n*nq);
    char reason[256]{};
    int failed;
    if(axes==1) {
        failed=simulate(nw,w.data(),nc,c.data(),n,ni,x.data(),no,y.data(),
                        nt,map.data(),reason,sizeof(reason));
    } else {
        const auto s=load(2*ns), b=load(nb), m=load(n*nm), f=load(nf), rule=load(nr);
        failed=grasp(nw,w.data(),nc,c.data(),nt,map.data(),n,ni,x.data(),no,y.data(),
                     ns,s.data(),nb,b.data(),nm,m.data(),nf,f.data(),nr,rule.data(),
                     nq,capture.data(),reason,sizeof(reason));
    }
    if(request.peek()!=EOF)throw std::logic_error("trailing input");
    if(failed) {
        std::cout<<"failed "<<reason<<'\n';
        return 0;
    }
    if(touch::CurrentControl::calls!=unsigned(axes*n))
        throw std::logic_error("missed M4 update");
    send(y);send(capture);
    response.close();
    if(!response)throw std::logic_error("error closing output");
    std::cout<<"ok "<<touch::CurrentControl::calls<<" "
             <<touch::CurrentControl::peak_instructions<<'\n';
}
