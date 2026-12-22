#include "upright.hpp"
extern "C" int balance(const double* body,int cols,const double* gains,int width,
                      int n,const double* noise,double* result,int stride) {
    pendulum::Reduced axis{};
    return pendulum::checked(body,cols,gains,width,n,noise,axis,result,stride);
}
