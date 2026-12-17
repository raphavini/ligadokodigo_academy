"""Servidor local opcional para as páginas prontas do repositório."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--porta", type=int, default=8766)
    args = parser.parse_args()
    site = Path(__file__).resolve().parents[2]
    if not (site / "index.html").is_file():
        raise SystemExit("index.html não encontrado na raiz do repositório.")
    server = ThreadingHTTPServer(("127.0.0.1", args.porta), partial(SimpleHTTPRequestHandler, directory=str(site)))
    print(f"Liga do Kódigo Academy: http://127.0.0.1:{args.porta}/\nCtrl+C para encerrar.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
