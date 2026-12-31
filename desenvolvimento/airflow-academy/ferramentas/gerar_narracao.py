"""Prepara e gera localmente as narrações autorizadas (Kokoro/CPU)."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time

from construir import read_markdown
from narracao import select_lesson, SECTIONS

ROOT = Path(__file__).resolve().parents[1]
VOICES = {'pf_dora': 'Dora', 'pm_alex': 'Alex', 'pm_santa': 'Santa'}
GLOSSARY = {
    'Apache Airflow': 'Apache Érflou', 'Airflow': 'Érflou',
    'workflows': 'uórquiflous', 'workflow': 'uórquiflou',
    'pipelines': 'páiplaines', 'pipeline': 'páiplaine',
    'Python': 'Páiton', 'BigQuery': 'Big Quéri', 'Cloud Storage': 'Cláud Estórage',
    'PostgreSQL': 'Póstgres', 'Dataproc': 'Dátaproc', 'PySpark': 'Pái Spárqui',
    'Spark': 'Spárqui', 'Looker': 'Lúquer', 'Silver': 'Sílver', 'Gold': 'Gôuld',
    'schema': 'esquema', 'SQL': 'ésse quê éle', 'GCS': 'gê cê ésse',
    'APIs': 'a pê is', 'API': 'a pê i', 'BI': 'bê i', 'XCom': 'équis com',
    'dbt': 'dê bê tê', 'batch': 'bétch', 'streaming': 'estríming',
    'warehouse': 'uérráuse', 'datasets': 'dêita séts', 'tasks': 'tásques',
    'logs': 'lógues', 'jobs': 'djóbs', 'cloud': 'cláud',
}

GLOSSARY_AULA02 = {
    'airflow.sdk': 'Érflou ponto ésse dê cá',
    'Task Instances': 'tásqui ínstansis', 'Task Instance': 'tásqui ínstans',
    'DAG Runs': 'dág râns', 'DAG Run': 'dág rân', 'DAGs': 'dáguis', 'DAG': 'dág',
    'TaskFlow': 'tásqui flou', 'Tasks': 'tásquis', 'Task': 'tásqui',
    'upstream': 'âpstrím', 'downstream': 'dáunstrím', 'Scheduler': 'esquéduler',
    'workers': 'uôrquers', 'worker': 'uôrquer', 'Operators': 'óperêitors', 'Operator': 'óperêitor',
    'Sensors': 'sênsors', 'Sensor': 'sensor', 'logical_date': 'lódjical dêit',
    'logical date': 'lódjical dêit', 'data_interval_start': 'dêita ínterval start',
    'data_interval_end': 'dêita ínterval énd', 'data interval': 'dêita ínterval',
    'up_for_retry': 'âp fór ritrài', 'scheduled': 'esquéduld', 'success': 'sacséss',
    'Task SDK': 'tásqui ésse dê cá', 'SDK': 'ésse dê cá', 'API': 'a pê i',
    'backfills': 'bécfils', 'retry': 'ritrài', 'Retries': 'ritràis',
    'runs': 'râns', 'Run': 'rân', 'DataFrames': 'dêita frêims', 'DataFrame': 'dêita frêim',
    'URI': 'u érre i', 'trigger rules': 'tríguer rúls',
}


GLOSSARY_AULA03 = GLOSSARY_AULA02 | {
    'Task Execution API': 'tásqui éxecúxion a pê i',
    'Metadata Database': 'méta dêita dêita bêise', 'Metadata DB': 'méta dêita dê bê',
    'DAG Processor': 'dág prócessor', 'DAG Bundles': 'dág bândous', 'DAG Bundle': 'dág bândou',
    'API Server': 'a pê i sérver', 'Triggerer': 'tríguerrer',
    'LocalExecutor': 'lôucal execútor', 'CeleryExecutor': 'sélery execútor',
    'KubernetesExecutor': 'cubernétis execútor', 'Kubernetes': 'cubernétis', 'Celery': 'sélery',
    'Task SDK': 'tásqui ésse dê cá', 'deferrable': 'diférabol', 'deferred': 'difêrd',
    'triggers': 'tríguers', 'trigger': 'tríguer', 'defer': 'difêr',
    'bundle': 'bândou', 'bundles': 'bândous', 'MySQL': 'mai ésse quê éle',
    'REST': 'rést', 'UI': 'u i', 'GCP': 'gê cê pê', 'S3': 'ésse três',
    'DataFrames': 'dêita frêims', 'providers': 'prováiders', 'plugins': 'plâguins',
    'deployments': 'diplóiments', 'storage': 'estórage', 'parsing': 'párssing',
    'Git': 'guit', 'timetable': 'táim têibol', 'pods': 'póds',
}


GLOSSARY_AULA04 = GLOSSARY_AULA03 | {
    'Assets': 'ássets', 'Asset': 'ásset', 'Datasets': 'dêita séts', 'Dataset': 'dêita sét',
    'SubDAGs': 'sâb dáguis', 'SubDAG': 'sâb dág', 'TaskGroups': 'tásqui grúps', 'TaskGroup': 'tásqui grúp',
    'airflow.models': 'Érflou ponto módels', 'airflow.decorators': 'Érflou ponto décoreitors',
    'airflowctl': 'Érflou cê tê éle', 'CLI': 'cê éle i', 'SQLAlchemy': 'ésse quê éle álquemi',
    'catchup_by_default': 'kétchap bai difólt', 'catchup': 'kétchap',
    'execution_date': 'execúxion dêit', 'False': 'fóls', 'SLAs': 'ésse éle ás',
    'Standard Provider': 'estândard prováider', 'Standard': 'estândard', 'provider': 'prováider',
    'Webserver': 'uéb sérver', 'namespace': 'nêim spêis', 'core': 'cór',
    'decorator': 'décoreitor', 'runtime': 'rân táim', 'heartbeat': 'hárt bit', 'XComs': 'équis cons',
    'outlets': 'áutlets', 'inlets': 'ínlets', 'rollout': 'rôul áut', 'rollback': 'rôul bék',
    'backup': 'bécap', 'upgrade': 'âp grêid', 'downgrade': 'dáun grêid',
    'Docker': 'dóquer', 'hooks': 'rúcs', 'Timetables': 'táim têibols',
    'deployment': 'diplóiment', 'endpoints': 'énd póints',
}


GLOSSARY_AULA05 = GLOSSARY_AULA04 | {
    'Docker Compose': 'dóquer compôuz', 'Docker Desktop': 'dóquer désquitóp',
    'Docker Engine': 'dóquer éndjin', 'quick-start': 'quíqui start',
    'WSL': 'dáblio ésse éle', 'macOS': 'méqui ó ésse', 'Linux': 'línux',
    'Redis': 'rédiss', 'broker': 'brôuquer', 'containers': 'contêiners', 'container': 'contêiner',
    'healthchecks': 'rélth chéques', 'healthcheck': 'rélth chéqu', 'healthy': 'rélthi',
    'x-airflow-common': 'équis Érflou cómon', 'depends_on': 'dipénds on',
    'http://localhost:8080': 'endereço local, porta oito mil e oitenta',
    'dags/aula05_primeira_dag.py': 'pasta dáguis, arquivo aula zero cinco primeira dág ponto pai',
    'aula05_primeira_dag': 'aula zero cinco primeira dág',
    'docker-compose.yaml': 'dóquer compôuz ponto iámol', '.env': 'ponto éne vê',
    'docker-compose': 'dóquer hífen compôuz', 'docker compose': 'dóquer compôuz',
    'YAML': 'iámol', 'AIRFLOW_UID': 'Érflou u i dê',
    'UID/GID': 'u i dê e gê i dê', 'WSL 2': 'dáblio ésse éle dois',
    'schedule=None': 'esquédul igual a nân', '--volumes': 'opção volumes',
    'Graph': 'gréf', 'Grid': 'gríd', 'bind mount': 'báind máunt',
}


GLOSSARY_AULA06 = GLOSSARY_AULA05 | {
    'dags/aula06_pipeline_vendas.py': 'pasta dáguis, arquivo aula zero seis páiplaine vendas ponto pai',
    'aula06_pipeline_vendas': 'aula zero seis páiplaine vendas',
    'R$ 4.020,00': 'quatro mil e vinte reais', 'R$ 1.340,00': 'mil trezentos e quarenta reais',
    'retry_delay': 'ritrài dilêi', 'execution_timeout': 'execúxion táim áut',
    'start_date': 'start dêit', 'dag_id': 'dág ai dê', 'catchup=False': 'kétchap igual a fóls',
    'pipeline_vendas()': 'páiplaine vendas', 'payload': 'pêilôud',
    'Secrets Backend': 'sícrets béquend', 'Connections': 'conéctions',
    'XComArg': 'équis com árg', 'timezone': 'táim zôun', 'timeout': 'táim áut',
    'Timeouts': 'táim áuts', 'staging': 'estêidjing', 'merge': 'mêrdj',
    'airflow dags test': 'Érflou dáguis tést',
}


GLOSSARY_AULA07 = GLOSSARY_AULA06 | {
    'Naming conventions': 'nêiming convênxions', 'anti-patterns': 'ânti péterns',
    'anti-pattern': 'ânti pétern', 'PYTHONPATH': 'páiton péth', 'pytest': 'pái tést',
    'dags_folder': 'dáguis fôulder', 'src/academy/vendas/transform.py': 'pasta ésse érre cê, pacote academy vendas, arquivo transform ponto pai',
    'tests/unit/test_transform.py': 'pasta tésts unit, arquivo tést transform ponto pai',
    'dags/': 'pasta dáguis', 'src/': 'pasta ésse érre cê', 'tests/': 'pasta tésts', 'include/': 'pasta inclúd',
    'Variables': 'vériabous', 'Params': 'párams', 'HTTP': 'agá tê tê pê',
}


GLOSSARY_AULA08 = GLOSSARY_AULA07 | {
    'multiple_outputs=True': 'múltipol áutputs igual a trú',
    'multiple_outputs': 'múltipol áutputs', 'XComArgs': 'équis com árgs',
    'PythonOperator': 'páiton óperêitor', 'python_callable': 'páiton cólabol',
    'BashOperator': 'bésh óperêitor', 'do_xcom_push': 'du équis com púsh',
    'return_value': 'ritârn váliu', '.override()': 'ponto ôuverráid',
    '.output': 'ponto áutput', 'task_id': 'tásqui ai dê',
    'decorators': 'décoreitors', 'serializers': 'sírialaizers',
    'object storage': 'óbdject estórage', 'backend': 'béquend',
    'templated': 'têmpleited', 'URIs': 'u érre is',
    '@python()': 'arroba páiton', '<<': 'operador de dependência à esquerda',
}


def glossary_for(lesson):
    extra = {'aula02': GLOSSARY_AULA02, 'aula03': GLOSSARY_AULA03, 'aula04': GLOSSARY_AULA04, 'aula05': GLOSSARY_AULA05, 'aula06': GLOSSARY_AULA06, 'aula07': GLOSSARY_AULA07, 'aula08': GLOSSARY_AULA08}.get(lesson, {})
    if lesson == 'aula05':
        extra = extra | {
            'FERNET_KEY': 'fêrnet quêi', 'Fernet': 'Fêrnet', 'Uvicorn': 'iúvicórn',
            'Base64': 'bêise sessenta e quatro', 'UID': 'u i dê', 'GID': 'gê i dê',
            'root:root': 'rúti dois pontos rúti', 'root': 'rúti',
            'Bash': 'bésh', 'PowerShell': 'páuer chél', 'touch': 'tâtch',
            'healthy': 'rélthi', 'unhealthy': 'an rélthi', 'heartbeats': 'hárt bits',
            'healthcheck.test': 'rélth chéqu ponto tést', 'timeout': 'táim áut',
            'queued': 'quiúd', 'running': 'râning', 'run ID': 'rân ai dê',
            'Exited': 'équisited', 'CeleryExecutor': 'sélery execútor',
            'Task Instance': 'tásqui ínstans', 'Logs': 'lógues', 'Events': 'ivénts',
            'trigger_dag_run': 'tríguer dág rân', 'patch_dag': 'pétch dág',
            'stuck in queued reschedule': 'stâk in quiúd ri esquédul',
            'scheduler.task_queued_timeout': 'esquéduler ponto tásqui quiúd táim áut',
            'airflow-apiserver': 'Érflou a pê i sérver', 'airflow-worker': 'Érflou uôrquer',
            'airflow-dag-processor': 'Érflou dág prócessor', 'airflow-init': 'Érflou inít',
        }
    return GLOSSARY | extra


def spoken(text, lesson='aula01'):
    text = re.sub(r'^\d+\.\s*', '', text)
    if lesson in ('aula03', 'aula04', 'aula05', 'aula06', 'aula07', 'aula08'):
        text = re.sub(r'^\d+\s+', '', text)
        text = re.sub(r'\b([23])\.x\b', r'\1 ponto xis', text)
    glossary = glossary_for(lesson)
    for original, pronunciation in sorted(glossary.items(), key=lambda item: -len(item[0])):
        text = re.sub(r'(?<!\w)' + re.escape(original) + r'(?!\w)', lambda _: pronunciation, text, flags=re.I)
    text = text.replace('→', ', depois, ').replace('—', '. ').replace('/', ' ou ')
    text = text.replace('_', ' ')
    if lesson in ('aula02', 'aula03', 'aula04', 'aula05', 'aula06', 'aula07', 'aula08'):
        text = text.replace('`', '').replace('>>', ', depois, ').replace('@', 'arroba ')
    text = re.sub(r'\b02h\b', 'duas horas', text)
    return re.sub(r'\s+', ' ', text).strip()


def paths(lesson):
    catalog = json.loads((ROOT / 'curso/curso.json').read_text(encoding='utf-8'))
    entry = next((item for item in catalog['aulas'] if item['id'] == lesson), None)
    if lesson not in SECTIONS or entry is None:
        raise ValueError('Aula sem narração autorizada: ' + lesson)
    return (entry['fonte'], ROOT / f'curso/narracoes/{lesson}-roteiro.json', ROOT / f'curso/narracoes/{lesson}.json')


def prepare(lesson='aula01'):
    source, script, _ = paths(lesson)
    spec = select_lesson(read_markdown(source, lesson), lesson)
    for block in spec['blocks']:
        block['spoken'] = spoken(block['text'], lesson)
    spec['glossary'] = glossary_for(lesson)
    script.parent.mkdir(parents=True, exist_ok=True)
    script.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Roteiro: {len(spec["blocks"])} trechos, {sum(len(b["spoken"]) for b in spec["blocks"])} caracteres', flush=True)
    return spec


def chunks(text, limit=320):
    """Blocos explícitos evitam truncamento do G2P português em textos longos."""
    result, current = [], ''
    for sentence in re.split(r'(?<=[.!?;:])\s+', text):
        pieces = [sentence]
        if len(sentence) > limit:
            pieces, partial = [], ''
            for word in sentence.split():
                if partial and len(partial) + len(word) + 1 > limit:
                    pieces.append(partial); partial = ''
                partial = (partial + ' ' + word).strip()
            if partial:
                pieces.append(partial)
        for piece in pieces:
            if current and len(current) + len(piece) + 1 > limit:
                result.append(current); current = ''
            current = (current + ' ' + piece).strip()
    if current:
        result.append(current)
    assert ' '.join(result) == re.sub(r'\s+', ' ', text).strip()
    return result


def generate(output, voice, samples=False, lesson='aula01'):
    output.mkdir(parents=True, exist_ok=True)
    os.environ['HF_HOME'] = str(output / 'modelos')
    os.environ['HF_HUB_DISABLE_IMPLICIT_TOKEN'] = '1'
    os.environ['HF_HUB_DISABLE_XET'] = '1'
    os.environ['TOKENIZERS_PARALLELISM'] = 'false'
    import numpy as np
    import soundfile as sf
    import torch
    import espeakng_loader
    from phonemizer.backend.espeak.wrapper import EspeakWrapper
    EspeakWrapper.set_library(espeakng_loader.get_library_path())
    if hasattr(EspeakWrapper, 'set_data_path'):
        EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
    os.environ['ESPEAK_DATA_PATH'] = espeakng_loader.get_data_path()
    from kokoro import KPipeline
    import imageio_ffmpeg

    torch.set_num_threads(4)
    torch.manual_seed(1)
    pipeline = KPipeline(lang_code='p', repo_id='hexgrad/Kokoro-82M', device='cpu')
    model_revision = (output / 'modelos/hub/models--hexgrad--Kokoro-82M/refs/main').read_text().strip()
    rate = 24000

    def render(text, selected_voice):
        audio = []
        for piece in chunks(text):
            phonemes, _ = pipeline.g2p(piece)
            assert phonemes and len(phonemes) <= 510, 'Trecho excede o limite do modelo; reduza o tamanho'
            yielded = list(pipeline(piece, voice=selected_voice, speed=0.97, split_pattern=None))
            assert yielded and all(item.audio is not None for item in yielded), 'Trecho sem áudio'
            assert ' '.join(item.graphemes.strip() for item in yielded) == piece.strip(), 'Cobertura incompleta do texto'
            for item in yielded:
                # O Kokoro retorna o texto recebido; qualquer perda de cobertura interrompe a geração.
                audio.append(item.audio.numpy() if hasattr(item.audio, 'numpy') else item.audio)
            audio.append(np.zeros(round(rate * .12), dtype=np.float32))
        return np.concatenate(audio).astype(np.float32)

    def mp3(wav, target):
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-hide_banner', '-loglevel', 'error', '-i', str(wav), '-codec:a', 'libmp3lame', '-b:a', '96k', '-write_xing', '1', str(target)], check=True)

    if samples:
        text = spoken('Apache Airflow é uma plataforma para coordenar workflows. Nesta aula, você vai entender as dependências de um pipeline de dados e o papel de cada tarefa. O processamento pode acontecer no BigQuery, enquanto o Airflow acompanha a execução. Há uma tabela nesta seção. Consulte-a na página.')
        for selected_voice, name in VOICES.items():
            started = time.monotonic()
            audio = render(text, selected_voice)
            path = output / f'amostra-{lesson}-{name.lower()}.wav'
            sf.write(path, audio, rate, subtype='PCM_16')
            mp3(path, path.with_suffix('.mp3'))
            print(f'Amostra {name}: {len(audio)/rate:.1f}s; geração {time.monotonic()-started:.1f}s; {path}', flush=True)
        return

    source, script, manifest = paths(lesson)
    spec = json.loads(script.read_text(encoding='utf-8'))
    current = select_lesson(read_markdown(source, lesson), lesson)
    assert current['source_sha256'] == spec['source_sha256'], 'Roteiro desatualizado'
    folder = output / lesson
    cache = folder / 'trechos'
    cache.mkdir(parents=True, exist_ok=True)
    assembled, cursor = [], 0
    started = time.monotonic()
    for index, block in enumerate(spec['blocks'], 1):
        key = hashlib.sha256((voice + '|0.97|kokoro-0.9.4|' + block['spoken']).encode()).hexdigest()[:20]
        path = cache / (key + '.wav')
        if path.exists():
            audio, file_rate = sf.read(path, dtype='float32')
            assert file_rate == rate
        else:
            audio = render(block['spoken'], voice)
            assert np.isfinite(audio).all() and np.max(np.abs(audio)) > 0.001
            sf.write(path, audio, rate, subtype='PCM_16')
        pause = np.zeros(round(rate * (.42 if block['tag'].startswith('h') else .22)), dtype=np.float32)
        block['start'] = round(cursor / rate, 4)
        assembled.extend((audio, pause))
        cursor += len(audio) + len(pause)
        block['end'] = round(cursor / rate, 4)
        print(f'{index}/{len(spec["blocks"])} {block["id"]} {block["end"]:.1f}s [{time.monotonic()-started:.0f}s]', flush=True)
    wav = folder / f'{lesson}-narracao-{voice}.wav'
    sf.write(wav, np.concatenate(assembled), rate, subtype='PCM_16')
    temporary = folder / f'{lesson}-narracao-{voice}.mp3'
    mp3(wav, temporary)
    audio_hash = hashlib.sha256(temporary.read_bytes()).hexdigest()
    filename = f'{lesson}-narracao-{voice.replace("_", "-")}-{audio_hash[:12]}.mp3'
    target = folder / filename
    temporary.replace(target)
    spec.update({
        'audio_url': 'https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/narracoes/' + filename,
        'audio_file': filename, 'audio_sha256': audio_hash, 'duration': round(cursor / rate, 4),
        'sample_rate': rate, 'voice': voice, 'voice_label': VOICES[voice],
        'model': 'hexgrad/Kokoro-82M', 'model_revision': model_revision, 'engine': 'kokoro-0.9.4', 'revision': audio_hash[:16],
    })
    manifest.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Concluído: {target}; {spec["duration"]:.1f}s; tempo de geração {time.monotonic()-started:.1f}s', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'samples', 'generate'))
    parser.add_argument('--voice', choices=VOICES, default='pf_dora')
    parser.add_argument('--aula', choices=SECTIONS, default='aula01')
    parser.add_argument('--output', type=Path, default=ROOT.parents[2] / 'materiais-narracao-airflow')
    args = parser.parse_args()
    if args.action == 'prepare':
        prepare(args.aula)
    else:
        generate(args.output, args.voice, args.action == 'samples', args.aula)
