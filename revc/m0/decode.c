// Receive one frame from a hypothetical serial peripheral. Transfer
// count, status and local time come from the independent receiver.
typedef struct {
    unsigned short table[256];
    unsigned session,bits,unit;
} Checksum;

typedef struct {
    unsigned low,high,top,expected,bits,status,elapsed;
} Transfer;

typedef struct {
    int u,v;
    unsigned bad;
} Received;

void receive(const Checksum* cfg,const Transfer* x,Received* r) {
    // Start with the least significant frame. A separate local timer
    // supplies expected, independent of the main motor reader.
    unsigned bad=(x->status!=7u || x->bits!=cfg->bits || x->elapsed>640u);
    unsigned data[3]={x->low,x->high,x->top};
    if(cfg->unit==12u) {
        if((x->low|x->high|x->top)&0xf000f000u)bad|=16u;
        data[0]=(x->low&4095u)|((x->low>>4)&0xfff000u)|(x->high<<24);
        // Only the low nibble of the last halfword occupies bits 28..31.
        data[1]=((x->high>>8)&15u)|((x->high>>12)&0xfff0u)|
                ((x->top&4095u)<<16)|((x->top&0xf0000u)<<12);
        data[2]=(x->top>>20)&255u;
    }
    unsigned u=data[0]&4095u,v=data[0]>>12&4095u;
    if((u-1u>=4094u) || (v-1u>=4094u))bad|=2u;
    unsigned sent=(data[0]>>24)|(data[1]<<8);
    int wide=cfg->bits==72u;
    if((sent^x->expected)&(wide ? ~0u:0xffffffu))bad|=4u;
    unsigned c=cfg->session^(wide?0:x->expected>>24);
    const unsigned char* bytes=(const unsigned char*)data;
    for(int k=0;k<6+wide;++k)
        c=((c&255u)<<8)^cfg->table[((c>>8)^bytes[k])&255u];
    unsigned got=wide?((data[1]>>24)|(data[2]<<8)):(data[1]>>16);
    if(got!=c)bad|=8u;
    r->u=(int)u-2048;
    r->v=(int)v-2048;
    r->bad=bad;
}
