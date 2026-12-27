#pragma once
#include <stdint.h>
#ifdef __AVR__
#include <avr/pgmspace.h>
#define FLASH PROGMEM
#define READ(p) pgm_read_byte(p)
#else
#define FLASH
#define READ(p) (*(p))
#endif
#include "turns.h"

struct Cube {
    uint8_t tile[54], log[192], count, history[192], size;
    void reset() {
        count=size=0;
        for(uint8_t i=0;i<54;i++) tile[i]=i/9;
    }
    bool solved() const {
        for(uint8_t i=0;i<54;i++) if(tile[i]!=i/9) return false;
        return true;
    }
    void rotate(uint8_t m) {
        for(uint8_t k=0;k<5;k++){
            const uint8_t *p=cycles[m/2][k];
            uint8_t a=READ(p), b=READ(p+1), c=READ(p+2), d=READ(p+3);
            if(m&1){uint8_t t=b;b=d;d=t;}
            uint8_t t=tile[d];
            tile[d]=tile[c]; tile[c]=tile[b]; tile[b]=tile[a]; tile[a]=t;
        }
    }
    bool play(uint8_t m, bool record=true) {
        if(m>=12) return false;
        // Opposite faces commute. Combine the trailing block of one axis
        // into at most two quarter turns per face, keeping the latest face last.
        uint8_t start=count, power=(m&1)?3:1;
        const uint8_t face=m/2;
        while(start && (log[start-1]/2)%3==face%3){
            --start;
            if(log[start]/2==face) power+=log[start]&1?3:1;
        }
        power%=4;
        uint8_t keep=start;
        for(uint8_t i=start;i<count;i++) if(log[i]/2!=face) ++keep;
        const uint8_t needed=power==3?1:power;
        if(keep+needed>sizeof(log)) return false;
        keep=start;
        for(uint8_t i=start;i<count;i++) if(log[i]/2!=face) log[keep++]=log[i];
        count=keep;
        if(power) log[count++]=face*2+(power==3);
        if(power==2) log[count++]=face*2;
        rotate(m);
        if(record){
            if(size==sizeof(history)){
                for(uint8_t i=1;i<size;i++) history[i-1]=history[i];
                --size;
            }
            history[size++]=m;
        }
        if(solved()) count=size=0;
        return true;
    }
    bool undo(){
        if(!size || !play(history[size-1]^1,false)) return false;
        if(size) --size;
        return true;
    }
    bool search(uint8_t depth,uint8_t prev,uint8_t &first) {
        if(solved()) return true;
        if(!depth) return false;
        for(uint8_t m=0;m<12;m++) {
            if(m==(prev^1)) continue;
            rotate(m);
            bool found=search(depth-1,m,first);
            rotate(m^1);
            if(found){first=m;return true;}
        }
        return false;
    }
    uint8_t hint() {
        if(!count) return 255;
        uint8_t move=255;
        // At most 3 quarter turns. Always preserve the original state.
        for(uint8_t depth=1;depth<=3 && depth<count;depth++)
            if(search(depth,255,move)) return move;
        return log[count-1]^1;
    }
    void scramble(uint8_t length,uint16_t &seed) {
        reset();
        while(count<length){
            seed=uint16_t(seed*25173UL+13849);
            uint8_t m=(seed>>8)%12;
            if(!count || log[count-1]/2!=m/2) play(m);
        }
    }
};
static const uint8_t snake[9] FLASH={0,1,2,5,4,3,6,7,8};
