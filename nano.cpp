#include <avr/io.h>
#include <util/delay.h>
#include "cube.h"
#include "Bridge/Frame.h"
Cube cube;
uint8_t pixels[162];
static const uint8_t colors[6][3] FLASH={
    {10,10,10},{0,32,0},{30,0,0},{6,30,0},{22,22,0},{0,0,32}
}; // GRB, reduced intensity
void show(){
    uint8_t hi=PORTB|1, lo=PORTB&~1, b;
    uint8_t *p=pixels;
    uint8_t n=sizeof pixels;
    // D8, 16 MHz. Each bit uses 20 cycles, falling at 5 or 10.
    asm volatile(
        "ld %[b],%a[p]+\n"
        "1:\n"
        ".rept 7\n"
        "out %[port],%[hi]\n"
        ".rept 2\n nop\n .endr\n"
        "sbrs %[b],7\n out %[port],%[lo]\n"
        ".rept 4\n nop\n .endr\n"
        "out %[port],%[lo]\n lsl %[b]\n"
        ".rept 9\n nop\n .endr\n"
        ".endr\n"
        "out %[port],%[hi]\n"
        ".rept 2\n nop\n .endr\n"
        "sbrs %[b],7\n out %[port],%[lo]\n"
        ".rept 4\n nop\n .endr\n"
        "out %[port],%[lo]\n dec %[n]\n breq 2f\n"
        "ld %[b],%a[p]+\n .rept 4\n nop\n .endr\n rjmp 1b\n 2:\n"
        : [p]"+e"(p),[b]"=&r"(b),[n]"+r"(n)
        : [port]"I"(_SFR_IO_ADDR(PORTB)),[hi]"r"(hi),[lo]"r"(lo)
        : "memory","cc");
    _delay_us(350);
}
void render(uint8_t hint=255,uint8_t phase=0){
    uint8_t marker=255;
    if(hint<12) marker=READ(&edges[hint/2][hint&1?11-phase:phase]);
    for(uint8_t f=0;f<6;f++){
        for(uint8_t j=0;j<9;j++){
            uint8_t pos=READ(&snake[j]);
            uint8_t *dst=pixels+3*(f*9+j);
            uint8_t c=cube.tile[f*9+pos];
            for(uint8_t k=0;k<3;k++) dst[k]=READ(&colors[c][k]);
            if(f*9+pos==marker || (hint<12 && f==hint/2 && pos==4 && phase%2==0))
                dst[0]=dst[1]=dst[2]=42;
        }
    }
    show();
}
uint16_t scan(){
    uint16_t mask=0;
    for(uint8_t r=0;r<3;r++){
        DDRD=1<<(r+2);
        _delay_us(20);
        uint8_t col=(~PIND>>5)&7;
        col|=!(PINB&2)?8:0;
        mask|=uint16_t(col)<<(r*4);
        DDRD=0;
    }
    return mask;
}
void animate(uint8_t move){
    // The selected face is already in its final state. Only animate
    // the four adjacent strips, one LED per step.
    const uint8_t f=move/2;
    uint8_t saved[12];
    for(uint8_t i=0;i<12;i++) saved[i]=cube.tile[READ(&edges[f][i])];
    for(uint8_t step=1;step<=3;step++){
        uint8_t offset=(move&1)?9+step:3-step;
        for(uint8_t i=0;i<12;i++){
            cube.tile[READ(&edges[f][i])]=saved[(i+offset)%12];
        }
        render();
        if(step<3) _delay_ms(95);
    }
}
void flash(uint8_t level){
    for(uint8_t &v:pixels) v=level;
    show();
    _delay_ms(95);
    render();
}
void tx(uint8_t value){
    while(!(UCSR0A & _BV(UDRE0))) {}
    UDR0=value;
}
void report(uint16_t steps,uint8_t stage,bool guide,uint8_t tip){
    Packet p;
    memcpy(p.tiles,cube.tile,54);
    p.stepsLow=steps;
    p.stepsHigh=steps>>8;
    p.stage=stage;
    p.guide=guide;
    p.tip=tip;
    tx(0xaa);tx(0x55);
    const uint8_t *bytes=(const uint8_t*)&p;
    for(uint8_t i=0;i<sizeof(p);i++) tx(bytes[i]);
    tx(p.checksum());
}
int main(){
    UBRR0=25; // 38400 baud at 16 MHz
    UCSR0B=_BV(TXEN0);
    UCSR0C=_BV(UCSZ01)|_BV(UCSZ00);
    uint16_t steps=0;
    uint8_t heartbeat=0;
    DDRD=0;
    PORTD=0xe0; // D5..7 pullups, D2..4 high impedance until selected
    DDRB=1;
    PORTB=2; // D9 pullup, D8 output
    cube.reset();
    render();
    bool teach=true;
    uint8_t stage=0,tip=255,phase=0,stable=0;
    uint16_t raw=0,held=0,seed=41,ticks=0;
    const uint8_t lengths[]={3,6,12,20};
    while(true){
        _delay_ms(5);
        ++seed;
        uint16_t state=scan();
        if(++heartbeat>=25){
            report(steps,stage,teach,tip);
            heartbeat=0;
        }
        if(state!=raw){raw=state;stable=0;}
        else if(stable<4) ++stable;
        if(stable==4){
            if(!held && raw){held=raw;ticks=0;}
            if(held){
                if(raw && raw!=held){
                    if(ticks<24 && (held&raw)==held) held=raw;
                    else if((held&raw)!=raw) held=0xffff;
                }
                if(ticks<1000) ++ticks;
                if(!raw){
                    for(uint8_t f=0;f<6;f++){
                        uint16_t pair=uint16_t(3)<<(2*f);
                        if(held==pair && ticks>=180){
                            if(f==0) teach=!teach;
                            if(f==2){cube.scramble(lengths[stage],seed);teach=true;steps=0;}
                            if(f==3 && ticks>=550){cube.reset();steps=0;}
                            if(f==1 && cube.undo()) ++steps;
                            if(f==4){stage=(stage+1)%4;flash(8+stage*6);}
                            if(f==5 && cube.count){
                                uint8_t move=cube.hint();
                                if(cube.play(move)){++steps;animate(move);}
                            }
                        }else if(held==(uint16_t(1)<<(2*f)) || held==(uint16_t(2)<<(2*f))){
                            const uint8_t move=2*f+bool(held&0xaaa);
                            if(!cube.play(move)) flash(20);
                            else {
                                ++steps;
                                animate(move);
                                if(cube.solved()) flash(27);
                            }
                        }
                    }
                    held=0;
                    phase=0;
                    tip=teach?cube.hint():255;
                    render();
                    report(steps,stage,teach,tip);
                    heartbeat=0;
                }
            }
        }
        static uint8_t frame=0;
        if(tip<12 && !held && ++frame>=15){
            frame=0;
            render(tip,phase);
            phase=(phase+1)%12;
        }
    }
}
