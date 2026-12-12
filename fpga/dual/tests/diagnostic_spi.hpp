// Two converters sharing a command bus. Return the previous conversion.
// Nominal attached motor, stopped, healthy temperature sensors. A bit-7
// write actually changes the comparator latch in this model. No analog
// delay here. sim/14 includes the reference and monitor filters.
#pragma once
struct DiagnosticSpi {
    unsigned rx=0, bits=0, mux=0, pin=0, config=0, drive=0, value=0;
    unsigned high=0, low=0;
    bool last_cs=true, last_clk=false, trip=true, last_clear=false;
    bool a=false,b=false;
    void tick(bool cs, bool clk, bool data, bool clear) {
        if (last_cs && !cs) { rx=0; bits=0; }
        if (!cs && clk && !last_clk) { rx=(rx<<1)|unsigned(data); ++bits; }
        if (!last_cs && cs) {
            if (bits==24 && (rx>>16)==8) {
                switch((rx>>8)&255) {
                    case 5: pin=rx&255; break;
                    case 7: config=rx&255; break;
                    case 9: drive=rx&255; break;
                    case 11: value=rx&255; break;
                }
            } else if (bits==12 && (rx&2048)) mux=(rx>>7)&7;
        }
        bool pulling=(pin&config&128) && !((drive|value)&128);
        if(pulling)trip=true;
        else if(clear && !last_clear)trip=false;
        if(!last_cs && cs) {
            high=low=2048;
            if(mux==2)high=low=400;
            if(mux==3)high=400;
            if(mux==4)low=trip?100:3900;
            if(mux==7){high=pulling?0:2880;low=pulling?0:3030;}
        }
        unsigned mask=(!cs && bits<12) ? 2048u>>bits : 0;
        a=high&mask; b=low&mask;
        last_cs=cs; last_clk=clk; last_clear=clear;
    }
};
