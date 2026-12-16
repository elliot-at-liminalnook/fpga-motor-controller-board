#pragma once
// Arithmetic emulation and operation counting for the embedded study.
// N stores a double but rounds the result of EVERY operation according to a
// global policy, so one compiled servo can run as:
//   kind 0  exact double (must reproduce the frozen servo bit for bit)
//   kind 1  IEEE float32: each +,-,*,/,sqrt result rounded to float. Double
//           rounding through double is exact for these five operations
//           (53 >= 2*24+2 bits). Transcendentals are computed in double and
//           rounded once, i.e. better than a typical float libm (<=1 ulp).
//   kind 2  one global signed fixed-point format Q(31-F).F in SI units:
//           round to 2^-F and saturate at +-2^(31-F). This is a PESSIMISTIC
//           model of fixed point: a real design scales every signal.
// Every operation is counted in the current phase (0 inner, 1 outer).
#include <cmath>
#include <cstdint>
#include <limits>

namespace study { namespace emb {

enum Op {ADD,MUL,DIV,SQRT,CMP,EXP,TANH,TRIG,CBRT,SAT,CALL,NOPS};
struct Counts { double n[NOPS]{}; };
inline Counts ops[2];
inline int phase=0;
inline int kind=0;
inline int frac=24;

inline double fix(double x) {
    if(kind==0) return x;
    if(kind==1) return double(float(x));
    const double s=std::ldexp(1.,frac), lim=std::ldexp(1.,31-frac);
    if(!std::isfinite(x)) {ops[phase].n[SAT]+=1; return x>0?lim:-lim;}
    double y=std::nearbyint(x*s)/s;
    if(y>=lim) {ops[phase].n[SAT]+=1; return lim-1./s;}
    if(y<-lim) {ops[phase].n[SAT]+=1; return -lim;}
    return y;
}
inline void count(Op k,double m=1.) {ops[phase].n[k]+=m;}

struct N {
    double v=0.;
    N()=default;
    N(double x):v(fix(x)) {}   // constants and inputs are rounded on entry
    static N raw(double x) {N r; r.v=x; return r;}
    explicit operator bool() const {return v!=0.;}
    N operator-() const {return raw(-v);}
    N& operator+=(N b) {count(ADD); v=fix(v+b.v); return *this;}
    N& operator-=(N b) {count(ADD); v=fix(v-b.v); return *this;}
    N& operator*=(N b) {count(MUL); v=fix(v*b.v); return *this;}
};
inline N lift(N x) {return x;}
inline N lift(double x) {return N(x);}
inline N lift(int x) {return N(double(x));}
#define EMB_BIN(op,K) \
  inline N operator op(N a,N b) {count(K); return N::raw(fix(a.v op b.v));} \
  inline N operator op(N a,double b) {return a op N(b);} \
  inline N operator op(double a,N b) {return N(a) op b;}
EMB_BIN(+,ADD) EMB_BIN(-,ADD) EMB_BIN(*,MUL) EMB_BIN(/,DIV)
#undef EMB_BIN
#define EMB_CMP(op) \
  inline bool operator op(N a,N b) {count(CMP); return a.v op b.v;} \
  inline bool operator op(N a,double b) {return a op N(b);} \
  inline bool operator op(double a,N b) {return N(a) op b;}
EMB_CMP(<) EMB_CMP(>) EMB_CMP(<=) EMB_CMP(>=) EMB_CMP(==) EMB_CMP(!=)
#undef EMB_CMP

template<class A,class B> inline N min(A a,B b) {N x=lift(a),y=lift(b); return y<x?y:x;}
template<class A,class B> inline N max(A a,B b) {N x=lift(a),y=lift(b); return x<y?y:x;}
template<class A,class B,class C> inline N clamp(A a,B lo,C hi) {
    N x=lift(a),l=lift(lo),h=lift(hi);
    return x<l?l:(h<x?h:x);
}
inline N abs(N a) {count(CMP); return N::raw(std::fabs(a.v));}
inline N sq(N a) {return a*a;}
inline N sqrt(N a) {count(SQRT); return N::raw(fix(std::sqrt(a.v)));}
inline N cbrt(N a) {count(CBRT); return N::raw(fix(std::cbrt(a.v)));}
inline N expm1(N a) {count(EXP); return N::raw(fix(std::expm1(a.v)));}
inline N tanh(N a) {count(TANH); return N::raw(fix(std::tanh(a.v)));}
inline N sin(N a) {count(TRIG); return N::raw(fix(std::sin(a.v)));}
inline N cos(N a) {count(TRIG); return N::raw(fix(std::cos(a.v)));}
inline double D(N a) {return a.v;}
inline double D(double a) {return a;}

struct VN {
    N a=0.,b=0.;
    VN operator+(VN o) const {return {a+o.a,b+o.b};}
    VN operator*(N x) const {return {a*x,b*x};}
    N dot(VN o) const {return a*o.a+b*o.b;}
    static VN axis(N rotor) {return {-sin(rotor),cos(rotor)};}
};
}} // namespace study::emb
