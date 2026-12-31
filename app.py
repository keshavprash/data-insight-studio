from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import csv, io, json, os, statistics

ROOT = Path(__file__).parent

def analyze(text):
    reader = csv.DictReader(io.StringIO(text))
    names = reader.fieldnames
    if not names or len(set(names)) != len(names) or any(not name for name in names):
        raise ValueError('CSV needs unique, nonempty headers')
    rows = list(reader)
    if not rows:
        raise ValueError('CSV is empty')
    if len(rows) > 100000 or any(None in row for row in rows):
        raise ValueError('CSV has too many rows or inconsistent columns')
    columns, stats = [], {}
    numeric_columns = []
    for name in names:
        values = [row[name] for row in rows]
        filled = [v for v in values if v not in ('', None)]
        numbers = []
        try:
            numbers = [float(v) for v in filled]
            if not all(abs(n) < float('inf') for n in numbers):
                raise ValueError()
            kind = 'number' if filled else 'text'
        except ValueError:
            kind = 'text'
        columns.append({'name': name, 'type': kind, 'missing': len(values) - len(filled), 'unique': len(set(filled))})
        if kind == 'number':
            numeric_columns.append(name)
            stats[name] = {'mean': round(statistics.mean(numbers), 3), 'min': min(numbers), 'max': max(numbers)}
    chart = {'labels': [], 'values': [], 'title': ''}
    if numeric_columns:
        name = numeric_columns[0]
        chart = {'labels': [str(i + 1) for i in range(min(len(rows), 20))], 'values': [float(row[name]) if row[name] else None for row in rows[:20]], 'title': name + ' (first 20 rows)'}
    return {'rows': len(rows), 'columns': columns, 'stats': stats, 'preview': rows[:10], 'chart': chart}

class Handler(BaseHTTPRequestHandler):
    def reply(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != '/':
            return self.reply(404, {'error': 'Not found'})
        body = (ROOT / 'index.html').read_bytes()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != '/api/analyze':
            return self.reply(404, {'error': 'Not found'})
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if size < 1 or size > 5 * 1024 * 1024:
                raise ValueError('CSV must be 1 byte to 5 MB')
            text = self.rfile.read(size).decode('utf-8-sig')
            return self.reply(200, analyze(text))
        except (ValueError, UnicodeDecodeError, csv.Error, TypeError) as error:
            return self.reply(400, {'error': str(error)})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', '5000'))
    print(f'http://localhost:{port}')
    ThreadingHTTPServer((os.environ.get('HOST', '127.0.0.1'), port), Handler).serve_forever()
