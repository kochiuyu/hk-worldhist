"""Exercise the shared S1–S6 course, including links between the two syllabuses."""
import json
from os import environ
from pathlib import Path
from playwright.sync_api import sync_playwright

root = environ.get('SITE_ROOT', 'http://localhost:4321/hk-worldhist/').rstrip('/') + '/'
junior = json.loads(Path('src/data/curriculum.json').read_text())['topics']
senior = json.loads(Path('src/data/senior.json').read_text())
chapters = junior + senior
years = ['s1', 's2', 's3', 's4', 's5', 's6']


def fits(page):
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), page.url


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=environ.get('CHROMIUM_PATH'))
    errors = []
    for prefix, lang, width in [('', 'en', 1366), ('zh-hk/', 'zh-HK', 768), ('zh-cn/', 'zh-CN', 360)]:
        page = browser.new_page(viewport=dict(width=width, height=850))
        page.set_default_timeout(7000)
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('response', lambda r: errors.append(r.url) if r.status >= 400 else None)
        home = root + prefix
        page.goto(home)
        fits(page)
        assert page.locator('#curriculum .years a').evaluate_all('a=>a.map(el=>el.href)') == [
            home + year + '/' for year in years]
        page.locator('#chapters summary').click()
        assert page.locator('.directory li a:visible').count() == len(chapters)
        page.locator('#chapters summary').click()
        if width <= 896:
            page.locator('.menu-toggle').click()
        page.locator('#main-menu summary').first.click()
        assert page.locator('#main-menu details[open] .dropdown b:visible').count() == len(years)
        page.keyboard.press('Escape')
        assert not page.locator('#main-menu details[open]').count()
        if width <= 896:
            page.keyboard.press('Escape')
            assert not page.locator('#main-menu').is_visible()

        page.keyboard.press('/')
        field = page.locator('#course-query')
        assert field.evaluate('el=>document.activeElement===el')
        field.fill('Hong Kong')
        results = page.locator('#matches a')
        assert page.locator('#matches a[href*="/s3/"]').count()
        assert page.locator('#matches a[href*="/senior/"]').count()
        results.nth(1).click(trial=True)
        page.keyboard.press('ArrowDown')
        assert results.first.evaluate('el=>document.activeElement===el')
        page.keyboard.press('Escape')
        assert not results.first.is_visible()
        field.fill('s4')
        assert results.count() > 0
        page.keyboard.press('Enter')
        page.wait_for_url(home+'senior/origins/')

        connections = set()
        for year in years:
            page.goto(home+year+'/')
            fits(page)
            units = [unit for unit in chapters if unit['grade']==year]
            assert page.locator('nav.years a').count() == len(years)
            assert page.locator('nav.years a[aria-current]').get_attribute('href').endswith('/'+year+'/')
            assert page.locator('.chapters .open').count() == len(units)
            for unit in units:
                related = page.locator('#'+unit['id']+' .related-chapters a')
                destinations = related.evaluate_all("list=>list.map(a=>a.pathname.split('/').filter(Boolean).pop())")
                assert destinations, unit['id']
                connections.update((unit['id'], dest) for dest in destinations)
            page.locator('.chapters summary').first.click()
            fits(page)
            if year in years[3:]:
                assert page.locator('.chapters details[open] a').count() == 5
        assert all((target, origin) in connections for origin, target in connections)
        page.goto(home+'s3/')
        page.locator('#cold-war .related-chapters summary').click()
        page.locator('#cold-war .related-chapters [href$="/senior/cuba/"]').click()
        page.wait_for_url(home+'senior/cuba/')
        assert page.locator('article [href$="/s3/cold-war/"]').count() == 1
        page.goto(home+'s3/'+junior[-1]['id']+'/')
        page.locator('[rel=next]').click()
        page.wait_for_url(home+'senior/origins/')
        assert page.locator('[rel=prev]').get_attribute('href').endswith(junior[-1]['id']+'/')
        page.goto(home+'senior/civic/1/#case')
        page.goto(home)
        resume = page.locator('[data-resume] a:visible')
        assert resume.get_attribute('href').endswith('/senior/civic/1/#case')
        page.locator('[data-resume] button').click()
        assert not resume.count()
        for path in ['timeline', 'revision', 'library']:
            page.goto(home+path+'/?grade=s5')
            fits(page)
            grade = page.locator('#library-filter [name=grade]' if path=='library' else '[data-filter=grade]')
            assert grade.input_value() == 's5'
            visible = page.locator('.library li:visible' if path=='library' else '[data-item]:visible')
            for year in ['s5','s2','s6']:
                grade.select_option(year)
                assert visible.evaluate_all('(items,g)=>items.length>0 && items.every(i=>i.dataset.grade===g)', year)
            if path=='timeline':
                assert visible.count() == 10 * sum(unit['grade']=='s6' for unit in senior)
                level = page.locator('#timeline-level')
                level.select_option('study')
                grade.select_option('s2')
                assert level.input_value() == 'all' and visible.count() > 0
                grade.select_option('s6')
                visible.first.locator('summary').click()
                assert '/senior/' in visible.first.locator('a').first.get_attribute('href')
        assert not errors, errors[:10]
        print(lang, 'passed', flush=True)
        page.close()
    browser.close()
