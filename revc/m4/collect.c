// One relocatable arithmetic entry. All timer acquisition remains in
// the simulator. No boot code, interrupt vectors or peripheral writes.
#include "edges.h"

void receive(const FrameEdges *packet,EdgeHistory *history,Estimate *out) {
    collect_edges(history,packet,out);
}
