#include "../m4/curvature.h"
#include <iostream>
#include <stdexcept>

static unsigned comparisons=0,slow=0,local=0;
static void verify(const int *p,int n,int start,unsigned alarm) {
    CurveState s{};
    for(int j=0;j<n;j++) {
        AnglePacket in{unsigned(p[j]+start)&65535u,0u,0xfffffffdu+unsigned(j),
                       0xffffff00u+8400*unsigned(j),1u,1u};
        AngleResult out{};
        curve_check(&in,&s,&out);
        if(out.stop!=(j==n-1?alarm:0u))throw std::logic_error("Wrong history flag");
        if(out.stop) {
            // Original packet replayed and mangled after the trip.
            in.good=0;
            curve_check(&in,&s,&out);
            if(out.stop!=alarm)throw std::logic_error("Lost first reason");
        }
        ++comparisons;
    }
}
int main() {
    for(int start=0;start<65536;start++) {
        int d=start%2?1:-1;
        int freeze[]{0,d*14,d*28,d*42,d*56,d*56,d*56};
        int gentle[]{0,d*14,d*28,d*42,d*56,d*63,d*70};
        int spike[]{0,0,d*21};
        int high[]{0,0,d*64};
        int legacy[]{0,0,d*65};
        verify(freeze,7,start,ANGLE_HISTORY);
        verify(gentle,7,start,0u);
        verify(spike,3,start,ANGLE_LOCAL);
        verify(high,3,start,ANGLE_LOCAL);
        verify(legacy,3,start,ANGLE_ACCEL);
        ++slow;
        local+=2;
    }
    int boundary[]{0,9,18,26,26,26,26};
    int past[]{0,9,18,27,27,27,27};
    verify(boundary,7,65529,0);
    verify(past,7,65529,ANGLE_HISTORY);
    std::cout<<"{\"frames\":"<<comparisons<<",\"slow\":"<<slow
             <<",\"local\":"<<local<<",\"thresholds\":2}\n";
}
