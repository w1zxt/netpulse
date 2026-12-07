import unittest
from http.server import HTTPServer, BaseHTTPRequestHandler
from threading import Thread
from netpulse.probe import probe


class Handler(BaseHTTPRequestHandler):
    def do_HEAD(self):
        self.send_response(204)
        self.end_headers()


class ProbeTests(unittest.TestCase):
    def test_local_http(self):
        server = HTTPServer(('127.0.0.1', 0), Handler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            result = probe(f'http://127.0.0.1:{server.server_port}')
            self.assertEqual(result['http_status'], 204)
            self.assertIsNone(result['error'])
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

    def test_invalid(self):
        with self.assertRaises(ValueError):
            probe('ftp://example.com')
