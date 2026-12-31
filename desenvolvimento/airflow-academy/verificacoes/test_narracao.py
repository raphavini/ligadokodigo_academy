"""Protege o recorte editorial e a correspondência entre texto e áudio."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'ferramentas'))
from construir import read_markdown
from narracao import select_aula01, select_lesson, annotate, enhance, book_link, Tree
from gerar_narracao import chunks, paths


class NarracaoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = read_markdown('curso/modulos/modulo-01/aula01.md', 'aula01')
        cls.spec = json.loads((ROOT / 'curso/narracoes/aula01.json').read_text(encoding='utf-8'))

    def test_editorial_selection_and_source_match(self):
        fresh = select_aula01(self.source)
        self.assertEqual(fresh['source_sha256'], self.spec['source_sha256'])
        self.assertEqual([b['text'] for b in fresh['blocks']], [b['text'] for b in self.spec['blocks']])
        sections = {b['section'] for b in fresh['blocks']}
        self.assertTrue(any(s.startswith('11.') for s in sections))
        self.assertFalse(any(re.match(r'(9|10|12)\.', s) for s in sections))
        self.assertEqual(sum(b['kind'] == 'figure' for b in fresh['blocks']), 2)
        self.assertEqual(sum(b['kind'] == 'table' for b in fresh['blocks']), 2)

    def test_annotation_preserves_content_and_rejects_stale_source(self):
        marked = annotate(self.source, self.spec)
        self.assertEqual(re.sub(r' data-narration-block="[^"]+"', '', marked), self.source)
        with self.assertRaises(ValueError):
            annotate(self.source.replace('Airflow', 'Alteração', 1), self.spec)

    def test_code_announcement_and_figure_description_once(self):
        source = '''<section id="aula01"><header class="lesson-hero"><h2>Aula</h2></header>
        <article class="lesson-content"><h3>1. Teoria</h3><p>Use <code>API</code>.</p>
        <div class="codebox"><pre>segredo_do_codigo()</pre></div>
        <figure><img alt="alternativa"><details><summary>Descrição</summary><p>Descrição existente.</p></details></figure>
        <h3>9. Exercício</h3><p>Não narrar exercício.</p><h3>11. Resumo</h3><p>Resumo.</p></article></section>'''
        blocks = select_aula01(source)['blocks']
        text = ' '.join(b['text'] for b in blocks)
        self.assertIn('API', text)
        self.assertNotIn('segredo_do_codigo', text)
        self.assertNotIn('Não narrar', text)
        self.assertEqual(sum(b['kind'] == 'code' for b in blocks), 1)
        self.assertEqual(text.count('Descrição existente.'), 1)

    def test_audio_timeline_and_offline_book(self):
        blocks = self.spec['blocks']
        self.assertEqual(blocks[0]['start'], 0)
        self.assertEqual(blocks[-1]['end'], self.spec['duration'])
        for left, right in zip(blocks, blocks[1:]):
            self.assertLess(left['start'], left['end'])
            self.assertAlmostEqual(left['end'], right['start'], places=3)
        online = enhance(self.source, self.spec)
        self.assertEqual(online.count('id="aula01-narrationAudio"'), 1)
        book = book_link(online)
        self.assertNotIn('-narrationAudio"', book)
        self.assertNotIn('-narration-data"', book)
        self.assertIn(self.spec['audio_url'], book)

    def test_chunks_cover_every_word(self):
        for block in self.spec['blocks']:
            pieces = chunks(block['spoken'])
            self.assertTrue(all(len(p) <= 320 for p in pieces))
            self.assertEqual(' '.join(pieces), re.sub(r'\s+', ' ', block['spoken']).strip())


class Aula02Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = read_markdown('curso/modulos/modulo-01/aula02.md', 'aula02')
        cls.spec = json.loads((ROOT / 'curso/narracoes/aula02.json').read_text(encoding='utf-8'))

    def test_recorte_exclui_exercicios_quiz_e_codigo_das_figuras(self):
        fresh = select_lesson(self.source, 'aula02')
        self.assertEqual(fresh['source_sha256'], self.spec['source_sha256'])
        self.assertEqual([b['text'] for b in fresh['blocks']], [b['text'] for b in self.spec['blocks']])
        sections = {int(b['section'].split('.')[0]) for b in fresh['blocks'] if b['section'] != 'Apresentação'}
        self.assertEqual(sections, {*range(1, 12), 14})
        text = ' '.join(b['text'] for b in fresh['blocks'])
        self.assertNotIn('import pendulum', text)
        self.assertNotIn('Gabarito comentado', text)
        self.assertNotIn('─', text)
        self.assertEqual(sum(b['kind'] == 'figure' for b in fresh['blocks']), 3)
        self.assertEqual(sum(b['kind'] == 'table' for b in fresh['blocks']), 4)
        self.assertEqual(sum(b['kind'] == 'code' for b in fresh['blocks']), 4)
        figure = next(b for b in fresh['blocks'] if b['kind'] == 'figure')
        self.assertIn('As três extrações não dependem', figure['text'])
        self.assertIn('Consulte-o na página', figure['text'])

    def test_anotacao_preserva_texto_e_livro_tem_link_correto(self):
        marked = annotate(self.source, self.spec)
        self.assertEqual(re.sub(r' data-narration-block="[^"]+"', '', marked), self.source)
        online = enhance(self.source, self.spec)
        self.assertIn('id="aula02-narracao"', online)
        self.assertNotIn('id="aula01-narracao"', online)
        book = book_link(online)
        self.assertIn('id="aula02-narracao"', book)
        self.assertIn(self.spec['audio_url'], book)
        self.assertNotIn('-narrationAudio"', book)
        self.assertNotIn('-narration-data"', book)
        with self.assertRaises(ValueError):
            annotate(self.source.replace('Airflow', 'Alteração', 1), self.spec)

    def test_todos_trechos_cobertos_sem_sobreposicao(self):
        blocks = self.spec['blocks']
        self.assertEqual(blocks[0]['start'], 0)
        self.assertEqual(blocks[-1]['end'], self.spec['duration'])
        for i, block in enumerate(blocks):
            self.assertEqual(block['id'], f'aula02-voz-{i+1:03d}')
            self.assertLess(block['start'], block['end'])
            if i:
                self.assertAlmostEqual(blocks[i-1]['end'], block['start'], places=3)
            pieces = chunks(block['spoken'])
            self.assertTrue(all(len(p) <= 320 for p in pieces))
            self.assertEqual(' '.join(pieces), re.sub(r'\s+', ' ', block['spoken']).strip())


class Aula03Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = read_markdown('curso/modulos/modulo-01/aula03.md', 'aula03')
        cls.spec = json.loads((ROOT / 'curso/narracoes/aula03.json').read_text(encoding='utf-8'))

    def test_recorte_preserva_legendas_callouts_e_exclui_exercicios(self):
        fresh = select_lesson(self.source, 'aula03')
        self.assertEqual(fresh['source_sha256'], self.spec['source_sha256'])
        self.assertEqual([b['text'] for b in fresh['blocks']], [b['text'] for b in self.spec['blocks']])
        sections = {int(b['section'].split('.')[0]) for b in fresh['blocks'] if b['section'] != 'Apresentação'}
        self.assertEqual(sections, {*range(1, 9), 11})
        text = ' '.join(b['text'] for b in fresh['blocks'])
        self.assertIn('Modelo mental:', text)
        self.assertIn('Aplicação no projeto integrador GCP:', text)
        self.assertNotIn('carga_clientes_diaria', text)
        self.assertNotIn('Qual componente interpreta os arquivos', text)
        figures = [b for b in fresh['blocks'] if b['kind'] == 'figure']
        self.assertEqual(len(figures), 2)
        self.assertEqual(sum(b['kind'] == 'table' for b in fresh['blocks']), 2)
        self.assertIn('Leitura do fluxo:', figures[0]['text'])
        self.assertIn('Consulte-o na página.', figures[0]['text'])
        self.assertNotIn('Worker(s)', figures[0]['text'])
        self.assertNotIn('+----', figures[0]['text'])
        self.assertIn('uma pasta local não garante versões históricas', figures[1]['text'])
        self.assertIn('Para diagnosticar:', figures[1]['text'])

    def test_html_preservado_e_livro_sem_player(self):
        marked = annotate(self.source, self.spec)
        self.assertEqual(re.sub(r' data-narration-block="[^"]+"', '', marked), self.source)
        online = enhance(self.source, self.spec)
        self.assertEqual(online.count('id="aula03-narrationAudio"'), 1)
        book = book_link(online)
        self.assertIn('id="aula03-narracao"', book)
        self.assertIn(self.spec['audio_url'], book)
        self.assertNotIn('-narrationAudio"', book)
        self.assertNotIn('-narration-data"', book)
        with self.assertRaises(ValueError):
            annotate(self.source.replace('Airflow', 'Alteração', 1), self.spec)

    def test_timeline_e_cobertura(self):
        blocks = self.spec['blocks']
        self.assertEqual(blocks[0]['start'], 0)
        self.assertEqual(blocks[-1]['end'], self.spec['duration'])
        for i, block in enumerate(blocks):
            self.assertEqual(block['id'], f'aula03-voz-{i+1:03d}')
            self.assertLess(block['start'], block['end'])
            if i:
                self.assertAlmostEqual(blocks[i-1]['end'], block['start'], places=3)
            pieces = chunks(block['spoken'])
            self.assertTrue(all(len(p) <= 320 for p in pieces))
            self.assertEqual(' '.join(pieces), re.sub(r'\s+', ' ', block['spoken']).strip())


class Aula04Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = read_markdown('curso/modulos/modulo-01/aula04.md', 'aula04')
        cls.spec = json.loads((ROOT / 'curso/narracoes/aula04.json').read_text(encoding='utf-8'))

    def test_recorte_comparacoes_codigo_e_descricao_do_infografico(self):
        fresh = select_lesson(self.source, 'aula04')
        self.assertEqual(fresh['source_sha256'], self.spec['source_sha256'])
        self.assertEqual([b['text'] for b in fresh['blocks']], [b['text'] for b in self.spec['blocks']])
        sections = {int(b['section'].split('.')[0]) for b in fresh['blocks'] if b['section'] != 'Apresentação'}
        self.assertEqual(sections, {*range(1, 10), 12})
        text = ' '.join(b['text'] for b in fresh['blocks'])
        self.assertIn('Estilo legado (Airflow 2)', text)
        self.assertIn('Interface pública (Airflow 3)', text)
        self.assertIn('Regra de produção', text)
        self.assertNotIn('from airflow', text)
        self.assertNotIn('exemplo_airflow_3', text)
        self.assertNotIn('Resposta:', text)
        self.assertNotIn('Considere uma plataforma Airflow 2.x', text)
        self.assertEqual(sum(b['kind'] == 'code' for b in fresh['blocks']), 5)
        self.assertEqual(sum(b['kind'] == 'table' for b in fresh['blocks']), 1)
        figures = [b for b in fresh['blocks'] if b['kind'] == 'figure']
        self.assertEqual(len(figures), 1)
        self.assertIn('backup e plano de retorno', figures[0]['text'])
        self.assertIn('TaskGroups organizam tarefas', figures[0]['text'])

    def test_conteudo_preservado_e_livro_sem_player(self):
        marked = annotate(self.source, self.spec)
        self.assertEqual(re.sub(r' data-narration-block="[^"]+"', '', marked), self.source)
        online = enhance(self.source, self.spec)
        self.assertEqual(online.count('id="aula04-narrationAudio"'), 1)
        book = book_link(online)
        self.assertIn('id="aula04-narracao"', book)
        self.assertIn(self.spec['audio_url'], book)
        self.assertNotIn('-narrationAudio"', book)
        self.assertNotIn('-narration-data"', book)
        with self.assertRaises(ValueError):
            annotate(self.source.replace('Airflow', 'Alteração', 1), self.spec)

    def test_timeline_cobre_todo_o_roteiro(self):
        blocks = self.spec['blocks']
        self.assertEqual(blocks[0]['start'], 0)
        self.assertEqual(blocks[-1]['end'], self.spec['duration'])
        for i, block in enumerate(blocks):
            self.assertEqual(block['id'], f'aula04-voz-{i+1:03d}')
            self.assertLess(block['start'], block['end'])
            if i:
                self.assertAlmostEqual(blocks[i-1]['end'], block['start'], places=3)
            pieces = chunks(block['spoken'])
            self.assertTrue(all(len(p) <= 320 for p in pieces))
            self.assertEqual(' '.join(pieces), re.sub(r'\s+', ' ', block['spoken']).strip())


class Aula05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = read_markdown('curso/modulos/modulo-01/aula05.md', 'aula05')
        cls.spec = json.loads((ROOT / 'curso/narracoes/aula05.json').read_text(encoding='utf-8'))

    def test_recorte_exclui_exercicio_referencias_e_comandos_em_bloco(self):
        fresh = select_lesson(self.source, 'aula05')
        self.assertEqual(fresh['source_sha256'], self.spec['source_sha256'])
        self.assertEqual([b['text'] for b in fresh['blocks']], [b['text'] for b in self.spec['blocks']])
        sections = {int(b['section'].split('.')[0]) for b in fresh['blocks'] if re.match(r'^\d+\.', b['section'])}
        self.assertEqual(sections, {*range(1, 12), 14})
        text = ' '.join(b['text'] for b in fresh['blocks'])
        self.assertIn('Componentes Airflow', text)
        self.assertIn('Cuidado com volumes', text)
        self.assertNotIn('docker --version', text)
        self.assertNotIn('from airflow.sdk import dag', text)
        self.assertNotIn('Resposta:', text)
        self.assertNotIn('Execute o laboratório do início ao fim', text)
        self.assertNotIn('Documentação oficial — Running Airflow', text)
        self.assertNotIn('Arquivo docker-compose.yaml oficial', text)
        self.assertEqual(sum(b['kind'] == 'code' for b in fresh['blocks']), len(re.findall(r'<pre\b', self.source)))
        self.assertIn('Fernet protege campos sensíveis persistidos', text)
        self.assertIn('Esse endpoint não verifica se o worker Celery', text)
        self.assertNotIn('base64.urlsafe_b64encode', text)
        self.assertNotIn('sudo chown', text)
        self.assertEqual(sum(b['kind'] == 'table' for b in fresh['blocks']), 3)
        figures = [b for b in fresh['blocks'] if b['kind'] == 'figure']
        self.assertEqual(len(figures), 1)
        self.assertIn('bind mount', figures[0]['text'])
        self.assertIn('Inicialize o banco com airflow-init', figures[0]['text'])

    def test_figura_externa_e_html_preservados_com_bloqueio_de_roteiro_antigo(self):
        marked = annotate(self.source, self.spec)
        self.assertEqual(re.sub(r' data-narration-block="[^"]+"', '', marked), self.source)
        online = enhance(self.source, self.spec)
        self.assertEqual(online.count('id="aula05-narrationAudio"'), 1)
        book = book_link(online)
        self.assertIn('id="aula05-narracao"', book)
        self.assertIn(self.spec['audio_url'], book)
        self.assertNotIn('-narrationAudio"', book)
        self.assertNotIn('-narration-data"', book)
        with self.assertRaises(ValueError):
            annotate(self.source.replace('Airflow', 'Alteração', 1), self.spec)
        with self.assertRaises(ValueError):
            annotate(self.source.replace('Inicialize o banco com airflow-init', 'Alteração na descrição da figura'), self.spec)
        with self.assertRaises(ValueError):
            annotate(self.source.replace('<section class="panel lesson-complement" id="aula05-infografico"', '<p>Texto acrescentado antes da figura.</p><section class="panel lesson-complement" id="aula05-infografico"'), self.spec)

    def test_timeline_cobre_o_roteiro_incluindo_revisao_visual(self):
        blocks = self.spec['blocks']
        self.assertEqual(blocks[0]['start'], 0)
        self.assertEqual(blocks[-1]['kind'], 'figure')
        self.assertEqual(blocks[-1]['end'], self.spec['duration'])
        for i, block in enumerate(blocks):
            self.assertEqual(block['id'], f'aula05-voz-{i+1:03d}')
            self.assertLess(block['start'], block['end'])
            if i:
                self.assertAlmostEqual(blocks[i-1]['end'], block['start'], places=3)
            pieces = chunks(block['spoken'])
            self.assertTrue(all(len(p) <= 320 for p in pieces))
            self.assertEqual(' '.join(pieces), re.sub(r'\s+', ' ', block['spoken']).strip())


class Aula06Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = read_markdown('curso/modulos/modulo-01/aula06.md', 'aula06')
        cls.spec = json.loads((ROOT / 'curso/narracoes/aula06.json').read_text(encoding='utf-8'))

    def test_recorte_codigo_referencias_e_infografico(self):
        fresh = select_lesson(self.source, 'aula06')
        self.assertEqual(fresh['source_sha256'], self.spec['source_sha256'])
        self.assertEqual([b['text'] for b in fresh['blocks']], [b['text'] for b in self.spec['blocks']])
        sections = {int(b['section'].split('.')[0]) for b in fresh['blocks'] if re.match(r'^\d+\.', b['section'])}
        self.assertEqual(sections, {*range(1, 15), 17})
        text = ' '.join(b['text'] for b in fresh['blocks'])
        self.assertIn('Evite no nível global', text)
        self.assertIn('Prefira dentro da task', text)
        self.assertIn('Não transporte grandes volumes com XCom', text)
        self.assertNotIn('import requests', text)
        self.assertNotIn('def pipeline_vendas', text)
        self.assertNotIn('Amplie o pipeline de vendas', text)
        self.assertNotIn('Resposta:', text)
        self.assertNotIn('TaskFlow API — Airflow 3.4.1', text)
        self.assertNotIn('CLI Reference — comandos Airflow', text)
        self.assertEqual(sum(b['kind'] == 'code' for b in fresh['blocks']), 15)
        self.assertEqual(sum(b['kind'] == 'table' for b in fresh['blocks']), 0)
        figures = [b for b in fresh['blocks'] if b['kind'] == 'figure']
        self.assertEqual(len(figures), 1)
        self.assertIn('Exibir um resumo nos logs não garante idempotência', figures[0]['text'])
        money = next(b for b in self.spec['blocks'] if 'R$ 4.020,00' in b['text'])
        self.assertIn('quatro mil e vinte reais', money['spoken'])
        self.assertIn('mil trezentos e quarenta reais', money['spoken'])

    def test_preserva_html_e_rejeita_mudanca_na_figura(self):
        marked = annotate(self.source, self.spec)
        self.assertEqual(re.sub(r' data-narration-block="[^"]+"', '', marked), self.source)
        online = enhance(self.source, self.spec)
        self.assertEqual(online.count('id="aula06-narrationAudio"'), 1)
        book = book_link(online)
        self.assertIn('id="aula06-narracao"', book)
        self.assertIn(self.spec['audio_url'], book)
        self.assertNotIn('-narrationAudio"', book)
        self.assertNotIn('-narration-data"', book)
        for changed in (self.source.replace('Airflow', 'Alteração', 1),
                        self.source.replace('Exibir um resumo nos logs não garante idempotência', 'Descrição alterada'),
                        self.source.replace('<section class="panel lesson-complement" id="aula06-infografico"', '<p>Texto novo.</p><section class="panel lesson-complement" id="aula06-infografico"')):
            with self.assertRaises(ValueError):
                annotate(changed, self.spec)

    def test_timeline_e_cobertura_ate_revisao_visual(self):
        blocks = self.spec['blocks']
        self.assertEqual(blocks[0]['start'], 0)
        self.assertEqual(blocks[-1]['kind'], 'figure')
        self.assertEqual(blocks[-1]['end'], self.spec['duration'])
        for i, block in enumerate(blocks):
            self.assertEqual(block['id'], f'aula06-voz-{i+1:03d}')
            self.assertLess(block['start'], block['end'])
            if i:
                self.assertAlmostEqual(blocks[i-1]['end'], block['start'], places=3)
            pieces = chunks(block['spoken'])
            self.assertTrue(all(len(p) <= 320 for p in pieces))
            self.assertEqual(' '.join(pieces), re.sub(r'\s+', ' ', block['spoken']).strip())


class Aula07Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = read_markdown(paths('aula07')[0], 'aula07')
        cls.spec = json.loads((ROOT / 'curso/narracoes/aula07.json').read_text(encoding='utf-8'))

    def test_modulo02_e_recorte_editorial(self):
        self.assertEqual(paths('aula07')[0], 'curso/modulos/modulo-02/aula07.md')
        self.assertEqual(paths('aula06')[0], 'curso/modulos/modulo-01/aula06.md')
        with self.assertRaises(ValueError):
            paths('aula99')
        fresh = select_lesson(self.source, 'aula07')
        self.assertEqual(fresh['source_sha256'], self.spec['source_sha256'])
        self.assertEqual([b['text'] for b in fresh['blocks']], [b['text'] for b in self.spec['blocks']])
        sections = {int(b['section'].split('.')[0]) for b in fresh['blocks'] if re.match(r'^\d+\.', b['section'])}
        self.assertEqual(sections, {*range(1, 9), 10, 13})
        text = ' '.join(b['text'] for b in fresh['blocks'])
        self.assertIn('Princípio de engenharia', text)
        self.assertIn('Parsing não é execução de tarefa', text)
        self.assertIn('O teste unitário valida a regra de negócio', text)
        self.assertNotIn('def calcular_resumo', text)
        self.assertNotIn('import requests', text)
        self.assertNotIn('Dentro do projeto Docker Compose da Aula 05:', text)
        self.assertNotIn('Resposta:', text)
        self.assertNotIn('Best Practices — parsing e estrutura de DAGs', text)
        self.assertEqual(sum(b['kind'] == 'code' for b in fresh['blocks']), 7)
        self.assertEqual(sum(b['kind'] == 'table' for b in fresh['blocks']), 2)
        figures = [b for b in fresh['blocks'] if b['kind'] == 'figure']
        self.assertEqual(len(figures), 1)
        self.assertIn('Criar src/ não instala o pacote', figures[0]['text'])
        self.assertIn('não há envio direto da DAG ao Scheduler', figures[0]['text'])

    def test_preserva_html_e_verifica_figura_externa(self):
        marked = annotate(self.source, self.spec)
        self.assertEqual(re.sub(r' data-narration-block="[^"]+"', '', marked), self.source)
        online = enhance(self.source, self.spec)
        self.assertEqual(online.count('id="aula07-narrationAudio"'), 1)
        book = book_link(online)
        self.assertIn('id="aula07-narracao"', book)
        self.assertIn(self.spec['audio_url'], book)
        self.assertNotIn('-narrationAudio"', book)
        self.assertNotIn('-narration-data"', book)
        for changed in (self.source.replace('Airflow', 'Alteração', 1),
                        self.source.replace('Criar src/ não instala o pacote', 'Descrição alterada'),
                        self.source.replace('<section class="panel lesson-complement" id="aula07-infografico"', '<p>Texto novo.</p><section class="panel lesson-complement" id="aula07-infografico"')):
            with self.assertRaises(ValueError):
                annotate(changed, self.spec)

    def test_timeline_e_texto_cobertos(self):
        blocks = self.spec['blocks']
        self.assertEqual(blocks[0]['start'], 0)
        self.assertEqual(blocks[-1]['kind'], 'figure')
        self.assertEqual(blocks[-1]['end'], self.spec['duration'])
        for i, block in enumerate(blocks):
            self.assertEqual(block['id'], f'aula07-voz-{i+1:03d}')
            self.assertLess(block['start'], block['end'])
            if i:
                self.assertAlmostEqual(blocks[i-1]['end'], block['start'], places=3)
            pieces = chunks(block['spoken'])
            self.assertTrue(all(len(p) <= 320 for p in pieces))
            self.assertEqual(' '.join(pieces), re.sub(r'\s+', ' ', block['spoken']).strip())


class Aula08Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = read_markdown(paths('aula08')[0], 'aula08')
        cls.spec = json.loads((ROOT / 'curso/narracoes/aula08.json').read_text(encoding='utf-8'))

    def test_modulo02_e_recorte_editorial(self):
        self.assertEqual(paths('aula08')[0], 'curso/modulos/modulo-02/aula08.md')
        self.assertEqual(paths('aula06')[0], 'curso/modulos/modulo-01/aula06.md')
        with self.assertRaises(ValueError):
            paths('aula99')
        fresh = select_lesson(self.source, 'aula08')
        self.assertEqual(fresh['source_sha256'], self.spec['source_sha256'])
        self.assertEqual([b['text'] for b in fresh['blocks']], [b['text'] for b in self.spec['blocks']])
        sections = {int(b['section'].split('.')[0]) for b in fresh['blocks'] if re.match(r'^\d+\.', b['section'])}
        self.assertEqual(sections, {*range(1, 11), 14})
        text = ' '.join(b['text'] for b in fresh['blocks'])
        self.assertIn('Ideia central', text)
        self.assertIn('Atenção ao momento de execução', text)
        self.assertIn('Regra prática para engenharia de dados', text)
        self.assertNotIn('def pipeline_taskflow', text)
        self.assertNotIn('import pendulum', text)
        self.assertNotIn('Passo 1 — crie o arquivo', text)
        self.assertNotIn('Resposta:', text)
        self.assertNotIn('Tutorial oficial de TaskFlow API', text)
        self.assertEqual(sum(b['kind'] == 'code' for b in fresh['blocks']), 6)
        self.assertEqual(sum(b['kind'] == 'table' for b in fresh['blocks']), 2)
        figures = [b for b in fresh['blocks'] if b['kind'] == 'figure']
        self.assertEqual(len(figures), 1)
        self.assertIn('Os desenhos de código com @python() são simbólicos', figures[0]['text'])
        self.assertIn('multiple_outputs=True separa saídas de dicionário', figures[0]['text'])

    def test_preserva_html_e_verifica_figura_externa(self):
        marked = annotate(self.source, self.spec)
        self.assertEqual(re.sub(r' data-narration-block="[^"]+"', '', marked), self.source)
        online = enhance(self.source, self.spec)
        self.assertEqual(online.count('id="aula08-narrationAudio"'), 1)
        book = book_link(online)
        self.assertIn('id="aula08-narracao"', book)
        self.assertIn(self.spec['audio_url'], book)
        self.assertNotIn('-narrationAudio"', book)
        self.assertNotIn('-narration-data"', book)
        for changed in (self.source.replace('Airflow', 'Alteração', 1),
                        self.source.replace('Os desenhos de código com @python() são simbólicos', 'Descrição alterada'),
                        self.source.replace('<section class="panel lesson-complement" id="aula08-infografico"', '<p>Texto novo.</p><section class="panel lesson-complement" id="aula08-infografico"')):
            with self.assertRaises(ValueError):
                annotate(changed, self.spec)

    def test_timeline_e_texto_cobertos(self):
        blocks = self.spec['blocks']
        self.assertEqual(blocks[0]['start'], 0)
        self.assertEqual(blocks[-1]['kind'], 'figure')
        self.assertEqual(blocks[-1]['end'], self.spec['duration'])
        for i, block in enumerate(blocks):
            self.assertEqual(block['id'], f'aula08-voz-{i+1:03d}')
            self.assertLess(block['start'], block['end'])
            if i:
                self.assertAlmostEqual(blocks[i-1]['end'], block['start'], places=3)
            pieces = chunks(block['spoken'])
            self.assertTrue(all(len(p) <= 320 for p in pieces))
            self.assertEqual(' '.join(pieces), re.sub(r'\s+', ' ', block['spoken']).strip())


if __name__ == '__main__':
    unittest.main()
