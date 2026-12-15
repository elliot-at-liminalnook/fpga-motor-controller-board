#include <iostream>
#include <string>
#include <vector>
#include "../network/message.hpp"

int main() {
    using namespace transport;
    std::string src;
    while(std::cin>>src) {
        if(src.size()%2 || src.size()>256)return 1;
        std::vector<byte> buf;
        for(std::size_t i=0;i<src.size();i+=2)buf.push_back(byte(std::stoul(src.substr(i,2),nullptr,16)));
        Message v{};
        if(!read(buf.data(),buf.size(),v)) {std::cout<<'\n';continue;}
        std::cout<<v.kind<<" "<<v.axis<<" "<<v.flags<<" "<<v.profile<<" "<<v.session<<" "<<v.number<<" "<<v.when;
        if(v.kind==3)for(auto w:v.fingerprints)std::cout<<" "<<w;
        else {
            if(v.kind<3)std::cout<<" "<<v.position<<" "<<v.rate<<" "<<v.torque;
            std::cout<<" "<<v.first<<" "<<v.second;
        }
        std::cout<<'\n';
    }
}
