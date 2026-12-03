"""Read-only mod.io client and local filters. All dates use JST, as in the prototype."""
import csv
import json
import re
import time
import unicodedata
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

JST = timezone(timedelta(hours=9))
GAMES = {"Anno 1800": "anno-1800", "Anno 117: Pax Romana": "anno-117-pax-romana"}


class Problem(Exception):
    """Contains only a translation key or numeric HTTP status."""


class Cancelled(Exception):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class PlainHTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

    def handle_starttag(self, tag, attrs):
        if tag in ('br', 'p', 'div', 'li'):
            self.parts.append('\n')

    def handle_endtag(self, tag):
        if tag in ('p', 'div', 'li'):
            self.parts.append('\n')


def plain(value):
    parser = PlainHTML()
    parser.feed(value or '')
    parser.close()
    return ''.join(parser.parts).strip()


def thanks_only(s):
    s = unicodedata.normalize('NFKC', s).casefold()
    s = re.sub(r'[\W_]+', ' ', s).strip()
    return s in {'danke', 'danke dir', 'vielen dank', 'dankeschön', 'danke schön',
                 'herzlichen dank', 'danke sehr', 'thanks', 'thank you', 'thanks a lot',
                 'many thanks', 'thank you very much', 'thx', 'ty', 'merci',
                 'ありがとう', 'ありがとうございます'}


def period(start, end):
    try:
        a, b = (date.fromisoformat(s) for s in (start, end))
        if a > b or (a.isoformat(), b.isoformat()) != (start, end):
            raise ValueError
        midnight = datetime.min.time()
        return (int(datetime.combine(a, midnight, JST).timestamp()),
                int(datetime.combine(b, midnight, JST).timestamp()) + 86399)
    except (ValueError, OverflowError, OSError):
        raise Problem('dates') from None


def preset(days):
    end = datetime.now(JST).date()
    return (end - timedelta(days=days - 1)).isoformat(), end.isoformat()


def base_url(raw):
    match = re.fullmatch(r'https://([ug]-[0-9]+\.modapi\.io)(?:/v1)?/?', raw.strip())
    if not match:
        raise Problem('path')
    return 'https://' + match[1] + '/v1'


class API:
    def __init__(self, base, key, stop):
        self.base = base_url(base)
        self.key = key.strip()
        if not self.key:
            raise Problem('key')
        self.stop = stop
        self.opener = build_opener(NoRedirect())
        self.last = 0

    def wait(self, delay):
        if self.stop.wait(delay):
            raise Cancelled

    def get(self, path, params):
        query = urlencode(dict(params, api_key=self.key))
        req = Request(self.base + path + '?' + query, headers={
            'Accept': 'application/json', 'User-Agent': 'AnnoModCommentExplorer/0.1'})
        for attempt in range(4):
            self.wait(max(0, .35 - (time.monotonic() - self.last)))
            self.last = time.monotonic()
            try:
                with self.opener.open(req, timeout=25) as response:
                    return json.load(response)
            except HTTPError as exc:
                code = exc.code
                retry = exc.headers.get('Retry-After', '')
                exc.close()
                if code not in (429, 500, 502, 503, 504) or attempt == 3:
                    raise Problem(code) from None
                delay = int(retry) if retry.isascii() and retry.isdecimal() else 2 ** (attempt + 1)
                if delay > 120:
                    raise Problem('wait') from None
                self.wait(max(1, delay))
            except (URLError, TimeoutError, OSError, ValueError):
                if attempt >= 2:
                    raise Problem('network') from None
                self.wait(2 ** attempt)

    def pages(self, path, params):
        offset = 0
        seen = set()
        while True:
            result = self.get(path, dict(params, _limit=100, _offset=offset, _sort='id'))
            items = result.get('data') if isinstance(result, dict) else None
            if not isinstance(items, list):
                raise Problem('format')
            if not items:
                return
            ids = tuple(item['id'] for item in items)
            if ids in seen:
                raise Problem('format')
            seen.add(ids)
            yield from items
            offset += len(items)
            if offset >= result['result_total']:
                return


def catalog(api, slug, author):
    if slug not in GAMES.values() or not author.strip():
        raise Problem('author')
    gid = next((int(g['id']) for g in api.pages('/games', {'name_id': slug})
                if g['name_id'] == slug), None)
    if not gid:
        raise Problem('game_error')
    author = author.strip()
    field = 'submitted_by' if author.isdecimal() else 'submitted_by_display_name'
    mods = []
    for mod in api.pages(f'/games/{gid}/mods', {field: author}):
        owner = mod['submitted_by']
        if any(str(owner.get(k) or '').casefold() == author.casefold()
               for k in ('id', 'name_id', 'username', 'display_name_portal')):
            mods.append(mod)
    return gid, sorted(mods, key=lambda m: m['name'].casefold())


def get_rows(api, slug, gid, mod, bounds):
    first, last = bounds
    mid = int(mod['id'])
    items = api.pages(f'/games/{gid}/mods/{mid}/comments',
                      {'date_added-min': first, 'date_added-max': last})
    comments = {int(c['id']): c for c in items if first <= c['date_added'] <= last}
    bodies = {cid: plain(c.get('content')) for cid, c in comments.items()}
    name_id = mod.get('name_id') or ''
    url = (f'https://mod.io/g/{slug}/m/{name_id}' if re.fullmatch(r'[\w-]+', name_id)
           else f'https://mod.io/search/mods/{mid}')
    for cid, c in comments.items():
        user = c.get('user') or {}
        parent = c.get('reply_id') or ''
        owner = bool(user.get('id') and user['id'] == mod['submitted_by']['id'])
        stamp = datetime.fromtimestamp(c['date_added'], JST).strftime('%Y-%m-%d %H:%M:%S')
        yield (stamp, mod['name'], user.get('username') or user.get('name_id') or '—',
               owner, bodies[cid], parent, bodies.get(parent, ''), cid, mid,
               '' if isinstance(api, Demo) else f'{url}#{cid}')


def visible(row, keyword, hide_thanks, include_replies):
    return (not (hide_thanks and thanks_only(row[4]))
            and not (row[3] and row[5] and not include_replies)
            and keyword.strip().casefold() in ' '.join((row[1], row[2], row[4])).casefold())


def excel_safe(value):
    s = str(value)
    if s.lstrip().startswith(('=', '+', '-', '@', '＝', '＋', '－', '＠')) or s.startswith(('\t', '\r', '\n')):
        return "'" + s
    return s


def save_csv(path, headers, rows):
    with open(path, 'w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(headers)
        for row in rows:
            fields = list(row)
            fields[3] = '★' if fields[3] else ''
            writer.writerow(map(excel_safe, fields))


class Demo:
    """Invented records served through the same search path, entirely offline."""
    author = 'Demo Studio'
    owner = {'id': 1, 'username': author}
    titles = {'anno-1800': ('Demo Glasshouse', 'Demo Tram'),
              'anno-117-pax-romana': ('Demo Atrium', 'Demo Mosaic')}

    def pages(self, path, params):
        if path == '/games':
            return [{'id': i, 'name_id': slug} for i, slug in enumerate(self.titles, 1)]
        parts = path.split('/')
        titles = list(self.titles.values())[int(parts[2]) - 1]
        if len(parts) == 4:
            return [{'id': i, 'name': t, 'submitted_by': self.owner}
                    for i, t in enumerate(titles, 1)]
        ts = period(*preset(1))[0]
        samples = [('Danke!', 0), ('Does the entrance face the road?', 0),
                   ('はい、入口は道路側です。', 2), ('Der Eingang ist jetzt markiert.', 0)]
        return [{'id': i, 'date_added': ts + i - 1, 'reply_id': parent, 'content': body,
                 'user': self.owner if i >= 3 else {'id': 2, 'username': 'Demo Visitor'}}
                for i, (body, parent) in enumerate(samples, 1)]
