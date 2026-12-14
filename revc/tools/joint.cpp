#include "movement.hpp"

// The unassisted controller has no contact or torque sensor.
struct EncodersOnly {
    void prepare(std::istream&,const Range&,const Job&) {}
    void adjust(servo::Target&,unsigned,int) {}
    void tick(const Articulation&,int) {}
    void report() {}
};
int main() { return execute<EncodersOnly>(); }
