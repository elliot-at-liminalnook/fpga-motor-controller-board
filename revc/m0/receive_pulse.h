// Offline trial. Both functions use snapshots. There is no peripheral setup.
#pragma once
typedef struct {
    unsigned short table[256];
    unsigned session;
} TagSetup;
typedef struct {
    unsigned short word[8];
    unsigned sequence,received,status,elapsed,now,previous,older;
} PulsePacket;
typedef struct {
    unsigned bad,sequence,epoch,center,expected[3];
    int report_u,report_v;
} Anticipated;
typedef struct {
    unsigned sequence,flags;
    unsigned short rise[3],fall[3];
} EdgeBank;
typedef struct {
    unsigned bad,largest,displacement;
} CaptureDecision;
