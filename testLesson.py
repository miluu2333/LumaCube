from pathlib import Path
import os
from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get("LUMACUBE_BROWSER"),headless=True)
    page=browser.new_page(viewport={'width':1180,'height':810})
    page.set_default_timeout(5500)
    errors=[]
    page.on('pageerror',lambda e:errors.append(e))
    page.goto(Path('docs/index.html').resolve().as_uri())
    assert page.locator('.cell').count()==108
    page.select_option('#level','6')
    page.evaluate("document.getElementById('demo').click();document.getElementById('pause').click()")
    page.click('#forward')
    assert page.evaluate('index')==1
    page.click('#back')
    page.click('#repeat')
    assert page.evaluate('index')==0
    page.click('#start')
    assert page.evaluate('same(actual,origin)')
    page.wait_for_timeout(500)
    page.screenshot(path='Classroom.png')
    page.evaluate('receive(after(actual,course[0]^1),course[0]^1)')
    assert '撤回' in page.locator('#explain').inner_text()
    page.evaluate('receive(after(actual,lastMove^1),lastMove^1)')
    assert page.evaluate('index===0 && lastMove===-1')
    page.evaluate('while(index<course.length) receive(after(actual,course[index]),course[index])')
    assert page.evaluate('solved(actual)')
    page.select_option('#level','1')
    page.click('#demo')
    page.wait_for_function('mode==="auto" && index===1')
    assert page.evaluate('solved(teacher.state)')
    page.set_viewport_size({'width':390,'height':844})
    assert page.evaluate('document.documentElement.scrollWidth<=390')
    data={'tiles':'0'*9+'1'*9+'2'*9+'3'*9+'4'*9+'5'*9,'steps':0,'tip':255,'guide':0,'stage':0}
    page.route('**/lesson',lambda route:route.fulfill(status=200,body=Path('docs/index.html').read_bytes(),content_type='text/html; charset=utf-8'))
    page.route('**/state',lambda route:route.fulfill(status=200 if data else 503,body=json.dumps(data),content_type='application/json'))
    page.goto('http://127.0.0.1/lesson')
    page.wait_for_function('ready')
    data['tiles']='000000000222111111444222222333333333555444444111555555'
    page.wait_for_function('course.length===1 && course[0]===0')
    assert page.locator('#student .key:disabled').count()==2
    data.update(tiles='0'*9+'1'*9+'2'*9+'3'*9+'4'*9+'5'*9,steps=1)
    page.wait_for_function('solved(actual) && index===1')
    data.clear()
    page.wait_for_function('!ready')
    data.update(tiles='000000000222111111444222222333333333555444444111555555',steps=2,tip=1,guide=1,stage=0)
    page.wait_for_function('ready && course[0]===0')
    assert not errors,errors
    browser.close()
print('PASS: rehearsal, autoplay, pause, repeat, back, wrong turn, undo, mobile, device sync, reconnect')
