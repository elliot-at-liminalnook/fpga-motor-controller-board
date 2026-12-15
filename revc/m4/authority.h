#pragma once
// The existing pulse limits remain active. These candidate policies ask
// whether a drive that can no longer make a requested voltage must stop.
// All methods latch through the caller. No automatic re-enable.
enum { AUTHORITY_STOP=8192u };
static inline __attribute__((always_inline)) unsigned clipping(
        unsigned how,unsigned *run,unsigned limited) {
    if(how>3u || limited>1u || *run>32u)return AUTHORITY_STOP;
    if(!how)return 0u;
    if(how==1u)return limited?(unsigned)AUTHORITY_STOP:0u;
    if(how==2u) {
        *run=limited?*run+1u:0u;
        return *run>=4u?(unsigned)AUTHORITY_STOP:0u;
    }
    // Track repeated limiting even if the phase occasionally fits.
    if(limited)*run+=3u;
    else if(*run)--*run;
    return *run>=12u?(unsigned)AUTHORITY_STOP:0u;
}
