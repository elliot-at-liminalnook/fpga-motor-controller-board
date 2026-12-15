#include "intent_cpu.hpp"

int main() {
    std::ifstream stream("input.bin",std::ios::binary);
    if(!stream)throw std::runtime_error("stimulus");
    Binding b{};
    for(unsigned j=0;j<256;++j) {
        unsigned v=j;
        for(int k=0;k<8;++k)v=(v>>1)^((0u-(v&1u))&0xedb88320u);
        b.table[j]=v;
    }
    PermitCPU cpu;
    while(stream.peek()!=EOF) {
        Delivery d{};
        if(!stream.read(reinterpret_cast<char*>(&b),offsetof(Binding,table)) ||
           !stream.read(reinterpret_cast<char*>(&d),sizeof(d)))throw std::runtime_error("test length");
        auto r=cpu.invoke(d,b);
        auto c=cpu.costs;
        std::cout<<r.ready<<" "<<r.reject<<" "<<c.n<<" "<<c.words<<" "<<c.literal<<" "<<c.redirect
                 <<" "<<c.nominal()<<" "<<c.busy()<<" "<<c.extra();
        for(int v:r.next)std::cout<<" "<<v;
        for(int v:r.row)std::cout<<" "<<v;
        std::cout<<"\n";
    }
}
