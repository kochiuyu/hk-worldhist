"""Check loaded gallery images, reading links and keyboard interaction in a built preview."""
import json
from os import environ
from pathlib import Path
from playwright.sync_api import sync_playwright

root = environ.get('SITE_ROOT', 'http://localhost:4321/hk-worldhist/').rstrip('/') + '/'
photos = json.loads(Path('src/data/photos.json').read_text())
chapters = {p['unit']: (p['grade'] if p['grade'] in ('s1','s2','s3') else 'senior') for p in photos}
locales = [('', 'en', 1366), ('zh-hk/', 'zh-HK', 768), ('zh-cn/', 'zh-CN', 360)]


def fits(page):
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url
    for box in page.locator('dialog[open]').all():
        assert box.evaluate('el => el.scrollWidth <= el.clientWidth'), page.url


def loaded(images):
    assert images.evaluate_all("""async imgs => {
      for (const img of imgs) img.loading = 'eager';
      await Promise.all(imgs.map(img => img.decode()));
      return imgs.length && imgs.every(img => img.naturalWidth > 0);
    }""")


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=environ.get('CHROMIUM_PATH'))
    errors = []
    for prefix, lang, width in locales:
        page = browser.new_page(viewport=dict(width=width, height=850))
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.on('response', lambda r: errors.append(r.url) if r.status >= 400 else None)
        page.set_default_timeout(7000)
        home = root + prefix
        page.goto(home)
        assert page.locator('#photos .print').count() == 5
        fits(page)
        page.locator('#photos .heading a').click()
        page.wait_for_url(home+'photos/')
        prints = page.locator('.print')
        assert prints.count() == len(photos)
        assert prints.locator('strong').all_text_contents() == [p['title'][lang] for p in photos]
        assert prints.locator('small a:first-child').evaluate_all('links=>links.map(a=>a.href)') == [p['sourceUrl'] for p in photos]
        assert prints.locator('details > div').all_text_contents() == [p['answer'][lang] for p in photos]
        assert not prints.locator('details[open]').count()
        assert prints.locator('img').evaluate_all('imgs=>imgs.map(img=>img.alt)') == [p['alt'][lang] for p in photos]
        loaded(prints.locator('img'))
        assert not page.evaluate("performance.getEntriesByType('resource').some(r=>r.name.includes('/photos/detail/'))")
        if lang == 'en':
            assert prints.locator('.inspect').evaluate_all("""async links => {
              for (let i=0; i<links.length; i+=5) {
                await Promise.all(links.slice(i,i+5).map(a => {
                  const image = new Image();
                  image.src = a.href;
                  return image.decode();
                }));
              }
              return true;
            }""")
        fits(page)
        for link in page.locator('[data-pair]').all():
            link.click()
            comparison = page.locator('dialog[open] .pair-answer')
            comparison.locator('summary').click()
            assert comparison.locator('div').inner_text() == link.get_attribute('data-answer')
            fits(page)
            page.keyboard.press('Escape')
        query = page.locator('[data-filter=query]')
        query.fill('no-such-topic-12345')
        assert page.locator('[data-empty]').is_visible()
        for term in ['Tai Po Market', '大埔墟']:
            query.fill(term)
            assert page.locator('.print:visible').count() == 1
        page.locator('.print:visible input').check()
        query.fill('啟德機場')
        page.locator('.print:visible input').first.check()
        page.locator('button[data-compare]').click()
        dialog = page.locator('dialog.lightbox[open]')
        assert dialog.locator('img').count() == 2
        assert 'view=' in page.url
        page.reload()
        loaded(dialog.locator('img'))
        assert dialog.locator('img').evaluate_all("imgs=>imgs.every(img=>img.src === img.parentElement.href)")
        dialog.locator('summary').first.click()
        assert dialog.locator('.display details[open] > div').is_visible()
        fits(page)
        page.keyboard.press('Escape')
        page.locator('[data-clear-filters]').click()
        page.locator('[data-filter=grade]').select_option('s4')
        assert page.locator('.print:visible').count() == 35
        page.locator('[data-filter=topic]').select_option('housing')
        assert page.locator('.print:visible').count() == 5
        page.locator('[data-filter=level]').select_option('later')
        assert page.locator('.print:visible').count() == sum(p['unit']=='housing' and p['kind']=='later' for p in photos)
        page.locator('[data-filter=level]').select_option('all')
        first = page.locator('.print:visible .inspect').first
        first.focus()
        page.keyboard.press('Enter')
        assert dialog.locator('[data-position]').text_content() == '1 / 5'
        page.keyboard.press('ArrowLeft')
        assert dialog.locator('[data-position]').text_content() == '5 / 5'
        page.keyboard.press('ArrowRight')
        loaded(dialog.locator('img'))
        page.keyboard.press('Escape')
        assert first.evaluate('a=>a===document.activeElement')
        page.wait_for_function("!location.search.includes('view=')")
        page.locator('.lang-switch a[data-locale="zh-HK"]').click()
        page.wait_for_url(root+'zh-hk/photos/?grade=s4&topic=housing')
        page.locator('.filters').wait_for()
        assert page.locator('.print:visible').count() == 5, page.url
        for unit, section in chapters.items():
            page.goto(home + section + '/' + unit + '/')
            assert prints.count() == 5
            assert prints.locator('details > div').all_text_contents() == [p['answer'][lang] for p in photos if p['unit']==unit]
            loaded(prints.locator('img'))
            fits(page)
            prints.first.locator('.inspect').click()
            loaded(dialog.locator('img'))
            assert dialog.locator('.prompt').is_visible()
            dialog.locator('summary').click()
            answer = next(p['answer'][lang] for p in photos if p['unit']==unit)
            assert dialog.locator('details[open] > div').inner_text() == answer
            fits(page)
            page.keyboard.press('Escape')
            page.locator('dialog.lightbox').wait_for(state='hidden')
            assert not errors, errors
        print(lang, len(photos), 'photos and', len(chapters), 'chapters passed', flush=True)
        page.close()

    plain = browser.new_page(java_script_enabled=False)
    plain.goto(root + 'photos/')
    assert plain.locator('.print:visible .inspect[href]').count() == len(photos)
    assert plain.locator('.filters').is_hidden()
    browser.close()
