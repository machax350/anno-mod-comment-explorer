"""Run with py -m unittest -v. GUI tests require a desktop."""
import codecs
import csv
import io
import json
import tempfile
import threading
import time
import unittest
from email.message import Message
from pathlib import Path
from unittest.mock import Mock, patch
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit

from comment_explorer import App, tk
from explorer import (API, Cancelled, Demo, GAMES, NoRedirect, Problem, base_url, catalog,
                      excel_safe, get_rows, period, plain, preset, save_csv, thanks_only, visible)
from language import COLUMNS, LANGUAGES, TEXT


class CoreTests(unittest.TestCase):
    def test_games(self):
        api = Demo()
        for title, slug in GAMES.items():
            with self.subTest(game=title):
                gid, mods = catalog(api, slug, Demo.author.lower())
                self.assertEqual(len(mods), 2)
                output = [row for m in mods for row in get_rows(api, slug, gid, m, period(*preset(7)))]
                self.assertEqual(len(output), 8)
                reply = output[2]
                self.assertEqual(reply[6], output[1][4])
                self.assertTrue(reply[3])
                self.assertFalse(reply[9])
                self.assertFalse(visible(reply, '', False, False))
                self.assertTrue(visible(output[3], '', False, False))
                self.assertTrue(visible(output[1], 'ROAD', True, False))
                self.assertFalse(visible(output[0], '', True, True))

    def test_scope(self):
        api = Mock()
        api.pages.side_effect = [[{'name_id': 'anno-1800', 'id': 99}],
                                 [{'id': 8, 'name_id': 'sample', 'name': 'Sample', 'submitted_by': Demo.owner}],
                                 [{'id': 21, 'date_added': 100, 'content': 'example'},
                                  {'id': 22, 'date_added': 99, 'content': 'outside'}]]
        gid, mods = catalog(api, 'anno-1800', '1')
        rows = list(get_rows(api, 'anno-1800', gid, mods[0], (100, 102)))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][9], 'https://mod.io/g/anno-1800/m/sample#21')
        self.assertEqual(api.pages.call_args_list[1].args, ('/games/99/mods', {'submitted_by': '1'}))
        self.assertEqual(api.pages.call_args.args, ('/games/99/mods/8/comments',
                                                    {'date_added-min': 100, 'date_added-max': 102}))
        with self.assertRaises(Problem):
            catalog(api, 'other-game', '1')

    def test_period(self):
        a, b = period('2001-01-01', '2001-01-01')
        self.assertEqual(b-a, 86399)
        for n in (7, 30, 90):
            a, b = period(*preset(n))
            self.assertEqual(b-a+1, n*86400)
        for inputs in [('invalid', ''), ('2001-02-03', '2001-01-01')]:
            with self.assertRaises(Problem):
                period(*inputs)

    def test_text(self):
        self.assertEqual(plain('<p>甲 &amp; 乙<br>ä</p>'), '甲 & 乙\nä')
        for s in ['Danke!', 'Thank you :)', 'ありがとうございます！']:
            self.assertTrue(thanks_only(s))
        for s in ['Thanks, but the door is broken.', 'Danke für den Hinweis zur Tür']:
            self.assertFalse(thanks_only(s))

    def test_destination(self):
        self.assertEqual(base_url('https://u-123.modapi.io/v1/'), 'https://u-123.modapi.io/v1')
        for url in ['http://u-1.modapi.io', 'https://u-1.modapi.io@other.test',
                    'https://u-1.modapi.io.test', 'https://u-1.modapi.io:443',
                    'https://x.modapi.io', 'https://u-1.modapi.io/v1?k=1']:
            with self.assertRaises(Problem):
                base_url(url)
        self.assertIsNone(NoRedirect().redirect_request(None, None, 302, '', {}, 'https://other.test'))

    def test_get_and_errors(self):
        api = API('https://u-1.modapi.io', 'dummy-test', threading.Event())
        api.opener = Mock()
        api.opener.open.return_value = io.BytesIO(b'{"data":[]}')
        self.assertEqual(api.get('/games', {})['data'], [])
        req = api.opener.open.call_args.args[0]
        self.assertEqual(req.get_method(), 'GET')
        self.assertEqual(parse_qs(urlsplit(req.full_url).query)['api_key'], ['dummy-test'])
        for code in (302, 401, 429):
            headers = Message()
            headers['Retry-After'] = '121'
            api.opener.open.side_effect = HTTPError(req.full_url, code, '', headers, None)
            with patch.object(api, 'wait'), self.assertRaises(Problem) as caught:
                api.get('/games', {})
            self.assertNotIn('dummy-test', str(caught.exception))
            self.assertEqual(caught.exception.args[0], 'wait' if code == 429 else code)

    def test_paging_cancel(self):
        stop = threading.Event()
        api = API('https://g-123.modapi.io/v1', 'dummy', stop)
        stop.set()
        with self.assertRaises(Cancelled):
            api.get('/games', {})
        api.get = lambda _, p: {'data': [{'id': i} for i in range(p['_offset'], min(p['_offset']+100, 205))],
                                'result_total': 205}
        self.assertEqual(len(list(api.pages('/games', {}))), 205)
        api.get = lambda *_: {'data': [{'id': 1}], 'result_total': 3}
        with self.assertRaises(Problem):
            list(api.pages('/games', {}))

    def test_csv(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / 'test.csv'
            save_csv(p, COLUMNS, [('date', '=1+1', 'demo', True, '日本語,\nä', '', '', 1, 2, '')])
            self.assertTrue(p.read_bytes().startswith(codecs.BOM_UTF8))
            with p.open(encoding='utf-8-sig', newline='') as stream:
                header, row = list(csv.reader(stream))
            self.assertEqual(len(header), 10)
            self.assertEqual(row[1:5], ["'=1+1", 'demo', '★', '日本語,\nä'])
            self.assertEqual(excel_safe('  @x'), "'  @x")


class DesktopTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(str(exc))
        self.app = App(self.root)
        self.addCleanup(self.app.close)

    def drain(self):
        deadline = time.monotonic() + 4
        while self.app.busy and time.monotonic() < deadline:
            self.root.update()
            time.sleep(.01)
        self.assertFalse(self.app.busy)

    def test_api_workflow_with_fixture_transport(self):
        # Use the real UI, API client and CSV dialog callback. Only HTTP and
        # the filename chooser are substituted; the credential is invented.
        app = self.app
        fixture = Demo()
        calls = []

        def respond(req, timeout):
            target = urlsplit(req.full_url)
            self.assertEqual(target.hostname, 'u-123.modapi.io')
            self.assertEqual(req.get_method(), 'GET')
            path = target.path.removeprefix('/v1')
            params = {k: v[0] for k, v in parse_qs(target.query).items()}
            self.assertEqual(params.pop('api_key'), 'fixture')
            calls.append(path)
            items = fixture.pages(path, params)
            if path == '/games':
                items = [g for g in items if g['name_id'] == params['name_id']]
            elif path.endswith('/mods'):
                self.assertEqual(params['submitted_by_display_name'], Demo.author)
                for mod in items:
                    mod['name_id'] = 'fictional-' + str(mod['id'])
            return io.BytesIO(json.dumps({'data': items, 'result_total': len(items)}).encode())

        transport = Mock()
        transport.open.side_effect = respond
        with patch('explorer.build_opener', return_value=transport), tempfile.TemporaryDirectory() as folder:
            app.base.set('https://u-123.modapi.io/v1')
            app.key.set('fixture')
            app.author.set(Demo.author)
            for gid, (title, slug) in enumerate(GAMES.items(), 1):
                app.game.set(title)
                app.list_button.invoke()
                self.drain()
                self.assertEqual(len(app.mods), 2)
                app.mod_box.current(1)
                mod_id = app.mods[0]['id']
                calls.clear()
                app.search_button.invoke()
                self.drain()
                self.assertEqual(calls, [f'/games/{gid}/mods/{mod_id}/comments'])
                self.assertEqual(len(app.shown), 3)
                self.assertTrue(all(row[9].startswith(f'https://mod.io/g/{slug}/m/') for row in app.shown))
                out = Path(folder) / 'out.csv'
                with patch('comment_explorer.filedialog.asksaveasfilename', return_value=str(out)):
                    app.export_button.invoke()
                with out.open(encoding='utf-8-sig', newline='') as stream:
                    records = list(csv.reader(stream))
                self.assertEqual(len(records), 4)
                self.assertEqual(records[1][-1], app.shown[0][9])
                self.assertNotIn('fixture', out.read_text(encoding='utf-8-sig'))

    def test_demo_workflow(self):
        app = self.app
        with patch('comment_explorer.API', side_effect=AssertionError('offline')), patch('webbrowser.open') as browser:
            app.demo.set(True)
            app.mode()
            for title in GAMES:
                app.game.set(title)
                app.list_button.invoke()
                self.drain()
                self.assertEqual(len(app.mods), 2)
                app.search_button.invoke()
                self.drain()
                self.assertEqual((len(app.rows), len(app.shown)), (8, 6))
                app.mod_box.current(1)
                for lang in LANGUAGES:
                    app.lang.set(lang)
                    app.translate()
                    self.assertEqual(app.mod_box.current(), 1)
                    self.assertEqual(app.search_button['text'], TEXT['search'][LANGUAGES.index(lang)])
                app.search_button.invoke()
                self.drain()
                self.assertEqual(len(app.rows), 4)
                app.keyword.set('ROAD')
                self.assertEqual(len(app.shown), 1)
                app.tree.selection_set('0')
                app.detail()
                app.open_original()
                self.assertIn('road', app.text.get('1.0', 'end'))
                app.keyword.set('')
            browser.assert_not_called()
            app.demo.set(False)
            app.mode()
            self.assertFalse(app.rows)
            self.assertTrue(app.search_button.instate(['disabled']))


if __name__ == '__main__':
    unittest.main()
