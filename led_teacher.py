"""Optional local teaching bridge for francoisgeorgy/led-cube-python."""
import argparse
import json
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.request import urlopen
from urllib.error import URLError
from secrets import token_urlsafe
from queue import Queue, Full
from threading import Thread

HERE=Path(__file__).resolve().parent
FACES='URFDLB'
# The upstream renderer uses yellow up, green right and red front.
DISPLAY_COLORS=dict(zip('ygrwbo','wrgoyb'))
def decode_step(data):
    before=data['before']
    m=data['move']
    if type(m) is not int or not 0<=m<12:
        raise ValueError('Unknown move')
    if not isinstance(before,list) or len(before)!=54 or any(type(x) is not int or x not in range(6) for x in before):
        raise ValueError('Invalid state')
    if any(before[i*9+4]!=i or before.count(i)!=9 for i in range(6)):
        raise ValueError('Invalid colors')
    return ''.join(FACES[x] for x in before), FACES[m//2]+("'" if m&1 else '')

def project(cube,move_class,state,move):
    cube.init_from_faces(state)
    cube.redraw_cube()
    cube.move_cube(move_class(move))

class Teacher(BaseHTTPRequestHandler):
    def reply(self,status,body=b'',mime='text/plain'):
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path=='/lesson':
            self.reply(200,self.server.page,'text/html; charset=utf-8')
        elif self.path=='/state' and self.server.source:
            try:
                with urlopen(self.server.source+'/state',timeout=1) as response:
                    data=response.read(1024)
                self.reply(200,data,'application/json')
            except (OSError,URLError):
                self.reply(503)
        else:self.reply(404)
    def do_POST(self):
        if self.path!='/project' or self.headers.get('X-Classroom')!=self.server.token:
            return self.reply(403)
        try:
            n=int(self.headers['Content-Length'])
            if not 0<n<=1024:raise ValueError
            step=decode_step(json.loads(self.rfile.read(n)))
            self.server.jobs.put_nowait(step)
        except (KeyError,TypeError,ValueError):
            return self.reply(400)
        except Full:
            return self.reply(429)
        self.reply(202)

def load_renderer():
    # Only the upstream autonomous demo uses twophase.solver.
    # Import the renderer with a deferred solver to avoid building its
    # precomputed tables during a lesson. Restore import state afterwards.
    from types import ModuleType
    import twophase
    def deferred_solve(*args,**kwargs):
        from twophase.solver import solve
        return solve(*args,**kwargs)
    if 'twophase.solver' in sys.modules:
        from examples.rubik import rubik as upstream
    else:
        module=ModuleType('twophase.solver')
        module.solve=deferred_solve
        sys.modules['twophase.solver']=module
        twophase.solver=module
        try:
            from examples.rubik import rubik as upstream
        finally:
            del sys.modules['twophase.solver']
            del twophase.solver
    original_color=upstream.get_color
    upstream.get_color=lambda value: original_color(DISPLAY_COLORS[value])
    return upstream

def run():
    parser=argparse.ArgumentParser()
    parser.add_argument('--source',default='',help='optional LumaCube base URL')
    parser.add_argument('--simulate',action='store_true',help='use the upstream screen simulator')
    args=parser.parse_args()
    sys.argv=[sys.argv[0],'--led-chain','4' if args.simulate else '3','--led-parallel','3' if args.simulate else '2']
    upstream=load_renderer()
    from examples.rubik.cubie.Move import Move
    cube=upstream.Rubik()
    cube.setup()
    cube.reset_cube()
    with HTTPServer(('127.0.0.1',8766),Teacher) as server:
        server.token=token_urlsafe(24)
        server.jobs=Queue(maxsize=2)
        server.source=args.source.rstrip('/')
        page=(HERE/'docs/index.html').read_text(encoding='utf8')
        server.page=page.replace('const projection=null;',f'const projection="{server.token}";').replace('const remote=location.pathname',f'const remote={bool(args.source).__str__().lower()} && location.pathname').encode()
        Thread(target=server.serve_forever,daemon=True).start()
        print('http://127.0.0.1:8766/lesson',flush=True)
        try:
            while True:
                state,move=server.jobs.get()
                try: project(cube,Move,state,move)
                except Exception as error:print('LED Cube:',error,flush=True)
        except KeyboardInterrupt:pass
        finally:
            server.shutdown()
            cube.clear()

if __name__=='__main__':run()
