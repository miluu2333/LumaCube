#include <WiFi.h>
#include <WebServer.h>
#include <esp_system.h>
#include "Frame.h"
#include "Page.h"

WebServer server(80);
Receiver receiver;
Packet current;
uint32_t lastFrame=0;
bool received=false;
char ssid[20],password[17];
void printAccess(){
    Serial.printf("\nWiFi: %s\nPassword: %s\nhttp://192.168.4.1/\n",ssid,password);
}
void state(){
    server.sendHeader("Cache-Control","no-store");
    if(!received || millis()-lastFrame>1500){
        server.send(503,"text/plain","No recent frame");
        return;
    }
    char tiles[55];
    for(int i=0;i<54;i++) tiles[i]='0'+current.tiles[i];
    tiles[54]=0;
    char body[160];
    snprintf(body,sizeof(body),
        "{\"tiles\":\"%s\",\"steps\":%u,\"stage\":%u,\"guide\":%u,\"tip\":%u}",
        tiles,unsigned(current.steps()),unsigned(current.stage),unsigned(current.guide),unsigned(current.tip));
    server.send(200,"application/json",body);
}
void setup(){
    Serial.begin(115200);
    Serial1.begin(38400,SERIAL_8N1,4,-1);
    WiFi.mode(WIFI_AP);
    // Credentials are generated once per power cycle.
    snprintf(ssid,sizeof(ssid),"LumaCube-%04X",unsigned(ESP.getEfuseMac()&0xffff));
    snprintf(password,sizeof(password),"%08X%08X",unsigned(esp_random()),unsigned(esp_random()));
    if(!WiFi.softAP(ssid,password,1,false,4)){
        Serial.println("AP start failed");
        return;
    }
    printAccess();
    server.on("/",HTTP_GET,[](){
        server.sendHeader("Location","/lesson");
        server.send(302,"text/plain","");
    });
    server.on("/lesson",HTTP_GET,[](){
        server.send_P(200,"text/html; charset=utf-8",LESSON);
    });
    server.on("/monitor",HTTP_GET,[](){
        server.send_P(200,"text/html; charset=utf-8",PAGE);
    });
    server.on("/state",HTTP_GET,state);
    server.begin();
}
void loop(){
    if(Serial.available() && Serial.read()=='?') printAccess();
    while(Serial1.available()){
        if(receiver.read(uint8_t(Serial1.read()),current)){
            lastFrame=millis();
            received=true;
        }
    }
    server.handleClient();
    delay(1);
}
