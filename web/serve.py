#!/usr/bin/env python3
"""Build and serve the reading site on loopback only; never serve repository files."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from build import ROOT, build

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8000)
    args=parser.parse_args()
    dest=ROOT/'web/dist'
    count=build(ROOT/'src',dest)
    handler=partial(SimpleHTTPRequestHandler,directory=str(dest))
    try:
        with ThreadingHTTPServer(('127.0.0.1',args.port),handler) as server:
            print(f'Built {count} chapters. Local preview: http://127.0.0.1:{args.port}',flush=True)
            print('Rebuild with python3 web/build.py after edits; refresh the browser. Ctrl-C stops the preview.',flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
