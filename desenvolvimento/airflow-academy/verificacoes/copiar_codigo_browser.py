"""Teste opcional de cópia real e fallback: Playwright + Chrome instalado."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
import threading

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
sys.path.insert(0, str(ROOT / 'verificacoes'))
from verificar_site import Document

httpd = ThreadingHTTPServer(('127.0.0.1', 0), partial(SimpleHTTPRequestHandler, directory=str(REPO)))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
origin = f'http://127.0.0.1:{httpd.server_port}'
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, channel='chrome')
        for mobile in (False, True):
            context = browser.new_context(viewport={'width': 390 if mobile else 1366, 'height': 844 if mobile else 900}, is_mobile=mobile, has_touch=mobile)
            context.grant_permissions(['clipboard-read', 'clipboard-write'], origin=origin)
            context.route('**/*', lambda route: route.continue_() if route.request.url.startswith(origin) else route.abort())
            page = context.new_page()
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            for relative in ('cursos/airflow-academy/aulas/aula05.html', 'cursos/airflow-academy/aulas/aula08.html', 'cursos/airflow-academy/downloads/airflow-academy-completo.html'):
                page.goto(origin + '/' + relative, wait_until='networkidle')
                expected = Document((REPO / relative).read_text(encoding='utf-8')).code
                assert page.locator('.content pre').evaluate_all('(nodes)=>nodes.map(n=>n.textContent)') == expected
                assert page.locator('.code-sample .code-copy').count() >= len(expected)
                if relative.endswith('aula05.html'):
                    target = page.locator('.terminal-command').filter(has_text='base64.urlsafe_b64encode').first
                else:
                    target = page.locator('.content pre').first
                wrapper = target.locator('..')
                button = wrapper.locator('.code-copy')
                target.evaluate('(node)=>{for(let parent=node.parentElement;parent;parent=parent.parentElement){if(parent.tagName==="DETAILS")parent.open=true}}')
                button.scroll_into_view_if_needed()
                if relative.endswith('aula05.html'):
                    page.screenshot(path=str(REPO.parent / 'materiais-narracao-airflow' / ('aula05-icone-copiar-celular.png' if mobile else 'aula05-icone-copiar-computador.png')))
                literal = target.inner_text()
                page.evaluate('navigator.clipboard.writeText("sentinela antes da copia")')
                button.focus()
                page.keyboard.press('Enter')
                page.wait_for_function('(text)=>navigator.clipboard.readText().then(value=>value===text)', arg=literal)
                expect(button).to_have_attribute('data-state', 'copied')
                assert button.inner_text() == '' and button.locator('.copy-check').is_visible()
                assert button.evaluate('(n)=>document.activeElement===n'), 'Cópia por teclado perdeu o foco'
                assert target.inner_text() == literal
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Rolagem horizontal da página'
                if relative.endswith('aula05.html'):
                    # Sem Clipboard API, como em alguns acessos HTTP e arquivos locais.
                    page.evaluate('navigator.clipboard.writeText("sentinela antes do fallback")')
                    page.evaluate('window.savedClipboard=navigator.clipboard; Object.defineProperty(navigator,"clipboard",{value:undefined, configurable:true})')
                    button.click()
                    page.wait_for_function('!document.querySelector(".code-copy[aria-busy]")')
                    page.evaluate('Object.defineProperty(navigator,"clipboard",{value:window.savedClipboard, configurable:true})')
                    assert page.evaluate('navigator.clipboard.readText()') == literal
                    # Negação de ambas as APIs deve oferecer seleção manual, sem falso sucesso.
                    page.evaluate('Object.defineProperty(navigator,"clipboard",{value:undefined, configurable:true}); document.execCommand=()=>false')
                    button.click()
                    assert page.evaluate('getSelection().toString()') == literal
                    assert 'Não foi possível copiar automaticamente' in page.locator('#appStatus').inner_text()
                    assert button.get_attribute('data-state') == 'idle'
                    assert button.get_attribute('title') == 'Copiar código'
                    assert button.locator('.copy-icon').is_visible()
                    page.evaluate('Object.defineProperty(navigator,"clipboard",{value:window.savedClipboard, configurable:true})')
                    page.screenshot(path=str(REPO.parent / 'materiais-narracao-airflow' / ('aula05-copiar-celular.png' if mobile else 'aula05-copiar-computador.png')))
                    page.emulate_media(media='print')
                    assert not button.is_visible()
                    page.emulate_media(media='screen')
                assert page.locator('.content pre').evaluate_all('(nodes)=>nodes.map(n=>n.textContent)') == expected
            assert not errors, errors
            context.close()
            print('OK: cópia literal, teclado, fallback, seleção manual, livro e impressão — ' + ('tela móvel' if mobile else 'computador'))
        browser.close()
finally:
    httpd.shutdown()
