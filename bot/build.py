"""Build public JSON from manually approved tool records."""
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {'id', 'name', 'url', 'category', 'summary', 'status'}


def https_link(value):
    if not isinstance(value, str):
        return False
    try:
        parsed = urlsplit(value)
        return (parsed.scheme == 'https' and bool(parsed.hostname)
                and parsed.username is None and parsed.password is None
                and parsed.port in (None, 443))
    except ValueError:
        return False


def approved_records(records):
    ids = set()
    approved = []
    for record in records:
        if not isinstance(record, dict) or not REQUIRED.issubset(record):
            raise ValueError('Missing tool fields')
        slug = record['id']
        if not isinstance(slug, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug) or slug in ids:
            raise ValueError('Invalid or duplicate tool ID')
        ids.add(slug)
        if record['status'] != 'approved':
            continue
        for field in ('name', 'category', 'summary'):
            if not isinstance(record[field], str) or not record[field].strip():
                raise ValueError(f'Invalid {field}: {slug}')
        if not https_link(record['url']) or not https_link(record.get('pricing_url') or record['url']):
            raise ValueError(f'Invalid public link: {slug}')
        if record.get('editorial_source') and not https_link(record['editorial_source']):
            raise ValueError(f'Invalid editorial source: {slug}')
        for field in ('use_case', 'evaluation_tip', 'editorial_reviewed'):
            if field in record and (not isinstance(record[field], str) or not record[field].strip()):
                raise ValueError(f'Invalid {field}: {slug}')
        for field in ('tags', 'features', 'best_for'):
            values = record.get(field, [])
            if not isinstance(values, list) or any(not isinstance(value, str) for value in values):
                raise ValueError(f'Invalid {field}: {slug}')
        approved.append(record)
    return approved


def main():
    records = json.loads((ROOT / 'data/tools.json').read_text(encoding='utf-8'))
    approved = approved_records(records)
    (ROOT / 'site/tools.json').write_text(json.dumps(approved, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'Built {len(approved)} approved listings')


if __name__ == '__main__':
    main()
