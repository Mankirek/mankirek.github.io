import threading,http.server,sys
class Q(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.webmanifest':'application/manifest+json','.bin':'application/octet-stream','.woff2':'font/woff2','.wasm':'application/wasm'}
    def log_message(s,*a):pass
    def __init__(s,*a,**k):super().__init__(*a,directory=ROOT,**k)
ROOT='/home/claude/manakir/www'
def serve(port=0):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',port),Q);threading.Thread(target=s.serve_forever,daemon=True).start();return s.server_port
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']
