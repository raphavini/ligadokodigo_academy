"""Valida comandos Bash e a preservação dos segredos durante a preparação do laboratório."""
import base64
import html
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / 'curso/modulos/modulo-01/aula05.md').read_text(encoding='utf-8')
COMMANDS = [html.unescape(item) for item in re.findall(r'<pre class="terminal-command"><code>(.*?)</code></pre>', SOURCE, re.S)]
BASH = shutil.which('bash') if sys.platform != 'win32' else next((str(p) for p in (Path('C:/Program Files/Git/bin/bash.exe'), Path('C:/Program Files (x86)/Git/bin/bash.exe')) if p.is_file()), None)


def run(command, folder):
    return subprocess.run([BASH, '-c', command], cwd=folder, check=True, capture_output=True, text=True)


class Aula05CommandsTests(unittest.TestCase):
    def test_comandos_em_uma_linha_e_sintaxe_bash(self):
        self.assertGreater(len(COMMANDS), 20)
        for command in COMMANDS:
            self.assertNotRegex(command, r'[\r\n]')
            self.assertFalse(command.rstrip().endswith(('\\', '`')))
            if BASH and not any(term in command for term in ('New-Item', 'Invoke-WebRequest', 'Select-String')):
                subprocess.run([BASH, '-n', '-c', command], check=True, capture_output=True)

    @unittest.skipUnless(BASH, 'Bash não instalado')
    def test_estrutura_preserva_arquivos_existentes(self):
        command = next(c for c in COMMANDS if c.startswith('mkdir -p ~/airflow-academy-lab/'))
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / 'lab'
            safe = command.replace('~/airflow-academy-lab', shlex.quote(target.as_posix()))
            run(safe, folder)
            for name in ('dags', 'logs', 'plugins', 'config'):
                self.assertTrue((target / name).is_dir())
            for name in ('.env', '.gitignore', 'docker-compose.yaml'):
                (target / name).write_text('preservar\n', encoding='utf-8')
            run(safe, folder)
            for name in ('.env', '.gitignore', 'docker-compose.yaml'):
                self.assertEqual((target / name).read_text(encoding='utf-8'), 'preservar\n')

    @unittest.skipUnless(BASH, 'Bash não instalado')
    def test_env_gera_chave_valida_e_preserva_ao_reexecutar(self):
        command = next(c for c in COMMANDS if c.startswith("if ! grep -q '^AIRFLOW_UID='"))
        command = command.replace('python3 -c', shlex.quote(Path(sys.executable).as_posix()) + ' -c')
        with tempfile.TemporaryDirectory() as folder:
            env = Path(folder) / '.env'
            env.write_text('OUTRA_VARIAVEL=preservar\nFERNET_KEY=\n', encoding='utf-8')
            run(command, folder)
            first = env.read_text(encoding='utf-8')
            values = dict(line.split('=', 1) for line in first.splitlines())
            self.assertEqual(values['OUTRA_VARIAVEL'], 'preservar')
            self.assertTrue(values['AIRFLOW_UID'].isdigit())
            self.assertEqual(len(base64.urlsafe_b64decode(values['FERNET_KEY'])), 32)
            self.assertEqual(first.count('FERNET_KEY='), 1)
            run(command, folder)
            self.assertEqual(env.read_text(encoding='utf-8'), first, 'Reexecutar não deve trocar a chave')


if __name__ == '__main__':
    unittest.main()
