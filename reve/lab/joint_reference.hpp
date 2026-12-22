// Discrete mechanical reference with a piecewise constant input torque.
// This comparison bypasses sensing and electrical actuation intentionally.
#include "../../revc/plant/effort.hpp"

extern "C" int run_mechanical(int n,int steps,double hz,double total,const double* input,double* out) {
    if(n<1 || n>200000 || steps<1 || steps>16 || hz<0 || total<.0001)return -1;
    effort::Setting s{};
    s.J=total;
    s.efficiency=1.;
    s.fixture=hz;
    effort::Stand stand;
    stand.setup(s);
    for(int k=0;k<n;k++) {
        double avg=0.;
        for(int j=0;j<steps;j++) {
            double value=stand.reaction();
            stand.step(input[k],0.,effort::h/steps);
            avg+=.5*(value+stand.reaction())/steps;
        }
        double* row=out+6*k;
        row[0]=avg;row[1]=stand.reaction();
        row[2]=stand.body.rotor.q;row[3]=stand.body.output.q;
        row[4]=stand.mech_error;row[5]=stand.body.drive;
    }
    return 0;
}
