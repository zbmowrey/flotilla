# SPDX-License-Identifier: GPL-3.0-only
# Appended to the pinned scraper by scripts/litkeeper-parser.
from urllib.parse import parse_qs, urljoin, urlsplit

_ORIGIN = 'https://www.literotica.com'


def _link(anchor, story=False):
    if not anchor or not anchor.get('href'):
        return None
    parsed = urlsplit(urljoin(_ORIGIN, anchor['href']))
    if parsed.scheme != 'https' or parsed.hostname not in ('www.literotica.com', 'literotica.com'):
        return None
    if story and not re.fullmatch(r'/s/[A-Za-z0-9_-]+/?', parsed.path):
        return None
    return _ORIGIN + parsed.path


def _text(node):
    return node.get_text(strip=True) if node else None


def _cards(soup):
    results = {}
    for card in soup.select('article[class*="_card_"]'):
        title = card.select_one('a[class*="_title_link_"]')
        url = _link(title, story=True)
        if not url or url in results or not _text(title):
            continue
        author = card.select_one('a[class*="_author_link_"]')
        stats = {s['title'].lower(): s['data-value'].replace(',', '')
                 for s in card.select('span[title][data-value]')}
        date = card.select_one('time[datetime]')
        stamp = date['datetime'][:10] if date else ''
        results[url] = dict(
            url=url, title=_text(title), author_name=_text(author), author_url=_link(author),
            description=(_text(card.select_one('p[class*="_description_"]')) or '')[:200],
            score=stats.get('rating'), vote_count=stats.get('votes'), read_count=stats.get('views'),
            date_approve=re.sub(r'^(\d{4})-(\d{2})-(\d{2})$', r'\2/\3/\1', stamp) or None,
        )
    return list(results.values())


class CategoryScraper(LegacyCategoryScraper):
    def _parse_top_page(self, soup, parse_mode='rated'):
        return _cards(soup) or super()._parse_top_page(soup, parse_mode)

    def _parse_spa_stories(self, soup):
        return _cards(soup) or super()._parse_spa_stories(soup)

    def _parse_total_pages(self, soup):
        last = super()._parse_total_pages(soup)
        for a in soup.select('a[href*="page="]'):
            page = parse_qs(urlsplit(a['href']).query).get('page', [''])[0]
            if page.isdecimal() and len(page) <= 6:
                last = max(last, int(page))
        return last
