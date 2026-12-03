"""Client links derived from the private installation state."""
import importlib.util
from pathlib import Path
import unittest
from urllib.parse import parse_qs, urlsplit

MODULE = Path(__file__).resolve().parents[1] / 'assets/lite/connections.py'
spec = importlib.util.spec_from_file_location('connections', MODULE)
connections = importlib.util.module_from_spec(spec)
spec.loader.exec_module(connections)


class Connections(unittest.TestCase):
    def test_links_match_selected_transports_and_saved_identity(self):
        client = 'a7d00195-6f9d-4c62-9a7d-f26a50620d47'
        reality = {'domain': 'r.example.org', 'public_key': 'public-key', 'short_id': 'a1b2'}
        xhttp = {'domain': 'x.example.org', 'path': '/hello world/'}
        for selected in ({'reality': reality}, {'xhttp': xhttp},
                         {'reality': reality, 'xhttp': xhttp}):
            state = {'client': {'uuid': client}, **selected}
            urls = connections.links(state)
            self.assertEqual(len(urls), len(selected))
            for url in urls:
                parsed = urlsplit(url)
                self.assertEqual((parsed.scheme, parsed.username, parsed.port), ('vless', client, 443))
                params = parse_qs(parsed.query)
                self.assertEqual(params['encryption'], ['none'])
                self.assertEqual(params['fp'], ['firefox'])
                self.assertEqual(params['sni'], [parsed.hostname])
                if parsed.hostname == reality['domain']:
                    self.assertEqual(params['type'], ['tcp'])
                    self.assertEqual(params['security'], ['reality'])
                    self.assertEqual(params['flow'], ['xtls-rprx-vision'])
                    self.assertEqual(params['pbk'], [reality['public_key']])
                    self.assertEqual(params['sid'], [reality['short_id']])
                else:
                    self.assertEqual(parsed.hostname, xhttp['domain'])
                    self.assertEqual(params['security'], ['tls'])
                    self.assertEqual(params['type'], ['xhttp'])
                    self.assertEqual(params['mode'], ['stream-one'])
                    self.assertEqual(params['alpn'], ['h2'])
                    self.assertEqual(params['path'], [xhttp['path']])
                    self.assertIn('%2Fhello+world%2F', parsed.query)
            self.assertEqual(urls, connections.links(state))
