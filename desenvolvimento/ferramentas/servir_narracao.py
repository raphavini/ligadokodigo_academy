"""Preview local da narração, sem modificar as URLs das páginas publicadas."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]


class Preview(SimpleHTTPRequestHandler):
    def do_GET(self):
        route = self.path.split('?', 1)[0]
        if route == f'/cursos/airflow-academy/aulas/{self.server.lesson}.html':
            content = (ROOT / route.lstrip('/')).read_text(encoding='utf-8')
            content = content.replace(self.server.audio_url, '/__narracao.mp3').encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        elif route == '/__narracao.mp3':
            path = self.server.audio_file
            size = path.stat().st_size
            first, last = 0, size - 1
            requested = self.headers.get('Range')
            if requested:
                match = re.fullmatch(r'bytes=(\d+)-(\d*)', requested)
                if not match or int(match[1]) >= size:
                    self.send_response(416)
                    self.send_header('Content-Range', f'bytes */{size}')
                    self.end_headers()
                    return
                first = int(match[1])
                last = min(size - 1, int(match[2]) if match[2] else size - 1)
                if last < first:
                    self.send_error(416)
                    return
            self.send_response(206 if requested else 200)
            self.send_header('Content-Type', 'audio/mpeg')
            self.send_header('Accept-Ranges', 'bytes')
            self.send_header('Content-Length', str(last - first + 1))
            if requested:
                self.send_header('Content-Range', f'bytes {first}-{last}/{size}')
            self.end_headers()
            try:
                with path.open('rb') as stream:
                    stream.seek(first)
                    remaining = last - first + 1
                    while remaining:
                        chunk = stream.read(min(65536, remaining))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        remaining -= len(chunk)
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                pass  # O navegador encerra downloads ao mudar o ponto de reprodução.
        else:
            super().do_GET()


def server(port=8765, audio=None, lesson='aula01'):
    if lesson not in ('aula01', 'aula02', 'aula03', 'aula04', 'aula05', 'aula06', 'aula07', 'aula08'):
        raise ValueError('Aula sem narração')
    spec = json.loads((ROOT / f'desenvolvimento/airflow-academy/curso/narracoes/{lesson}.json').read_text(encoding='utf-8'))
    audio = audio or ROOT.parent / 'materiais-narracao-airflow' / lesson / spec['audio_file']
    if not audio.is_file():
        raise FileNotFoundError(audio)
    httpd = ThreadingHTTPServer(('127.0.0.1', port), partial(Preview, directory=str(ROOT)))
    httpd.audio_url, httpd.audio_file = spec['audio_url'], audio
    httpd.lesson = lesson
    return httpd


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--porta', type=int, default=8765)
    parser.add_argument('--audio', type=Path)
    parser.add_argument('--aula', choices=('aula01', 'aula02', 'aula03', 'aula04', 'aula05', 'aula06', 'aula07', 'aula08'), default='aula01')
    args = parser.parse_args()
    print(f'Preview: http://127.0.0.1:{args.porta}/cursos/airflow-academy/aulas/{args.aula}.html', flush=True)
    server(args.porta, args.audio, args.aula).serve_forever()
