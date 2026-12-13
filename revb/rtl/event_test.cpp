#include "Vevent_store.h"
#include <cassert>
#include <iostream>
Vevent_store s;
unsigned long long stamp=0;
void cycle(){
 s.clk=0;s.eval();s.clk=1;s.eval();stamp=s.rst?0:stamp+1;
}
void sample(int x){
 for(int k=0;k<6;k++)s.payload[k]=x+1000*k;
 s.tick=1;cycle();s.tick=0;
 for(int k=0;k<16;k++)cycle();
}
int main(){
 s.rst=1;cycle();s.rst=0;
 for(int j=0;j<251;j++)sample(j);
 auto expected=stamp;
 s.cause=3;cycle();s.cause=8;
 for(int j=251;j<310;j++)sample(j);
 assert(s.first_code==3 && s.first_time==expected);
 assert(s.frozen && s.count==200 && s.oldest==101 && s.gaps==9);
 for(int j=101;j<=300;j++){
   for(int w=0;w<16;w++){
     s.address=(j%200)*16+w;cycle();
     int expect=w<4?(w==0?17*j+(j>=251):0):(w%2==0?j+1000*((w-4)/2):0);
     assert(s.word==expect);
   }
 }
 s.inhibited=s.clear=1;cycle();assert(s.frozen);s.cause=s.inhibited=0;cycle();assert(s.frozen);
 // A clear held through a fault or through entry to inhibition must not erase evidence.
 s.inhibited=1;cycle();assert(s.frozen && s.first_code==3);
 s.clear=0;cycle();s.clear=1;cycle();assert(!s.frozen && !s.count && !s.gaps && !s.first_code);
 s.clear=0;s.cause=1;
 sample(0);s.cause=0;cycle();s.clear=1;cycle();
 assert(s.first_code==1 && s.count==1); // no erase during post-trigger capture
 s.clear=0;
 for(int i=1;i<50;i++)sample(i);
 assert(s.frozen && s.count==50 && !s.oldest);s.address=80*16;cycle();assert(!s.word);
 s.rst=1;cycle();s.rst=0;s.cause=0;s.tick=1;cycle();cycle();assert(s.gaps==1);
 std::cout<<"PASS event history 3200 words, first fault, wrap, early trigger, clear, gap\n";
}
