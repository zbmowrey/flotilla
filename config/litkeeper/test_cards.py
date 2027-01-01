"""Run in the pinned image with the generated scraper mounted."""
from bs4 import BeautifulSoup
from app.services.category_scraper import CategoryScraper

card = """
<article class="_card_example">
  <a class="_title_link_1" href="/s/fixture?ref=x">Fixture</a>
  <a class="_author_link_1" href="/authors/test">Test</a>
  <time datetime="2026-09-01"></time>
  <span title="Views" data-value="1,234"></span>
</article>
"""
soup = BeautifulSoup(card * 2 + card.replace('/s/', 'https://invalid.example/s/') +
                     '<a href="?page=4">last</a>', 'html.parser')
parser = CategoryScraper()
for parse in (parser._parse_top_page, parser._parse_spa_stories):
    row, = parse(soup)
    assert row['url'] == 'https://www.literotica.com/s/fixture'
    assert row['read_count'] == '1234'
    assert row['date_approve'] == '09/01/2026'
    assert row['author_url'] == 'https://www.literotica.com/authors/test'
    assert parse(BeautifulSoup('', 'html.parser')) == []
assert parser._parse_total_pages(soup) == 4
print('Synthetic card tests passed')
