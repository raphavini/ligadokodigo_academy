"""Verificação opcional da navegação com Playwright e Chrome locais."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser = p.chromium.launch(channel='chrome', headless=True)
    for width in (1440, 1024, 768, 390):
        page = browser.new_page(viewport={'width': width, 'height': 900})
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.route('https://**/*', lambda route: route.abort())
        page.goto((ROOT / 'aulas/aula04.html').as_uri(), wait_until='load')
        page.wait_for_function('document.querySelector(".course-navigation").open === (innerWidth > 1000)')
        assert page.evaluate('getComputedStyle(document.querySelector(".course-module>a")).display === "block"'), 'CSS do menu não carregou'
        if width > 1000:
            assert page.evaluate('getComputedStyle(document.querySelector(".course-layout")).display === "grid"'), 'Layout lateral ausente'
        assert page.locator('.course-module').count() == 20, 'Quantidade de módulos'
        assert page.locator('.course-module a[href*="aula"]').count() == 154, 'Quantidade de aulas'
        assert page.locator('.course-module a[href*="lab"]').count() == 20, 'Quantidade de laboratórios'
        assert page.locator('.lab-access a').is_visible(), 'Link destacado do laboratório'
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Rolagem horizontal'
        if width <= 1000:
            page.locator('.course-navigation > summary').click()
        current = page.locator('.course-module a[aria-current="page"]')
        assert current.is_visible() and current.inner_text().startswith('Aula 04'), 'Aula atual'
        page.locator('.lab-access a').click()
        page.wait_for_url('**/lab00.html')
        current = page.locator('.course-module a[aria-current="page"]')
        assert current.text_content().startswith('Laboratório 00'), 'Laboratório atual'
        assert not errors, errors
        print(f'OK: {width}px — menu, aulas, laboratórios, seleção atual e layout')
        page.close()
    browser.close()
