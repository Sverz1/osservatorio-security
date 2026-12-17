#!/usr/bin/env python3
"""Server statico minimo per Osservatorio Security.

Uso:
    python3 scripts/serve.py [porta] [host]
    PORT=8080 python3 scripts/serve.py
"""
import os, sys, http.server, functools, socketserver

def main():
    port = int(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("PORT", "4173"))
    host = sys.argv[2] if len(sys.argv) > 2 else os.environ.get("HOST", "0.0.0.0")
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=root)
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer((host, port), handler) as httpd:
        print(f"Osservatorio Security in ascolto su http://localhost:{port}/ (root: {root})")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nChiuso.")

if __name__ == "__main__":
    main()
