import io, os
from flask import Flask, request, Response
import flyers_nube as fn

app = Flask(__name__)

class FakeHandler(fn.H):
    def __init__(self, method, path, headers, body):
        self.command = method
        self.path = path
        self.headers = headers
        self.rfile = io.BytesIO(body)
        self.wfile = io.BytesIO()
        self.status_code = 200
        self.resp_headers = []
    def send_response(self, code, message=None):
        self.status_code = code
    def send_header(self, keyword, value):
        self.resp_headers.append((keyword, value))
    def end_headers(self):
        pass

@app.route('/', defaults={'path': ''}, methods=['GET', 'POST'])
@app.route('/<path:path>', methods=['GET', 'POST'])
def proxy(path):
    full_path = '/' + path
    if request.query_string:
        full_path += '?' + request.query_string.decode('utf-8', 'ignore')
    h = FakeHandler(request.method, full_path, request.headers, request.get_data())
    if request.method == 'POST':
        h.do_POST()
    else:
        h.do_GET()
    return Response(h.wfile.getvalue(), status=h.status_code, headers=dict(h.resp_headers))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8765)))
