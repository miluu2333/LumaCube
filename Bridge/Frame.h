#pragma once
#include <stdint.h>
#include <string.h>
struct Packet {
    uint8_t tiles[54], stepsLow, stepsHigh, stage, guide, tip;
    uint16_t steps() const {return stepsLow | (uint16_t(stepsHigh)<<8);}
    bool valid() const {
        if(stage>3 || guide>1 || (tip>=12 && tip!=255)) return false;
        for(uint8_t i=0;i<54;i++) if(tiles[i]>5) return false;
        return true;
    }
    uint8_t checksum() const {
        uint8_t crc=0;
        const uint8_t *bytes=(const uint8_t*)this;
        for(uint8_t i=0;i<sizeof(*this);i++){
            crc^=bytes[i];
            for(uint8_t j=0;j<8;j++) crc=(crc&128)?(crc<<1)^7:crc<<1;
        }
        return crc;
    }
};
static_assert(sizeof(Packet)==59,"Packet size");
struct Receiver {
    uint8_t index=0;
    Packet incoming;
    bool read(uint8_t b,Packet &out){
        if(!index){if(b==0xaa) index=1;return false;}
        if(index==1){index=b==0x55?2:(b==0xaa?1:0);return false;}
        if(index<sizeof(Packet)+2){
            ((uint8_t*)&incoming)[index++-2]=b;
            return false;
        }
        index=b==0xaa?1:0;
        if(b!=incoming.checksum() || !incoming.valid()) return false;
        out=incoming;
        return true;
    }
};
