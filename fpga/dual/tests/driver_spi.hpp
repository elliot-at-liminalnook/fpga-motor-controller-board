// Independent DRV8353 register model. TI SLVSDY6A pp53-55, 57, 59-63.
// SDO changes on rising SCLK. SDI arrives on falling SCLK. Sleep invalidates
// settings. An unread or unwritten setting must never count as configured.
// Ignores pin delays and lock modes. The standalone timing harness covers edges.
#pragma once
struct DriverSpi {
    unsigned reg[16]{}, rx=0, count=0, writes=0, reads=0, passes=0, overlap=0, corrupt=0;
    bool prev=true, clock=false, out=true, checked=false;
    bool tick(bool en, bool cs, bool clk, bool data, bool adc_cs, bool adc_data) {
        if (!cs && !adc_cs) overlap++;
        if (!en) {
            checked=false;
            writes=reads=0;
            prev=true;
            clock=clk;
            return cs ? adc_data : true;
        }
        if (prev && !cs) { count=0; rx=0; out=true; }
        if (!cs && !clock && clk && count>=5 && count<16) {
            unsigned addr=(rx>>(count-5))&15;
            unsigned answer=addr==0 ? 0 : (writes & (1u<<addr)) ? reg[addr] : 0x7ffu;
            if (addr==corrupt && corrupt) answer ^= 1;
            out=(answer>>(15-count))&1;
        }
        if (!cs && clock && !clk) { rx=(rx<<1)|data; count++; }
        if (!prev && cs && count==16) {
            unsigned addr=(rx>>11)&15;
            if (!(rx&0x8000)) {
                reg[addr]=rx&0x7ff;
                writes |= 1u<<addr;
                reads &= ~(1u<<addr);
                checked=false;
            } else if (addr) reads |= 1u<<addr;
            else if (writes==0x7c && reads==0x7c && reg[2]==0x400 && reg[3]==0x380 &&
                     reg[4]==0x380 && reg[5]==0x329 && reg[6]==0x2a3 && !corrupt) {
                checked=true; passes++;
            }
        }
        prev=cs; clock=clk;
        return cs ? adc_data : out;
    }
};
