"""Abre um servidor HTTP local para o site já gerado, sem dependências externas."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--porta", type=int, default=8765)
    args = parser.parse_args()
    directory = Path(__file__).resolve().parents[1] / "dist"
    if not (directory / "index.html").exists():
        raise SystemExit("Gere o site com ferramentas/construir.py antes de iniciar.")
    server = ThreadingHTTPServer(("127.0.0.1", args.porta), partial(SimpleHTTPRequestHandler, directory=str(directory)))
    print(f"Airflow Academy: http://127.0.0.1:{args.porta}/\nCtrl+C para encerrar.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
