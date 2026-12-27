#include "Bridge/Frame.h"
#include "cube.h"
#include <cassert>
#include <cstdio>
int main(){
    Cube c;
    c.reset();
    c.play(0);
    Packet p={},out={};
    memcpy(p.tiles,c.tile,54);
    p.stage=1;p.guide=1;p.tip=c.hint();p.stepsLow=1;
    Receiver r;
    uint8_t data[62]={0xaa,0x55};
    memcpy(data+2,&p,59);
    data[61]=p.checksum();
    for(int i=0;i<62;i++){
        data[i]^=1;
        for(uint8_t v:data) assert(!r.read(v,out));
        data[i]^=1;
        bool found=false;
        for(uint8_t v:data) if(r.read(v,out)) found=true;
        assert(found && !memcmp(&p,&out,sizeof(p)));
    }
    for(int n=0;n<62;n++){
        for(int i=0;i<n;i++) r.read(data[i],out);
        bool found=false;
        for(int i=0;i<2;i++) for(uint8_t v:data) if(r.read(v,out)) found=true;
        assert(found && !memcmp(&p,&out,sizeof(p)));
    }
    printf("62 damaged bytes and 62 truncated frames: PASS\n");
}
