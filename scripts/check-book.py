"""Exercise the textbook pages in a built preview, including the marks controls."""
import json
from os import environ
from pathlib import Path
from playwright.sync_api import sync_playwright

root = environ.get('SITE_ROOT', 'http://localhost:4321/hk-worldhist/').rstrip('/') + '/'
items = json.loads(Path('src/data/textbook.json').read_text())

def compare(rows, item):
    x, y = [p['values'] for p in item['places'][:2]]
    mode = item['comparison']
    if mode == 'range':
        expected = [max(a) - min(a) for a in (x, y)]
    elif mode == 'gap':
        expected = [abs(x[i] - y[i]) for i in (0, -1)]
    elif mode == 'delta':
        expected = [a[-1] - a[0] for a in (x, y)]
    elif mode == 'ratio':
        expected = [x[i] / y[i] for i in (0, -1)]
    elif mode == 'percent':
        expected = [100 * (a[-1] / a[0] - 1) for a in (x, y)]
    else:
        raise ValueError(mode)
    actual = [float(v.split('≈ ')[1].replace(',', '').rstrip('%')) for v in rows[:2]]
    assert len(actual) == 2 and all(abs(a-b) < .00051 for a, b in zip(actual, expected)), item['id']


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=environ.get('CHROMIUM_PATH'))
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('response', lambda response: errors.append(response.url) if response.status >= 400 else None)
    for prefix, lang, width in [('', 'en', 375), ('zh-hk/', 'zh-HK', 768), ('zh-cn/', 'zh-CN', 360)]:
        page.set_viewport_size(dict(width=width, height=900))
        page.goto(root + prefix + 'senior/#study-index')
        finder = page.locator('#study-index')
        assert finder.locator('li:visible').count() == len(items)
        finder.locator('select').select_option('japan')
        assert finder.locator('li:visible').count() == 5
        finder.locator('input').fill('1931')
        assert 0 < finder.locator('li:visible').count() < 5
        finder.locator('input').fill('nonexistent')
        assert finder.locator('.none').is_visible()
        finder.locator('button').click()
        finder.locator('li:visible').first.wait_for()
        assert finder.locator('li:visible').count() == len(items)
        finder.locator('input').fill('辛亥革命')
        assert finder.locator('li:visible').count() > 0
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url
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
            page.locator('.chart summary').click()
            assert page.locator('.bar:visible').count() == len(row['years']) * len(row['places'])
            assert row['visual']['question'][lang] in page.locator('#exercise').inner_text()
            page.locator('#exercise summary').click()
            compare(page.locator('#exercise details > p').all_text_contents(), row)
            assert row['visual']['answer'][lang] in page.locator('#exercise details').inner_text()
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
