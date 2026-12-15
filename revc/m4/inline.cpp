#define M4_EXTERNAL_LOAD
#include "live.cpp"
#include "front.hpp"

int main() {
    Cortex cpu("function.text");
    std::cout<<std::setprecision(12);
    std::string name;
    while(std::cin>>name) {
        Circuit trial;Front receiver;
        trial.name=name;
        trial.coupling=&receiver;
        trial.run(cpu);
        receiver.audit(trial);
    }
}
