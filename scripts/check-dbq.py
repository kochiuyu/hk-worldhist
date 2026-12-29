"""Optional Chromium check of source practice and senior routes after building and previewing."""
import json
from os import environ
from pathlib import Path
from playwright.sync_api import sync_playwright

base = environ.get('SITE_ROOT', 'http://localhost:4321/hk-worldhist/').rstrip('/') + '/'
papers = json.loads(Path('src/data/dbq.json').read_text())
essays = json.loads(Path("src/data/essays.json").read_text())
plans = json.loads(Path('src/data/paragraphs.json').read_text())
guided = json.loads(Path('src/data/synthesis.json').read_text())
units = json.loads(Path('src/data/senior.json').read_text())


def check_print(page, count=3, spaces=None):
    page.evaluate('window.print=()=>{}')
    page.locator('[data-paper] summary').first.click()
    page.locator('textarea').first.fill('Student draft <1>')
    for mode in ('paper', 'key', 'responses'):
        page.locator('[data-output=' + mode + ']').click()
        page.emulate_media(media='print')
        assert page.locator('.scheme:visible').count() == (count if mode == 'key' else 0)
        assert page.locator('.writing:visible').count() == ((spaces or count) if mode == 'paper' else 0)
        assert ('Student draft <1>' in page.locator('body').inner_text()) == (mode == 'responses')
        page.evaluate('window.dispatchEvent(new Event("afterprint"))')
        page.emulate_media(media='screen')
        assert page.locator('details[open]').count() == 1
        assert page.locator('textarea').first.input_value() == 'Student draft <1>'


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=environ.get('CHROMIUM_PATH'))
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('response', lambda response: errors.append(response.url) if response.status >= 400 else None)
    for prefix, lang, width in [('', 'en', 1440), ('zh-hk/', 'zh-HK', 768), ('zh-cn/', 'zh-CN', 375)]:
        page.set_viewport_size(dict(width=width, height=900))
        for section, rows in [('senior', units), ('dbq', papers)]:
            url = base + prefix + section + '/'
            page.goto(url)
            assert page.locator('.study').count() == len(rows)
            if section == 'dbq':
                visual = [p for p in papers if p['id'].endswith('-visual')]
                assert page.locator('#visual a').count() == len(visual)
                for p in visual:
                    assert page.locator('#visual a[href$="/dbq/'+p['id']+'/"]').count() == 1
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), url
            for row in rows:
                page.goto(url + row['id'] + '/')
                assert page.locator('h1').inner_text() == row['title'][lang]
                assert page.locator('figure img').evaluate_all('imgs=>imgs.length && imgs.every(img=>img.naturalWidth>0)')
                if section == 'senior':
                    assert page.locator('figure img').count() == 5
                    assert page.locator('figure svg').count() == 3
                    assert page.locator('#investigation details[open]').count() == 0
                    if row['id'] == 'civic':
                        check_print(page, 1, 3)
                    else:
                        page.locator('#investigation summary').click()
                    assert page.locator('#investigation select:visible').count() == 6
                    page.locator('#investigation select').evaluate_all('''els=>els.forEach(s=>{
                        s.selectedIndex=s.length-1;
                        s.dispatchEvent(new Event('change'));
                    })''')
                    assert page.locator('#investigation output b').inner_text() == '15'
                    assert page.locator('.layout section').count() == len(row['sections'])
                    for p in papers:
                        if p.get('unit') == row['id'] and p.get('mapNote'):
                            assert page.locator('#practice a[href$="/dbq/'+p['id']+'/"]').count() == 1
                    if row['code'] != 'I':
                        assert page.locator('#practice a[href*="/essays/"]').count() > 0
                if section == 'dbq':
                    if row.get('unit'):
                        assert page.locator('article a[href$="/senior/'+row['unit']+'/"]').count() == 1
                    page.wait_for_selector('output:visible')
                    assert page.locator('textarea').count() == 3
                    assert page.locator('details[open]').count() == 0
                    assert page.locator('.sources figure').count() == 3
                    svg = page.locator('.map svg')
                    if row.get('mapNote'):
                        assert svg.evaluate("""s=>{
                            const frame=s.getBoundingClientRect()
                            const labels=[...s.querySelectorAll('text')].map(t=>t.getBoundingClientRect())
                            return labels.every((a,i)=>a.left>=frame.left && a.right<=frame.right &&
                                a.top>=frame.top && a.bottom<=frame.bottom &&
                                labels.slice(i+1).every(b=>a.right<=b.left || b.right<=a.left ||
                                    a.bottom<=b.top || b.bottom<=a.top))
                        }"""), page.url
                    before = svg.bounding_box()['width']
                    page.locator('.zoom input').press('ArrowRight')
                    assert svg.bounding_box()['width'] > before > 0
                    if row.get('mapNote'):
                        assert row['mapNote'][lang] in page.locator('#source-b figcaption').inner_text()
                        assert page.locator('#source-c a').get_attribute('href') == row['url']
                        if 'table' in row:
                            labels = [v[lang] for v in row['table']['labels']]
                            assert page.locator('tbody th').all_text_contents() == labels
                    if row['id'] in ('human-needs', 'cuba', 'civic-evidence', 'housing-visual'):
                        check_print(page)
                        page.locator('.shortcuts a').nth(1).click()
                        assert page.url.endswith('#source-b')
                        if width < 900:
                            page.locator('.quick-parts a').last.click()
                            assert page.url.endswith('#part-2')
                    page.evaluate("""() => {
                      for (const d of document.querySelectorAll('[data-paper] details')) d.open=true;
                      for (const select of document.querySelectorAll('select')) {
                        select.selectedIndex=select.length-1;
                        select.dispatchEvent(new Event('change'));
                      }
                    }""")
                    assert page.locator('[data-total]').inner_text() == ('12' if 'further' in row else '15')
                    assert page.locator('.scheme:visible').count() == 3
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url
        page.goto(base + prefix + 'essays/')
        assert page.locator('section ol li').count() == len(essays)
        assert page.locator('#s li:visible').count() == len(guided)
        page.locator('#chapter-filter').select_option('japan')
        assert page.locator('#s li:visible').count() == sum(
            any(ref.startswith('japan-') for ref in item['refs']) for item in guided)
        assert page.locator('#p li:visible').count() == len(plans)
        page.locator('#plan-filter').select_option('growth')
        assert page.locator('#p li:visible').count() == 3
        for essay in essays + guided + plans:
            page.goto(base + prefix + 'essays/' + essay['id'] + '/')
            assert page.locator('h1').inner_text() == essay['question'][lang]
            assert not page.locator('details[open]').count()
            if essay['id'] in ('a1', 'd1', 'e1', 's20', 's74', 'p07'):
                check_print(page, 1)
            else:
                page.locator('[data-paper] summary').click()
            if 'refs' in essay:
                assert page.locator('.fact').count() == len(essay['refs'])
                if essay.get('cases'):
                    assert page.locator('.fact[href$="#case"]').count() == len(essay['refs'])
                assert (essay.get('conclusion') or essay['paragraph'])[lang] in page.locator('.scheme').inner_text()
            else:
                assert page.locator('.scheme > p:not(.note)').count() == len(essay['model'])
            assert page.locator('select:visible').count() == 4
            page.locator('select').evaluate_all('''sels=>sels.forEach(s=>{
                s.selectedIndex = s.length-1;
                s.dispatchEvent(new Event('change'));
            })''')
            assert page.locator('output b').inner_text() == '20'
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url
        page.goto(base + prefix + 's1/human-needs/')
        assert page.locator('#senior-reading h3 a').get_attribute('href').endswith('/senior/europe/')
        assert page.locator('.lesson header a[href$="/dbq/human-needs/"]').count() == 1
        assert not errors, errors
        print(lang, width, 'passed', flush=True)
    browser.close()
