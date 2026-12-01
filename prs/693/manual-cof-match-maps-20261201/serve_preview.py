from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import json
root=Path('/Users/adelmann/git/opalx-manual/_site');out=Path(__file__).resolve().parent
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)))
url=f'http://127.0.0.1:{server.server_port}'
(out/'server.json').write_text(json.dumps({'url':url,'directory':str(root)},indent=2)+'\n')
print(url+'/cof-match-maps-review.html',flush=True)
server.serve_forever()
