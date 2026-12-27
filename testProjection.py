from led_teacher import decode_step,project,DISPLAY_COLORS,FACES
from examples.rubik.utils import face_to_color,color_to_face
from examples.rubik.cubie.utils import check_valid_cube,string_representation
from examples.rubik.cubie.Move import Move
from pathlib import Path
import json,random
cycles=json.loads(Path('turns.js').read_text().split('=')[1].split(';')[0])
class Model:
    def init_from_faces(self,facelets):
        self.cube=check_valid_cube(face_to_color(facelets))
    def redraw_cube(self):pass
    def move_cube(self,m):self.cube.move(m)
def turn(state,m):
    result=state[:]
    for a,b,c,d in cycles[m//2]:
        if m%2: b,d=d,b
        result[a],result[b],result[c],result[d]=state[d],state[a],state[b],state[c]
    return result
model=Model()
assert ''.join(DISPLAY_COLORS[c] for c in 'ygrwbo')=='wrgoyb'
state=[i//9 for i in range(54)]
rng=random.Random(10)
for i in range(100):
    for m in range(12):
        start,move=decode_step({'before':state,'move':m})
        project(model,Move,start,move)
        got=color_to_face(string_representation(model.cube))
        expected=''.join(FACES[x] for x in turn(state,m))
        assert got==expected,(i,m,got,expected)
    state=turn(state,rng.randrange(12))
print('LED Cube model: 100 states, 12 directions each, all equivalent')
