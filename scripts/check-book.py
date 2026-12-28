"""Exercise the textbook pages in a built preview, including the marks controls."""
import json
from os import environ
from pathlib import Path
from playwright.sync_api import sync_playwright

root = environ.get('SITE_ROOT', 'http://localhost:4321/hk-worldhist/').rstrip('/') + '/'
items = json.loads(Path('src/data/textbook.json').read_text())
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=environ.get('CHROMIUM_PATH'))
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('response', lambda response: errors.append(response.url) if response.status >= 400 else None)
    for prefix, lang, width in [('', 'en', 375), ('zh-hk/', 'zh-HK', 768), ('zh-cn/', 'zh-CN', 360)]:
        page.set_viewport_size(dict(width=width, height=900))
        for row in items:
            unit, index = row['id'].split('-')
            chapter = root + prefix + 'senior/' + unit + '/'
            if index == '1':
                page.goto(chapter)
                assert page.locator('#chapters li').count() == 5
                assert page.locator('#chapters .row').count() == 10
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url
            page.goto(chapter + index + '/')
            assert page.locator('h1').inner_text() == row['question'][lang]
            assert page.locator('figure img').evaluate_all('imgs => imgs.length === 2 && imgs.every(i=>i.naturalWidth)')
            assert page.locator('tbody tr').count() == len(row['years'])
            assert page.locator('.reading').count() == 2
            assert page.locator('details[open]').count() == 0
            page.locator('#exercise summary').click()
            page.locator('select:visible').last.wait_for()
            page.locator('#exercise select').evaluate_all('''els=>els.forEach(s=>{
                s.selectedIndex=s.length-1;
                s.dispatchEvent(new Event('change'));
            })''')
            assert page.locator('#exercise output b').inner_text() == '15'
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url
            assert not errors, errors
        print(lang, width, len(items), 'passed', flush=True)
    browser.close()
