from pathlib import Path
import os
from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get("LUMACUBE_BROWSER"),headless=True)
    page=browser.new_page(viewport={'width':1040,'height':790})
    page.set_default_timeout(5000)
    errors=[]
    page.on('pageerror',lambda err: errors.append(err))
    page.goto(Path('docs/光格3D.html').resolve().as_uri())
    before=page.locator('#net').get_attribute('style')
    page.mouse.move(300,250)
    page.mouse.down()
    page.mouse.move(430,260,steps=5)
    page.mouse.up()
    assert page.locator('#net').get_attribute('style')!=before
    assert page.locator('#status').inner_text().startswith('已操作 0 步')
    for i in range(6):
        page.locator('#views button').nth(i).click()
        page.wait_for_timeout(480)
        assert page.locator('.face').nth(i).locator('.key').count()==2
        page.locator('.key').first.click()
        page.wait_for_timeout(560)
    assert page.locator('#status').inner_text().startswith('已操作 6 步')
    data={'tiles':'0'*9+'1'*9+'2'*9+'3'*9+'4'*9+'5'*9,'steps':0,'stage':0,'tip':255,'guide':1}
    def on_request(route):
        if data:
            route.fulfill(status=200,body=json.dumps(data),content_type='application/json')
        else:
            route.fulfill(status=503,body='offline')
    page.route('**/monitor',lambda route:route.fulfill(status=200,body=Path('docs/光格3D.html').read_bytes(),content_type='text/html; charset=utf-8'))
    page.route('**/state',on_request)
    page.goto('http://127.0.0.1/monitor')
    page.wait_for_function("document.querySelector('#link').textContent.includes('已连接')")
    data.update(tiles='000000000222111111444222222333333333555444444111555555',steps=1,tip=1)
    page.wait_for_function("document.querySelector('#tip').textContent.includes('白色面')")
    assert page.locator('.key:disabled').count()==2
    page.wait_for_timeout(450)
    page.screenshot(path='Monitor.png')
    data.update(tiles='000000000222111111444222222333333333555444444111555555',steps=1,tip=255,guide=0)
    page.locator('#screenGuide').click()
    page.wait_for_function("document.querySelector('#route').textContent.includes('1 次按键')")
    data.clear()
    page.wait_for_function("document.querySelector('#link').textContent.includes('中断')")
    data.update(tiles='000000000222111111444222222333333333555444444111555555',steps=2,tip=255,stage=1,guide=0)
    page.wait_for_function("document.querySelector('#tip').textContent==='独立练习'")
    assert '2 步' in page.locator('#status').inner_text()
    assert not errors,errors
    print('PASS: 3D orbit, 6 faces, simulated monitoring, timeout, reconnect, manual mode')
    browser.close()
