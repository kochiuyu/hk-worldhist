"""Exercise the textbook pages in a built preview, including the marks controls."""
import json
from os import environ
from pathlib import Path
from playwright.sync_api import sync_playwright

root = environ.get('SITE_ROOT', 'http://localhost:4321/hk-worldhist/').rstrip('/') + '/'
items = json.loads(Path('src/data/textbook.json').read_text())

photos = {p['id']: p for p in json.loads(Path('src/data/photos.json').read_text())}
atlases = {c['id']: c for c in json.loads(Path('src/data/atlas.json').read_text())}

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


def check_tools(page, row, lang):
    page.locator('#interpretation summary').click()
    assert row['interpretation']['answer'][lang] in page.locator('#interpretation').inner_text()
    draft = 'Student draft <1>'
    page.locator('textarea').first.fill(draft)
    for i, target in enumerate(('table', 'figure', 'figure')):
        button = page.locator('[data-review]').nth(i)
        button.click()
        viewer = page.locator('dialog[data-source-review]')
        assert viewer.is_visible() and viewer.locator(target).count() == (1 if i == 0 else 2)
        assert viewer.evaluate('dialog => dialog.scrollWidth <= dialog.clientWidth'), page.url
        assert not viewer.locator('[id]').count()
        if i == 1:
            page.keyboard.press('Escape')
        else:
            viewer.locator('button').click()
        assert button.evaluate('b => b === document.activeElement')
    assert page.locator('textarea').first.input_value() == draft
    page.evaluate('window.print=()=>{}')
    for mode in ('paper', 'key', 'responses'):
        page.locator('[data-output=' + mode + ']').click()
        page.emulate_media(media='print')
        assert page.locator('#interpretation:visible,#readings:visible').count() == 0
        assert page.locator('.scheme').is_visible() == (mode == 'key')
        assert page.locator('.writing:visible').count() == (3 if mode == 'paper' else 0)
        assert (draft in page.locator('body').inner_text()) == (mode == 'responses')
        page.evaluate('window.dispatchEvent(new Event("afterprint"))')
        page.emulate_media(media='screen')
        assert not page.locator('#exercise details[open]').count()
        assert page.locator('textarea').first.input_value() == draft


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
        finder.locator('input').fill('萬湖會議')
        assert finder.locator('li:visible a[href$="#case"]').first.get_attribute('href').endswith('/wars/4/#case')
        finder.locator('input').fill('辛亥革命')
        assert finder.locator('li:visible').count() > 0
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url
        for row in items:
            unit, index = row['id'].split('-')
            chapter = root + prefix + 'senior/' + unit + '/'
            if index == '1':
                page.goto(chapter)
                if unit in atlases:
                    atlas = page.locator('#atlas')
                    assert atlas.locator('h2').inner_text() == atlases[unit]['title'][lang]
                    assert atlas.locator('img').evaluate_all('imgs => imgs.length === 2 && imgs.every(i=>i.naturalWidth)')
                    assert atlas.locator('button').count() == 3
                    for i in [0, 2, 1]:
                        atlas.locator('button').nth(i).click()
                        assert atlas.locator('.selected').get_attribute('data-pin') == str(i)
                    atlas.locator('button').nth(1).click()
                    assert not atlas.locator('.selected').count()
                assert page.locator('#photos .print img').count() == 5
                assert page.locator('#chapters li').count() == 5
                assert page.locator('#chapters .row').count() == 10
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url
            page.goto(chapter + index + '/')
            assert page.locator('h1').inner_text() == row['question'][lang]
            assert page.locator('figure img').evaluate_all('imgs => imgs.length === 2 && imgs.every(i=>i.naturalWidth)')
            assert page.locator('tbody tr').count() == len(row['years'])
            readings = json.loads(Path('src/data/book', row['id'] + '.json').read_text())
            if unit in atlases:
                case = atlases[unit]['cases'][int(index)-1]
                photo = photos[row['id']]
                assert page.locator('#case .print img').get_attribute('src').endswith('/' + photo['src'])
                assert page.locator('#case .question').inner_text() == photo['body'][lang]
                assert page.locator('#case .prompt details > div').text_content() == photo['answer'][lang]
                assert page.locator('#case h3').inner_text() == case['heading'][lang]
                assert page.locator('#case p').all_text_contents() == [p[lang] for p in case['body']]
                assert page.locator('#case a').last.get_attribute('href').endswith('/'+unit+'/#atlas')
            assert page.locator('.reading').count() == 2
            for i, reading in enumerate(readings):
                section = page.locator(f'#reading-{i}')
                assert row['topics'][i][lang] in section.locator('h3').text_content()
                assert section.locator('p').all_text_contents() == [p[lang] for p in reading['paragraphs']]
                refs = section.locator('.references a')
                assert refs.last.get_attribute('href') == reading['further'][lang]
                if 'document' in reading:
                    assert refs.first.get_attribute('href') == reading['document']['link']
                    assert reading['document']['label'][lang] in refs.first.text_content()
            assert page.locator('details[open]').count() == 0
            assert row['interpretation']['question'][lang] in page.locator('#weigh').inner_text()
            if row['id'] in ['origins-1', 'civic-4', 'japan-4', 'health-5']:
                check_tools(page, row, lang)
            page.locator('.chart summary').click()
            assert page.locator('.bar:visible').count() == len(row['years']) * len(row['places'])
            assert row['visual']['question'][lang] in page.locator('#exercise').inner_text()
            page.locator('#exercise summary').click()
            compare(page.locator('#exercise details > p').all_text_contents(), row)
            assert row['visual']['answer'][lang] in page.locator('#exercise details').inner_text()
            assert row['interpretation']['answer'][lang] in page.locator('#exercise details').inner_text()
            assert page.locator('#exercise select:visible').count() == 6
            page.locator('#exercise select').evaluate_all('''els=>els.forEach(s=>{
                s.selectedIndex=s.length-1;
                s.dispatchEvent(new Event('change'));
            })''')
            assert page.locator('#exercise output b').inner_text() == '15'
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url
            assert not errors, errors
        print(lang, width, len(items), 'passed', flush=True)
    browser.close()
