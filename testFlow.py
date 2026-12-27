from pathlib import Path
import os
from playwright.sync_api import sync_playwright
from io import BytesIO
from PIL import Image
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get("LUMACUBE_BROWSER"),headless=True)
    page=browser.new_page(viewport={'width':1040,'height':790})
    page.goto(Path('docs/光格3D.html').resolve().as_uri())
    page.click('#guide')
    page.wait_for_timeout(500)
    for face in range(6):
        page.locator('#views button').nth(face).click()
        page.wait_for_timeout(460)
        assert page.locator('.face').nth(face).locator('.key').count()==2
        assert page.locator('.face').nth(face).locator('.strip').count()==4
        for direction in [0,1]:
            page.locator('.key').nth(direction).click()
            assert page.evaluate('''() => {
                const d=flow.animations[0].effect.getKeyframes();
                const left=d[0].transform==='translateX(-50%)';
                const s=edges[active];
                const start=left?3:0;
                const prior=left?0:3;
                const check=(i,k)=>strips[i].querySelectorAll('i')[k].style.background===cells[s[i*3+k%3]].style.background;
                return strips.every((r,i)=>[0,1,2].every(j=>check(i,start+j)))===false &&
                  strips.every((r,i)=>[0,1,2].every(j=>check(i,prior+j))) &&
                  flow.animations.length===16;
            }''')
            page.wait_for_timeout(550)
        assert page.locator('#tip').inner_text()=='六面已复原'
    page.locator('#views button').last.click()
    page.wait_for_timeout(500)
    frames=[]
    def capture():
        frames.append(Image.open(BytesIO(page.locator('#stage').screenshot())).convert('RGB'))
    capture()
    page.locator('.key').first.click()
    page.evaluate('()=>clearTimeout(flow.timer)')
    for j in range(13):
        page.evaluate('t=>flow.animations.forEach(a=>{a.pause();a.currentTime=t})',j*40)
        capture()
    capture()
    frames[0].save('Flow.gif',save_all=True,append_images=frames[1:],duration=[500]+[55]*13+[850],loop=0)
    browser.close()
print('12 directions checked')
