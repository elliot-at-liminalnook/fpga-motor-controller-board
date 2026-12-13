// Independent v1 decoder for offline 64-byte hexadecimal captures. C++17.
#include <array>
#include <cstdint>
#include <iostream>
#include <string>
using Frame=std::array<uint8_t,64>;
uint32_t le(const Frame& b, unsigned at, unsigned n) {
  uint32_t v=0;
  while(n) v=(v<<8)|b.at(at+--n);
  return v;
}
int64_t signed32(uint32_t x){return int64_t(x)-((x>>31)?4294967296LL:0);}
int main(){
  std::string line;
  while(std::cin>>line){
    if(line.size()!=128 || line.find_first_not_of("0123456789abcdefABCDEF")!=std::string::npos)return 2;
    Frame b{};
    for(unsigned i=0;i<64;i++)b[i]=std::stoul(line.substr(i*2,2),nullptr,16);
    uint32_t crc=0xffffffff;
    for(unsigned j=0;j<64;++j){
      if(j>=12 && j<16)continue;
      crc^=b[j];
      for(int k=0;k<8;k++)crc=(crc>>1)^((crc&1)?0xedb88320U:0);
    }
    if(~crc!=le(b,12,4)||b[0]!=1||b[1]<1||b[1]>2||!b[2]||b[2]==255||
       !b[3]||b[3]>3||!le(b,6,2))return 3;
    for(unsigned i=0;i<2;i++){
      unsigned o=16+24*i;
      if(!(b[3]&(1<<i))){
        for(unsigned j=0;j<24;j++)if(b[o+j])return 4;
      }else if(b[1]==2 && le(b,o+20,4)>255)return 5;
    }
    std::cout<<+b[1]<<" "<<+b[2]<<" "<<le(b,4,2)<<" "<<le(b,6,2)<<" "<<le(b,8,4);
    for(unsigned i=0;i<2;i++){
      unsigned o=16+24*i;
      if(!(b[3]&(1<<i))){std::cout<<" -";continue;}
      for(int j=0;j<12;j+=4)std::cout<<" "<<signed32(le(b,o+j,4));
      if(b[1]==1)std::cout<<" "<<le(b,o+12,4)<<" "<<le(b,o+16,4)<<" "<<le(b,o+20,2)<<" "<<le(b,o+22,2);
      else std::cout<<" "<<signed32(le(b,o+12,4))<<" "<<le(b,o+16,2)<<" "<<le(b,o+18,2)<<" "<<le(b,o+20,4);
    }
    std::cout<<"\n";
  }
}
