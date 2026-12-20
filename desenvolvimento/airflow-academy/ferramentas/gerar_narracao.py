"""Prepara e gera localmente somente a narração piloto da aula 01 (Kokoro/CPU)."""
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
from narracao import select_aula01

ROOT = Path(__file__).resolve().parents[1]
SOURCE = 'curso/modulos/modulo-01/aula01.md'
SCRIPT = ROOT / 'curso/narracoes/aula01-roteiro.json'
MANIFEST = ROOT / 'curso/narracoes/aula01.json'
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


def spoken(text):
    text = re.sub(r'^\d+\.\s*', '', text)
    for original, pronunciation in sorted(GLOSSARY.items(), key=lambda item: -len(item[0])):
        text = re.sub(r'(?<!\w)' + re.escape(original) + r'(?!\w)', lambda _: pronunciation, text, flags=re.I)
    text = text.replace('→', ', depois, ').replace('—', '. ').replace('/', ' ou ')
    text = text.replace('_', ' ')
    text = re.sub(r'\b02h\b', 'duas horas', text)
    return re.sub(r'\s+', ' ', text).strip()


def prepare():
    spec = select_aula01(read_markdown(SOURCE, 'aula01'))
    for block in spec['blocks']:
        block['spoken'] = spoken(block['text'])
    spec['glossary'] = GLOSSARY
    SCRIPT.parent.mkdir(parents=True, exist_ok=True)
    SCRIPT.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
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


def generate(output, voice, samples=False):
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
            path = output / f'amostra-aula01-{name.lower()}.wav'
            sf.write(path, audio, rate, subtype='PCM_16')
            mp3(path, path.with_suffix('.mp3'))
            print(f'Amostra {name}: {len(audio)/rate:.1f}s; geração {time.monotonic()-started:.1f}s; {path}', flush=True)
        return

    spec = json.loads(SCRIPT.read_text(encoding='utf-8'))
    current = select_aula01(read_markdown(SOURCE, 'aula01'))
    assert current['source_sha256'] == spec['source_sha256'], 'Roteiro desatualizado'
    folder = output / 'aula01'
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
    wav = folder / f'aula01-narracao-{voice}.wav'
    sf.write(wav, np.concatenate(assembled), rate, subtype='PCM_16')
    temporary = folder / f'aula01-narracao-{voice}.mp3'
    mp3(wav, temporary)
    audio_hash = hashlib.sha256(temporary.read_bytes()).hexdigest()
    filename = f'aula01-narracao-{voice.replace("_", "-")}-{audio_hash[:12]}.mp3'
    target = folder / filename
    temporary.replace(target)
    spec.update({
        'audio_url': 'https://academy.ligadokodigo.com.br/cursos/airflow-academy/assets/narracoes/' + filename,
        'audio_file': filename, 'audio_sha256': audio_hash, 'duration': round(cursor / rate, 4),
        'sample_rate': rate, 'voice': voice, 'voice_label': VOICES[voice],
        'model': 'hexgrad/Kokoro-82M', 'model_revision': model_revision, 'engine': 'kokoro-0.9.4', 'revision': audio_hash[:16],
    })
    MANIFEST.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Concluído: {target}; {spec["duration"]:.1f}s; tempo de geração {time.monotonic()-started:.1f}s', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'samples', 'generate'))
    parser.add_argument('--voice', choices=VOICES, default='pf_dora')
    parser.add_argument('--output', type=Path, default=ROOT.parents[2] / 'materiais-narracao-airflow')
    args = parser.parse_args()
    if args.action == 'prepare':
        prepare()
    else:
        generate(args.output, args.voice, args.action == 'samples')
