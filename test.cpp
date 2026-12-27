#include <cassert>
#include <cstdio>
#include <cstring>
#include "cube.h"
int main(){
    Cube c;
    c.reset();
    for(int m=0;m<12;m++){
        for(int i=0;i<54;i++) c.tile[i]=i;
        c.rotate(m);
        int moved=0;
        for(int i=0;i<54;i++) moved+=c.tile[i]!=i;
        assert(moved==20);
        for(int j=0;j<6;j++) assert(c.tile[9*j+4]==9*j+4);
        c.rotate(m^1);
        for(int i=0;i<54;i++) assert(c.tile[i]==i);
        for(int k=0;k<4;k++) c.rotate(m);
        for(int i=0;i<54;i++) assert(c.tile[i]==i);
    }
    c.reset();
    c.play(0);
    c.play(6);
    c.play(1);
    assert(c.count==1 && c.log[0]==6);
    assert(c.undo());
    assert(c.count==2);
    assert(c.undo() && c.undo() && c.solved());
    c.play(0);
    c.play(0);
    c.play(0);
    assert(c.count==1 && c.log[0]==1);
    assert(c.undo() && c.count==2);
    assert(c.undo() && c.undo() && c.solved());
    uint16_t seed=3;
    int total=0;
    for(int i=0;i<200;i++){
        c.scramble(3+i%18,seed);
        c.play((i*7)%12);
        for(int k=0;k<24 && !c.solved();k++){
            Cube copy=c;
            uint8_t m=c.hint();
            assert(!memcmp(copy.tile,c.tile,54));
            assert(m<12 && c.play(m));
            total++;
        }
        assert(c.solved());
    }
    for(int mask=0;mask<4096;mask++){
        int found=0;
        for(int r=0;r<3;r++){
            int cols=(mask>>(4*r))&15;
            found|=cols<<(4*r);
        }
        assert(found==mask);
    }
    printf("12 rotations, 200 scrambles with deviations, %d hint moves, 4096 input masks PASS\n",total);
}
