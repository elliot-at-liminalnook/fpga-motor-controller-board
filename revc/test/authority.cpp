#include "../m4/authority.h"
#include <iostream>
#include <stdexcept>
static void require(bool ok) {if(!ok)throw std::logic_error("bad clipping state");}
int main() {
    unsigned n=0;
    for(unsigned mode=0;mode<4;mode++)for(unsigned word=0;word<(1u<<14);word++) {
        unsigned run=0;
        int score=0;
        for(int t=0;t<14;t++) {
            unsigned high=(word>>t)&1u;
            int prior=0,maximum=0;
            for(int i=t;i>=0;--i) {
                prior+=(word&(1u<<i))?3:-1;
                if(prior>maximum)maximum=prior;
            }
            // A positive prefix of the reversed stream is a recent
            // suffix in forward time. This yields a separate reference.
            score=maximum;
            bool four=t>=3 && ((word>>(t-3))&15u)==15u;
            bool expected=(mode==1 && high) || (mode==2 && four) || (mode==3 && score>=12);
            require(bool(clipping(mode,&run,high))==expected);
            if(expected)break;
        }
        ++n;
    }
    unsigned bad=0;
    require(clipping(5,&bad,0)==AUTHORITY_STOP);
    require(clipping(0,&bad,3)==AUTHORITY_STOP);
    std::cout<<n<<" clipping histories and invalid settings\n";
}
