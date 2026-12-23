"""Read one page of public evidence. No login, account actions or automatic crawling."""

import argparse
import json
import re
import sys
import uuid
from datetime import datetime, timezone
from http.client import HTTPException
from http.cookiejar import CookieJar
from urllib.parse import quote, unquote, urlsplit
from urllib.request import HTTPCookieProcessor, Request, build_opener


PROJECTS = {'ponisha': 'https://ponisha.ir', 'karlancer': 'https://www.karlancer.com'}


def fetch(url, *, opener=None, headers=None, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    request = Request(url, data=data, headers=headers or {})
    with (opener or build_opener()).open(request, timeout=15) as response:
        body = response.read(8_000_001)
        if len(body) > 8_000_000:
            raise ValueError('صفحه بزرگ است؛ بخش مربوط را در مرورگر بخوان.')
        return body.decode('utf-8-sig')


def read_json(site, key, page, questions):
    if site == 'bazaar':
        if not re.fullmatch(r'[A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)+', key):
            raise ValueError('شناسه اپ را از لینک بازار بردار.')
        source = 'https://cafebazaar.ir/app/' + key
        endpoint = 'https://api.cafebazaar.ir/rest-v1/process/ReviewRequest'
        client = uuid.uuid4().hex
        payload = {
            'properties': {'clientVersion': 'web', 'language': 2, 'clientID': client, 'deviceID': client},
            'singleRequest': {'reviewRequest': {'packageName': key, 'start': (page-1)*20, 'end': page*20}},
        }
        raw = fetch(endpoint, payload=payload, headers={'Content-Type': 'application/json',
                    'Origin': 'https://cafebazaar.ir', 'Referer': source})
        items = json.loads(raw)['singleReply']['reviewReply']['reviews']
        rows = [dict(id=r['id'], text=r.get('comment'), date=r.get('date'), stars=r.get('rate'))
                for r in items if not r.get('fromDeveloper')]
        return source, None, rows

    if not re.fullmatch(r'[1-9][0-9]*', key):
        raise ValueError('شناسه عددی محصول لازم است.')
    if site == 'khanoumi':
        url = f'https://www.khanoumi.com/api/cml/v1/products/id/{key}/comments?page_number={page}&page_size=30'
        data = json.loads(fetch(url))['data']
        if data['pageNumber'] != page:
            raise ValueError('شماره صفحه خانومی با درخواست متفاوت است.')
        rows = [dict(id=r['id'], text=r.get('description'), date=r.get('createdAt'), buyer=r.get('isBuyer'))
                for r in data['items']]
        return url, data.get('totalCount'), rows

    source = f'https://www.digikala.com/product/dkp-{key}/'
    path = f'product/{key}/questions' if questions else f'rate-review/products/{key}'
    # Use a fresh, in-memory visit. Never load or persist a user's browser data.
    opener = build_opener(HTTPCookieProcessor(CookieJar()))
    fetch(source, opener=opener)
    headers = {'Accept': 'application/json', 'x-web-client': 'desktop', 'x-web-client-id': 'web',
               'Origin': 'https://www.digikala.com', 'Referer': source}
    raw = fetch(f'https://api.digikala.com/v1/{path}/?page={page}', opener=opener, headers=headers)
    data = json.loads(raw)['data']
    if data['pager']['current_page'] != page:
        raise ValueError('شماره صفحه دیجی‌کالا با درخواست متفاوت است.')
    items = data['questions' if questions else 'comments']
    rows = [dict(id=r['id'], text=r.get('text' if questions else 'body'), date=r.get('created_at'),
                 stars=r.get('rate'), buyer=r.get('is_buyer')) for r in items]
    return source, data['pager'].get('total_items'), rows


def project_source(site, key, page):
    base = PROJECTS[site]
    if '://' in key:
        url = urlsplit(key)
        path = unquote(url.path).rstrip('/')
        pattern = r'/project/[1-9][0-9]*/[^/]+' if site == 'ponisha' else r'/projects/[^/]+-[a-zA-Z0-9]+'
        if (page != 1 or f'{url.scheme}://{url.netloc}' != base or not re.fullmatch(pattern, path)
                or path.rsplit('/', 1)[-1] in ('.', '..')):
            raise ValueError('لینک اصلی پروژه را از همان سایت بده. صفحه‌بندی فقط برای جست‌وجو است.')
        return base + quote(path), True
    search = '/search/projects?query=' if site == 'ponisha' else '/search?q='
    return base + search + quote(key, safe='') + (f'&page={page}' if page > 1 else ''), False


def ponisha(doc, source, detail, page):
    state = json.loads(doc.css('script#__NEXT_DATA__::text').get())
    queries = state['props']['pageProps']['dehydratedState']['queries']
    for query in queries:
        key = query['queryKey']
        if detail and key[0] == 'project-detail':
            project = query['state']['data']
            if str(project['id']) != urlsplit(source).path.split('/')[2]:
                continue
            items, total = [project], None
        elif not detail and key[:2] == ['search', 'projects']:
            block = query['state']['data']
            pager = block['meta']['pagination']
            if pager['current_page'] != page:
                raise ValueError('شماره صفحه پونیشا با درخواست متفاوت است.')
            items, total = block['data'], pager.get('total_items')
        else:
            continue
        # Multiple anchors per project are common. Use a single public URL per ID.
        links = {href.split('/')[2]: PROJECTS['ponisha'] + href
                 for href in doc.css('a[href^="/project/"]::attr(href)').getall()}
        rows = []
        for item in items:
            stamp = item.get('approved_at') or item.get('created_at')
            date = datetime.fromtimestamp(stamp / 1000, timezone.utc).isoformat() if stamp else None
            rows.append(dict(id=str(item['id']), url=source if detail else links.get(str(item['id'])),
                             title=item['title'], text=item.get('description'), status=item.get('status'),
                             date=date, date_field=('approved_at' if item.get('approved_at') else 'created_at') if date else None,
                             amount_min=item.get('amount_min'), amount_max=item.get('amount_max')))
        return source, total, rows
    raise ValueError('اطلاعات همین پروژه یا فهرست پونیشا پیدا نشد.')


def karlancer(doc, source, detail, page):
    # A search card can show only the upper bound. Read the range from the same public page.
    state = json.loads(doc.css('script#ng-state::text').get())
    for entry in state.values():
        if not isinstance(entry, dict) or not isinstance(entry.get('b'), dict):
            continue
        data = entry['b'].get('data')
        if not isinstance(data, dict):
            continue
        if detail and data.get('url') == unquote(source.rsplit('/', 1)[-1]):
            items, total = [data], None
        elif not detail and isinstance(data.get('projects'), dict):
            block = data['projects']
            if block['current_page'] != page:
                raise ValueError('شماره صفحه کارلنسر با درخواست متفاوت است.')
            items, total = block['data'], block.get('total')
        else:
            continue
        rows = [dict(id=r['id'], url=PROJECTS['karlancer'] + '/projects/' + quote(r['url'], safe=''),
                     title=r['title'], text=r.get('description'), date=r.get('created_at'),
                     relative_time=r.get('past_time'), status=r.get('status'),
                     min_budget=r.get('min_budget'), max_budget=r.get('max_budget')) for r in items]
        return source, total, rows
    raise ValueError('اطلاعات همین پروژه یا فهرست کارلنسر پیدا نشد.')


def read_html(site, key, page):
    try:
        from scrapling.parser import Selector
    except ImportError as exc:
        raise ValueError('Scrapling در دسترس نیست. صفحه را با ابزار وب یا مرورگر بخوان.') from exc

    if site == 'myket':
        if not re.fullmatch(r'[A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)+', key):
            raise ValueError('شناسه اپ را از لینک مایکت بردار.')
        source = 'https://myket.ir/app/' + key
        doc = Selector(fetch(source))
        for raw in doc.css('script[type="application/ld+json"]::text').getall():
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                continue
            for app in data if isinstance(data, list) else [data]:
                if not isinstance(app, dict) or app.get('@type') != 'SoftwareApplication':
                    continue
                if app.get('url') and urlsplit(app['url']).path.rstrip('/') != '/app/' + key:
                    continue
                # ratingCount and AI-generated summaries are not individual reviews.
                rows = [dict(text=r.get('reviewBody'), date=r.get('datePublished'),
                             stars=(r.get('reviewRating') or {}).get('ratingValue')) for r in app['review']]
                return source, app.get('aggregateRating', {}).get('reviewCount'), rows
        raise ValueError('نظرهای مایکت در داده ساختاریافته پیدا نشد.')

    if site == 'basalam':
        if not re.fullmatch(r'[\w.-]+/[1-9][0-9]*', key) or key.split('/')[0] in ('.', '..'):
            raise ValueError('ورودی باسلام: شناسه غرفه/شناسه عددی کالا')
        vendor, product = key.split('/')
        source = f'https://basalam.com/{quote(vendor)}/product/{product}'
        doc = Selector(fetch(source))
        state = json.loads(doc.css('script#__NEXT_DATA__::text').get())
        for query in state['props']['pageProps']['dehydratedState']['queries']:
            data = query['state'].get('data')
            if not isinstance(data, dict) or str((data.get('core') or {}).get('id')) != product:
                continue
            block = data['review']
            rows = [dict(id=r['id'], text=r.get('description'), stars=r.get('star'), date=r.get('createdAt'))
                    for r in block['reviews'] if str(r.get('productId')) == product and not r.get('parentId')]
            return source, block.get('totalCount'), rows
        raise ValueError('داده همین محصول در صفحه باسلام پیدا نشد.')

    source, detail = project_source(site, key, page)
    doc = Selector(fetch(source))
    parse = ponisha if site == 'ponisha' else karlancer
    return parse(doc, source, detail, page)


def collect(site, key, page=1, questions=False):
    if not key.strip() or page < 1 or (questions and site != 'digikala'):
        raise ValueError('ورودی یا شماره صفحه نامعتبر است. پرسش‌ها ویژه دیجی‌کالا است.')
    if site in ('bazaar', 'digikala', 'khanoumi'):
        source, total, rows = read_json(site, key, page, questions)
    elif site in PROJECTS or (site in ('myket', 'basalam') and page == 1):
        source, total, rows = read_html(site, key, page)
    else:
        raise ValueError('برای این منبع فقط صفحه اول پشتیبانی می‌شود. ادامه را در مرورگر بخوان.')
    unique, texts = {}, 0
    for index, row in enumerate(rows):
        if isinstance(row['text'], str) and row['text'].strip():
            texts += 1
            # Identical short text alone is not a reliable duplicate key.
            identity = ('id', str(row['id'])) if row.get('id') is not None else ('position', index)
            unique.setdefault(identity, {k: v for k, v in row.items() if v is not None})
    if not unique and total != 0:
        raise ValueError('متن قابل بررسی دریافت نشد. پایان فهرست یا صفحه اصلی را بررسی کن.')
    kind = 'questions' if questions else 'reviews'
    if site in PROJECTS:
        kind = 'project_detail' if '://' in key else 'project_candidates'
    return dict(source=source, visited_at=datetime.now(timezone.utc).isoformat(), kind=kind,
                page=page, reported_total=total, texts_before_dedup=texts,
                extracted=len(unique), rows=list(unique.values()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site', choices=['bazaar', 'myket', 'basalam', 'khanoumi', 'digikala', 'karlancer', 'ponisha'])
    parser.add_argument('key', help='App package, vendor/ID, product ID, project search term or full project URL')
    parser.add_argument('--page', type=int, default=1)
    parser.add_argument('--questions', action='store_true')
    try:
        result = collect(**vars(parser.parse_args()))
    except (OSError, HTTPException, ValueError, TypeError, KeyError, IndexError, AttributeError, OverflowError) as exc:
        sys.exit(f'خواندن داده کامل نشد ({type(exc).__name__}: {exc}). منبع را در مرورگر بررسی کن.')
    print(json.dumps(result, ensure_ascii=False, indent=2))
