import http.client
import socket
import ssl
import time
from urllib.parse import urlsplit


def probe(target, timeout=5):
    url = urlsplit(target if '://' in target else 'https://' + target)
    if url.scheme not in ('http', 'https') or not url.hostname or url.username or url.password:
        raise ValueError('Expected an HTTP(S) URL without credentials')
    port = url.port or (443 if url.scheme == 'https' else 80)
    host = url.hostname
    result = dict(target=target, host=host, port=port, addresses=[], dns_ms=None,
                  tcp_ms=None, tls_ms=None, http_status=None, error=None)
    phase = 'dns'
    try:
        start = time.monotonic()
        result['addresses'] = sorted({row[4][0] for row in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)})
        result['dns_ms'] = round((time.monotonic() - start) * 1000, 1)
        phase = 'tcp'
        start = time.monotonic()
        with socket.create_connection((host, port), timeout=timeout):
            result['tcp_ms'] = round((time.monotonic() - start) * 1000, 1)
        if url.scheme == 'https':
            phase = 'tls'
            start = time.monotonic()
            with socket.create_connection((host, port), timeout=timeout) as raw:
                with ssl.create_default_context().wrap_socket(raw, server_hostname=host) as tls:
                    result['tls_version'] = tls.version()
            result['tls_ms'] = round((time.monotonic() - start) * 1000, 1)
        phase = 'http'
        cls = http.client.HTTPSConnection if url.scheme == 'https' else http.client.HTTPConnection
        conn = cls(host, port, timeout=timeout)
        try:
            path = (url.path or '/') + ('?' + url.query if url.query else '')
            conn.request('HEAD', path, headers={'User-Agent': 'NetPulse/0.1'})
            result['http_status'] = conn.getresponse().status
        finally:
            conn.close()
    except (OSError, http.client.HTTPException, ValueError) as exc:
        result['error'] = phase + ': ' + str(exc)
    return result
