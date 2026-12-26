"""Exercita o envio com SSH simulado, sem credenciais ou acesso à rede."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "desenvolvimento/ferramentas/publicar_hostgator.sh"
BASH = os.environ.get("BASH_EXECUTABLE") or shutil.which("bash")


@unittest.skipUnless(BASH, "Bash necessário para testar a publicação")
class PublicarHostgatorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.site = base / "site"
        self.remote = base / "remote"
        self.bin = base / "bin"
        self.site.mkdir()
        self.remote.mkdir()
        self.bin.mkdir()
        (self.site / "index.html").write_text("site atualizado", encoding="utf-8")
        (self.site / ".nojekyll").touch()
        (self.site / "assets").mkdir()
        (self.site / "cursos/databricks-academy/aulas").mkdir(parents=True)
        (self.site / "cursos/databricks-academy/aulas/aula01.html").write_text("aula", encoding="utf-8")
        self.log = base / "ssh-called"
        self.env = dict(os.environ)
        self.env.update({
            "PATH": str(self.bin) + os.pathsep + os.environ["PATH"],
            "DEPLOY_PATH": "/home2/usuario/academy.exemplo.com.br",
            "SSH_HOST": "host.exemplo.com.br",
            "SSH_USER": "usuario",
            "SSH_PORT": "2222",
            "SSH_PRIVATE_KEY": "chave simulada para teste",
            "SSH_PASSPHRASE": "",
            "SSH_KNOWN_HOSTS": "host simulado",
            "TEST_REMOTE_DIR": self.remote.as_posix(),
            "TEST_SSH_LOG": self.log.as_posix(),
            "TEST_BIN": ("/" + self.bin.drive[0].lower() + self.bin.as_posix()[2:]
                         if os.name == "nt" else self.bin.as_posix()),
        })
        self.command("ssh-agent", 'if [ "$1" = "-s" ]; then echo "SSH_AGENT_PID=999999; export SSH_AGENT_PID;"; fi\n')
        self.command("ssh-add", 'test -s "$1"\nif [ -n "${SSH_ASKPASS:-}" ]; then test "$("$SSH_ASKPASS")" = "$SSH_PASSPHRASE"; fi\n')
        self.command("ssh-keyscan", 'touch "$TEST_SSH_LOG.keyscan"\necho "host simulado"\n')
        self.command("ssh", 'printf "%s\\n" "$@" > "$TEST_SSH_LOG"\nexec tar -xf - -C "$TEST_REMOTE_DIR"\n')

    def command(self, name, body):
        p = self.bin / name
        p.write_bytes(("#!/bin/sh\nset -eu\n" + body).encode("utf-8"))
        p.chmod(0o700)

    def run_deploy(self):
        return subprocess.run(
            [BASH, "-c", 'export PATH="$TEST_BIN:$PATH"; source "$1" "$2"',
             "publicar-hostgator-test", SCRIPT.as_posix(), self.site.as_posix()],
            env=self.env, capture_output=True, text=True, encoding="utf-8", errors="replace",
        )

    def test_atualiza_paginas_e_preserva_midias_e_configuracoes_remotas(self):
        podcast = self.remote / "cursos/airflow-academy/assets/podcasts/audio.m4a"
        podcast.parent.mkdir(parents=True)
        podcast.write_bytes(b"audio hospedado separadamente")
        (self.remote / ".htaccess").write_bytes(b"configuracao da hospedagem")
        (self.remote / ".well-known").mkdir()
        (self.remote / ".well-known/token").write_bytes(b"verificacao de dominio")
        (self.remote / "index.html").write_text("versao antiga", encoding="utf-8")
        result = self.run_deploy()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.remote / "index.html").read_text(encoding="utf-8"), "site atualizado")
        self.assertEqual((self.remote / "cursos/databricks-academy/aulas/aula01.html").read_text(), "aula")
        self.assertTrue((self.remote / ".nojekyll").is_file())
        self.assertEqual(podcast.read_bytes(), b"audio hospedado separadamente")
        self.assertEqual((self.remote / ".htaccess").read_bytes(), b"configuracao da hospedagem")
        self.assertEqual((self.remote / ".well-known/token").read_bytes(), b"verificacao de dominio")
        args = self.log.read_text()
        self.assertIn("StrictHostKeyChecking=yes", args)
        self.assertIn(self.env["DEPLOY_PATH"], args)
        self.assertNotIn(self.env["SSH_PRIVATE_KEY"], args)

    def test_recusa_secrets_ausentes_antes_de_conectar(self):
        del self.env["SSH_PRIVATE_KEY"]
        result = self.run_deploy()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("SSH_PRIVATE_KEY", result.stderr)
        self.assertFalse(self.log.exists())

    def test_chave_com_senha_e_descoberta_da_chave_do_servidor(self):
        self.env["SSH_PASSPHRASE"] = "senha simulada"
        del self.env["SSH_KNOWN_HOSTS"]
        result = self.run_deploy()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(Path(str(self.log) + ".keyscan").exists())
        self.assertNotIn(self.env["SSH_PASSPHRASE"], result.stdout + result.stderr)

    def test_recusa_destinos_fora_da_pasta_do_site_e_comandos_injetados(self):
        for path in ("/", "/home2/usuario", "/home2/usuario/../outro", "/home2/usuario/site';id", "/home2/usuario/site/../../outro"):
            with self.subTest(path=path):
                self.env["DEPLOY_PATH"] = path
                result = self.run_deploy()
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(self.log.exists())

    def test_recusa_artefato_incompleto_ou_com_metadados_git(self):
        (self.site / ".git").mkdir()
        result = self.run_deploy()
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.log.exists())
        (self.site / ".git").rmdir()
        (self.site / "index.html").unlink()
        result = self.run_deploy()
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.log.exists())

    def test_falha_de_transporte_interrompe_a_publicacao(self):
        self.command("ssh", "exit 42\n")
        result = self.run_deploy()
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("concluída", result.stdout)
        self.assertFalse((self.remote / "index.html").exists())


if __name__ == "__main__":
    unittest.main()
