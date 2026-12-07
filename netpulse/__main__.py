import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from .probe import probe


def safe_probe(target, timeout):
    try:
        return probe(target, timeout)
    except ValueError as exc:
        return {'target': target, 'error': str(exc)}


def main():
    p = argparse.ArgumentParser(description='Diagnose endpoints you are authorized to test.')
    p.add_argument('targets', nargs='+')
    p.add_argument('--timeout', type=float, default=5)
    p.add_argument('--json', action='store_true')
    a = p.parse_args()
    if not 0 < a.timeout <= 60:
        p.error('timeout must be in (0, 60]')
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda target: safe_probe(target, a.timeout), a.targets))
    if a.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            print(r['target'], r.get('error') or 'HTTP ' + str(r.get('http_status')), 'TCP:', r.get('tcp_ms'), 'ms')
    return int(any(r.get('error') for r in results))


if __name__ == '__main__':
    raise SystemExit(main())
