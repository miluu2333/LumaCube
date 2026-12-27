from pathlib import Path
def read(name):return Path(name).read_text(encoding='utf8')
notice='<!-- min2phase.js\n'+read('vendor/min2phase.MIT.txt')+'\n-->\n'
page=notice+read('demo.html').replace('<link rel="stylesheet" href="studio.css">','<style>'+read('studio.css')+'</style>')
for name in ['turns.js','camera.js','min2phase.js','solver.js','demo.js']:
    attr=' id="engine" type="text/plain"' if name=='min2phase.js' else ''
    page=page.replace('<script src="'+name+'"></script>','<script'+attr+'>'+read(name)+'</script>')
assert '</script>' not in read('min2phase.js')
assert ')WEB"' not in page
Path('docs/光格3D.html').write_text(page,encoding='utf8')
lesson=notice+read('lesson.html').replace('<link rel="stylesheet" href="lesson.css">','<style>'+read('lesson.css')+'</style>')
for name in ['turns.js','min2phase.js','board.js','connect.js','lesson.js']:
    lesson=lesson.replace('<script src="'+name+'"></script>','<script>'+read(name)+'</script>')
assert ')WEB"' not in lesson
Path('docs/index.html').write_text(lesson,encoding='utf8')
header='#pragma once\nconst char PAGE[] PROGMEM = R"WEB('+page+')WEB";\n'
header+='const char LESSON[] PROGMEM = R"WEB('+lesson+')WEB";\n'
Path('Bridge/Page.h').write_text(header,encoding='utf8')
