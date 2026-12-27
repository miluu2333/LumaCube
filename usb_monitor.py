"""Local read-only monitor for a Nano connected by USB."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from time import monotonic
import serial

PAGE=(Path(__file__).parent/'docs/光格3D.html').read_bytes()
LESSON=(Path(__file__).parent/'docs/index.html').read_bytes()

def decode(frame):
    crc=0
    for byte in frame[2:-1]:
        crc^=byte
        for _ in range(8):
            crc=((crc<<1)^(7 if crc&128 else 0))&255
    if crc!=frame[-1] or max(frame[2:56])>5 or frame[58]>3 or frame[59]>1 or 12<=frame[60]<255:
        return None
    return dict(tiles=''.join(map(str,frame[2:56])),steps=frame[56]+256*frame[57],
                stage=frame[58],guide=frame[59],tip=frame[60])

def get_state(port,buf):
    buf.extend(port.read(port.in_waiting))
    latest=None
    while len(buf)>=62:
        start=buf.find(b'\xaa\x55')
        if start<0:
            del buf[:-1]
            break
        del buf[:start]
        if len(buf)<62: break
        frame=decode(buf[:62])
        if frame:
            latest=frame
            del buf[:62]
        else:
            del buf[:1]
    return latest

class Monitor(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ('/','/monitor','/lesson'):
            self.send_response(302 if self.path=='/' else 200)
            if self.path=='/':
                self.send_header('Location','/lesson')
                self.end_headers()
                return
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(LESSON if self.path=='/lesson' else PAGE)
        elif self.path=='/state':
            try:
                frame=get_state(self.server.serial,self.server.buf)
            except (serial.SerialException,OSError):
                self.send_error(503)
                return
            if frame:
                self.server.latest=frame
                self.server.updated=monotonic()
            if monotonic()-self.server.updated>1.5:
                self.send_error(503)
                return
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            self.wfile.write(json.dumps(self.server.latest).encode())
        else:
            self.send_error(404)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('port',help='Nano USB serial port, e.g. COM5')
    args=parser.parse_args()
    with serial.Serial(args.port,38400,timeout=0) as port, HTTPServer(('127.0.0.1',8765),Monitor) as server:
        server.serial=port
        server.buf=bytearray()
        server.updated=float('-inf')
        print('http://127.0.0.1:8765/lesson')
        server.serve_forever()
