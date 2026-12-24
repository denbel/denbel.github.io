"""Rebuild the static bibliography and homepage highlights using only Python 3."""
from html import escape
from itertools import groupby
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
TYPES = {'article': 'Journal', 'book': 'Book', 'incollection': 'Chapter',
         'inproceedings': 'Conference', 'misc': 'Preprint'}
VENUES = {'International Conference on Learning Representations': 'ICLR',
          'Conference on Uncertainty in Artificial Intelligence': 'UAI',
          'International Conference on Artificial Intelligence and Statistics': 'AISTATS',
          'Advances in Neural Information Processing Systems': 'NeurIPS',
          'International Conference on Machine Learning': 'ICML'}


def plain(value):
    """Render the TeX accents and symbols used in pubdata.bib."""
    value = ' '.join(value.split())
    for source, dest in [(r'\u{\i}', 'ĭ'), (r'\ss ', 'ß'), (r'\cprime ', 'ʹ'),
                         (r'$\Bbb {R}$', 'ℝ'), (r'\&', '&'), ('---', '—'), ('--', '–')]:
        value = value.replace(source, dest)
    marks = {"'": '\u0301', '"': '\u0308', '.': '\u0307', '\x60': '\u0300'}
    value = re.sub(r"""\\(['".\x60])\{?([A-Za-z])\}?""",
                   lambda m: m[2] + marks[m[1]], value)
    return unicodedata.normalize('NFC', value.replace('{', '').replace('}', ''))


def parse(entry):
    # The site's BibTeX uses one @type{key, ...} per block with braced fields.
    header = re.match(r'@(\w+)\s*\{\s*([^,\s]+)\s*,', entry)
    if not header:
        raise ValueError(f'Check BibTeX header: {entry[:70]}')
    kind, key = header.groups()
    fields = {}
    pos = header.end()
    while entry[pos:].strip() != '}':
        match = re.match(r'\s*(\w+)\s*=\s*\{', entry[pos:])
        if not match:
            raise ValueError(f'Use braced fields for {key}: {entry[pos:pos+70]}')
        pos += match.end()
        start, depth = pos, 1
        while depth and pos < len(entry):
            if entry[pos] == '\\':
                pos += 2
                continue
            depth += (entry[pos] == '{') - (entry[pos] == '}')
            pos += 1
        if depth:
            raise ValueError(f'Unbalanced braces in {key}')
        fields[match[1].lower()] = plain(entry[start:pos-1])
        pos += re.match(r'\s*,?', entry[pos:]).end()
    category = TYPES[kind.lower()]
    if 'Workshop' in fields.get('booktitle', ''):
        category = 'Workshop'
    authors = []
    for name in fields['author'].split(' and '):
        authors.append(' '.join(reversed(name.split(', ', 1))))
    fields.update(category=category, key=key, source=entry, authors=', '.join(authors))
    return fields


def venue(item):
    if item['category'] == 'Preprint':
        return 'arXiv ' + item['eprint']
    return next(item[k] for k in ('fjournal', 'booktitle', 'journal', 'publisher') if item.get(k))


def short_name(item):
    name = venue(item)
    return next((abbr for title, abbr in VENUES.items() if title in name), name)


def link(item):
    if item.get('doi'):
        return 'https://doi.org/' + re.sub(r'^https?://(dx\.)?doi\.org/', '', item['doi'])
    url = item.get('url', '')
    if url and not url.startswith(('https://', 'http://')):
        raise ValueError('Check URL for ' + item['key'])
    return url


def citation(item):
    full, short = venue(item), short_name(item)
    label = full if full == short else f'{full} ({short})'
    if '/' in item['year']:
        label += ' (' + item['year'] + ')'
    info = item.get('volume', '')
    if item.get('number'):
        info += '(' + item['number'] + ')' if info else 'No. ' + item['number']
    if item.get('note', '').startswith('Id/No '):
        info += ', Art. ' + item['note'][6:]
    elif item.get('pages') and item['category'] != 'Book':
        info += (', ' if info else '') + re.sub(r'(?<=\d)\s*[–-]\s*(?=\d)', '–', item['pages'])
    return escape(' · '.join(v for v in [label, info] if v))


def paper(item):
    kind, title, url = map(escape, (item['category'], item['title'], link(item)))
    heading = f'<a href="{url}">{title}</a>' if url else title
    links = []
    if url:
        name = 'DOI' if 'doi' in item else 'Paper'
        if 'arxiv.org/' in url:
            name = 'arXiv'
        if 'mathscinet.' in url:
            name = 'MathSciNet'
        links.append(f'<a href="{url}" aria-label="{name} for {title}">{name} <span aria-hidden="true">↗</span></a>')
    if item.get('archiveprefix') == 'arXiv' and 'arxiv.org/' not in url:
        links.append(f'<a href="https://arxiv.org/abs/{escape(item["eprint"])}">arXiv <span aria-hidden="true">↗</span></a>')
    return f'''<article class="paper" data-type="{kind}" id="{escape(item['key'])}">
  <div class="citation">
    <h3>{heading}</h3>
    <p>{escape(item['authors'])}</p>
    <p class="venue"><span>{kind}</span> · {citation(item)}</p>
  </div>
  <div class="paper-links">{' '.join(links)}</div>
  <details><summary aria-label="BibTeX for {title}">BibTeX</summary>
    <pre><code>{escape(item['source'], quote=False)}</code></pre>
  </details>
</article>'''


def highlight(item):
    label = short_name(item) if item['category'] != 'Preprint' else 'arXiv preprint'
    return f'''<a class="highlight" href="{escape(link(item))}">
  <span class="byline"><span>{item['year']}</span>{escape(label)}</span>
  <span class="work"><strong>{escape(item['title'])}</strong><span>{escape(item['authors'])}</span></span>
  <span class="out" aria-hidden="true">↗</span>
</a>'''


def insert(doc, name, markup):
    begin, end = f'<!-- {name} -->', f'<!-- /{name} -->'
    if doc.count(begin) != 1 or doc.count(end) != 1:
        raise ValueError(f'Missing or repeated marker: {name}')
    return doc.split(begin)[0] + begin + '\n' + markup + '\n' + end + doc.split(end)[1]


def main():
    items = [parse(block.strip()) for block in re.split(r'(?m)(?=^@)', (ROOT/'pubdata.bib').read_text(encoding='utf-8')) if block.strip()]
    items.sort(key=lambda i: (-int(i['year'][:4]), i['category'] == 'Preprint'))
    for field in ('key', 'doi'):
        vals = [i[field].lower() for i in items if i.get(field)]
        if len(set(vals)) != len(vals):
            raise ValueError(f'Duplicate BibTeX {field}')
    sections, options = [], []
    for year, group in groupby(items, key=lambda x: x['year'][:4]):
        options.append(f'<option>{escape(year)}</option>')
        rows = '\n'.join(paper(i) for i in group)
        sections.append(f'<section class="year-block" data-year="{escape(year)}"><h2>{escape(year)}</h2>\n<div>{rows}</div>\n</section>')
    index, pubs = ROOT/'index.html', ROOT/'Publications.html'
    home = index.read_text(encoding='utf-8')
    results = pubs.read_text(encoding='utf-8')
    results = insert(results, 'years', '\n'.join(options))
    results = insert(results, 'papers', '\n'.join(sections))
    selected = [next(i for i in items if i['category'] == kind and link(i))
                for kind in ('Journal', 'Preprint', 'Conference')]
    home = insert(home, 'highlights', '\n'.join(highlight(i) for i in selected))
    index.write_text(home, encoding='utf-8')
    pubs.write_text(results, encoding='utf-8')
    print(f'Built {len(items)} publications and preprints.')


if __name__ == '__main__':
    main()
