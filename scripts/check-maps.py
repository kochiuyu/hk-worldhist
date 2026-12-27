"""Optional browser check. Run after 'npm run preview' with Playwright for Python."""
from os import environ
from playwright.sync_api import sync_playwright

base = environ.get("SITE_ROOT", "http://localhost:4321/hk-worldhist/").rstrip("/") + "/"
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=environ.get("CHROMIUM_PATH"))
    page = browser.new_page()
    for locale, width in [("", 1440), ("zh-hk/", 768), ("zh-cn/", 375)]:
        page.set_viewport_size({"width": width, "height": 900})
        page.goto(base + locale + "library/?kind=atlasTitle")
        page.wait_for_selector(".library svg")
        assert page.locator(".library li:visible").count() == page.locator(".library svg").count() >= 80
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        # Compare bounding boxes in SVG coordinates so the same check works at every scale.
        errors = page.evaluate("""async () => {
          await document.fonts.ready;
          const errors = [];
          for (const map of document.querySelectorAll('.library svg')) {
            const key = map.getAttribute('aria-labelledby');
            const boxes = [];
            for (const text of map.querySelectorAll('text')) {
              const point = text.parentElement.transform.baseVal.getItem(0).matrix;
              const b = text.getBBox();
              const x = point.e + b.x, y = point.f + b.y;
              const right = x + b.width, bottom = y + b.height;
              const label = text.textContent.trim();
              if (x < 0 || right > 400 || y < 0 || bottom > 310) errors.push([key, label, 'outside']);
              for (const other of boxes) {
                if (Math.min(right, other.right) > Math.max(x, other.x) &&
                    Math.min(bottom, other.bottom) > Math.max(y, other.y) + 2) {
                  errors.push([key, label, other.label]);
                }
              }
              boxes.push({x, y, right, bottom, label});
            }
          }
          return errors;
        }""")
        assert not errors, (locale, errors)
        print(f"{locale or 'en'} {width}px passed")
    browser.close()
