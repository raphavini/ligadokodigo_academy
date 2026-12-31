"""Teste opcional: pip install playwright; usa o MP3 local e um Chromium instalado."""
import json
import argparse
from pathlib import Path
import sys
import threading
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'ferramentas'))
from servir_narracao import server
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--aula', choices=('aula01', 'aula02', 'aula03', 'aula04', 'aula05', 'aula06', 'aula07', 'aula08'), default='aula01')
lesson = parser.parse_args().aula
spec = json.loads((ROOT / f'airflow-academy/curso/narracoes/{lesson}.json').read_text(encoding='utf-8'))
httpd = server(0, lesson=lesson)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
origin = f'http://127.0.0.1:{httpd.server_port}'
try:
    with urlopen(Request(origin + '/__narracao.mp3', headers={'Range': 'bytes=200-299'})) as response:
        assert response.status == 206 and len(response.read()) == 100
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, channel='chrome')
        for mobile in (False, True):
            context = browser.new_context(viewport={'width':390 if mobile else 1366,'height':844 if mobile else 900}, is_mobile=mobile, has_touch=mobile)
            context.route('**/*', lambda route: route.continue_() if route.request.url.startswith(origin) else route.abort())
            page = context.new_page()
            errors, audio_requests = [], []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.on('request', lambda req: audio_requests.append(req.url) if '__narracao' in req.url else None)
            page.goto(origin + f'/cursos/airflow-academy/aulas/{lesson}.html', wait_until='networkidle')
            assert page.locator('.narration-controls').is_visible()
            dock = page.get_by_role('region', name='Controles flutuantes da narração', include_hidden=True)
            assert dock.count() == 1 and not dock.is_visible()
            page.locator('article.lesson-content').evaluate('(node)=>node.scrollIntoView({block:"start"})')
            page.wait_for_timeout(100)
            assert not dock.is_visible(), 'Barra não deve aparecer antes de iniciar a narração'
            assert not audio_requests, 'preload=none deve evitar download antes do gesto'
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Rolagem horizontal'
            page.locator('[data-narration-action="continue"]').click()
            page.wait_for_function('document.querySelector(".lesson-narration audio").currentTime > 0.3')
            assert page.locator('.narration-active').count() == 1
            page.locator('article.lesson-content').evaluate('(node)=>node.scrollIntoView({block:"start"})')
            dock.wait_for(state='visible')
            assert page.locator('audio').count() == 2, 'A barra deve reutilizar a narração, sem outro áudio'
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Barra causa rolagem horizontal'
            dock.get_by_role('button', name='Pausar narração').click()
            assert page.evaluate('document.querySelector(".lesson-narration audio").paused')
            assert dock.is_visible(), 'A pausa deve manter os controles para retomar'
            dock.get_by_role('button', name='Retomar narração').focus()
            page.keyboard.press('Enter')
            page.wait_for_function('!document.querySelector(".lesson-narration audio").paused')
            dock.get_by_role('button', name='Pausar narração').wait_for(state='visible')
            if mobile:
                page.locator('#menuBtn').click()
                dock.wait_for(state='hidden')
                assert page.locator('#sidebar').evaluate('(node)=>node.classList.contains("open")')
                page.keyboard.press('Escape')
                dock.wait_for(state='visible')
            page.screenshot(path=str(ROOT.parent.parent / 'materiais-narracao-airflow' / (lesson + ('-flutuante-celular.png' if mobile else '-flutuante-computador.png'))))
            page.emulate_media(media='print')
            assert not dock.is_visible(), 'Controles flutuantes não devem aparecer na impressão'
            page.emulate_media(media='screen')
            page.locator('article.lesson-content').evaluate('(node)=>node.scrollIntoView({block:"start"})')
            dock.wait_for(state='visible')
            dock.get_by_role('button', name='Player completo').click()
            dock.wait_for(state='hidden')
            assert page.locator('[data-narration-action="continue"]').evaluate('(node)=>document.activeElement===node')
            assert not page.evaluate('document.body.classList.contains("narration-docked")')
            page.evaluate('document.querySelector(".lesson-narration audio").pause()')
            assert page.locator('.narration-active').count() == 0
            assert 'pausada' in page.locator('#' + lesson + '-narrationStatus').inner_text()
            page.locator('[data-narration-action="next"]').click()
            page.wait_for_function('(time)=>Math.abs(document.querySelector(".lesson-narration audio").currentTime-time)<0.1', arg=spec['blocks'][1]['start'])
            page.locator('[data-narration-action="previous"]').click()
            page.wait_for_function('document.querySelector(".lesson-narration audio").currentTime < 0.1')
            page.locator('#' + lesson + '-narrationRate').select_option('1.5')
            assert page.evaluate('document.querySelector(".lesson-narration audio").playbackRate') == 1.5
            target = spec['blocks'][12]['start']
            page.evaluate('(time) => {document.querySelector(".lesson-narration audio").currentTime=time}', target)
            page.wait_for_function('([lesson,time])=>JSON.parse(localStorage.getItem("liga-academy:narracao:"+lesson))?.time>=time', arg=[lesson,target])
            page.reload(wait_until='networkidle')
            assert page.evaluate('document.querySelector(".lesson-narration audio").playbackRate') == 1.5
            assert page.locator('[data-narration-action="continue"]').inner_text() == 'Continuar de onde parei'
            assert page.evaluate('document.querySelector(".lesson-narration audio").paused')
            assert not dock.is_visible()
            page.locator('[data-narration-action="continue"]').click()
            page.wait_for_function('(time)=>document.querySelector(".lesson-narration audio").currentTime>=time', arg=target)
            assert page.locator('.narration-active').get_attribute('data-narration-block') == spec['blocks'][12]['id']
            if lesson in ('aula05', 'aula06', 'aula07', 'aula08'):
                page.locator('#' + lesson + '-narrationFollow').check()
                page.evaluate('(time)=>{document.querySelector(".lesson-narration audio").currentTime=time}', spec['blocks'][-1]['start'])
                page.wait_for_function('(lesson)=>document.getElementById(lesson+"-revisao-visual").classList.contains("narration-active")', arg=lesson)
                assert page.locator('#' + lesson + '-revisao-visual details').evaluate_all('(nodes)=>nodes.every(node=>node.open)'), 'Descrição da figura não acompanhou a leitura'
            page.evaluate('document.querySelector("audio.lesson-podcast-player").dispatchEvent(new Event("play"))')
            assert page.evaluate('document.querySelector(".lesson-narration audio").paused')
            page.locator('[data-narration-action="restart"]').click()
            page.wait_for_function('!document.querySelector(".lesson-narration audio").paused && document.querySelector(".lesson-narration audio").currentTime < 2')
            page.evaluate('document.querySelector(".lesson-narration audio").pause()')
            page.wait_for_timeout(150)
            assert 'pausada' in page.locator('#' + lesson + '-narrationStatus').inner_text()
            page.locator('#' + lesson + '-narracao').screenshot(path=str(ROOT.parent.parent / 'materiais-narracao-airflow' / (lesson + ('-player-celular.png' if mobile else '-player-computador.png'))))
            page.locator('[data-narration-action="stop"]').click()
            page.locator('article.lesson-content').evaluate('(node)=>node.scrollIntoView({block:"start"})')
            page.wait_for_timeout(100)
            assert not dock.is_visible(), 'Parar deve encerrar o player flutuante'
            page.locator('[data-narration-action="continue"]').click()
            page.evaluate('''()=>{const audio=document.querySelector(".lesson-narration audio"); audio.currentTime=audio.duration-0.05;}''')
            page.wait_for_function('document.querySelector(".lesson-narration audio").ended')
            assert not dock.is_visible(), 'Conclusão deve ocultar a barra'
            page.locator('[data-narration-action="restart"]').click()
            page.wait_for_function('!document.querySelector(".lesson-narration audio").paused')
            page.locator('article.lesson-content').evaluate('(node)=>node.scrollIntoView({block:"start"})')
            dock.wait_for(state='visible')
            page.evaluate('document.querySelector(".lesson-narration audio").dispatchEvent(new Event("error"))')
            assert 'Não foi possível carregar' in page.locator('#' + lesson + '-narrationStatus').inner_text()
            assert not dock.is_visible(), 'Falha deve ocultar os controles flutuantes'
            other = 'aula02' if lesson == 'aula01' else 'aula01'
            page.goto(origin + f'/cursos/airflow-academy/aulas/{other}.html', wait_until='networkidle')
            assert page.locator('[data-narration-action="continue"]').inner_text() == 'Ouvir do início', 'Posição de outra aula foi reutilizada'
            assert page.evaluate('document.querySelector(".lesson-narration audio").paused')
            assert page.evaluate('document.querySelector(".lesson-narration audio").playbackRate') == 1
            assert not page.locator('.narration-dock').is_visible(), 'Trocar de aula não deve ativar a barra automaticamente'
            assert not errors, errors
            context.close()
            print('OK: player, reprodução real, pausa, sincronização, velocidade, retomada, podcast e erro — ' + ('tela móvel' if mobile else 'computador'))
        browser.close()
finally:
    httpd.shutdown()
