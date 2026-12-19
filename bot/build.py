"""Build public JSON from manually approved tool records."""
import json
from datetime import date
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
        if 'affiliate_url' in record:
            raise ValueError('Referral URLs must be approved separately')
        slug = record['id']
        if not isinstance(slug, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug) or slug in ids:
            raise ValueError('Invalid or duplicate tool ID')
        ids.add(slug)
        if record['status'] != 'approved':
            continue
        if record.get('lifecycle', 'active') not in ('active', 'archived'):
            raise ValueError(f'Invalid lifecycle: {slug}')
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


def published_records(records, affiliates):
    """Join manually approved public partner URLs without affecting editorial order."""
    approved = [dict(record) for record in approved_records(records)]
    by_id = {record["id"]: record for record in approved}
    known_ids = {record["id"] for record in records}
    seen = set()
    if not isinstance(affiliates, list):
        raise ValueError("Affiliate data must be a list")
    for entry in affiliates:
        if not isinstance(entry, dict):
            raise ValueError("Invalid affiliate record")
        slug = entry.get("id")
        if not isinstance(slug, str) or slug not in known_ids or slug in seen:
            raise ValueError("Unknown or duplicate affiliate tool")
        seen.add(slug)
        status = entry.get("status")
        if status == "disabled":
            continue
        if status != "approved":
            raise ValueError("Only approved or disabled affiliate records are allowed")
        url = entry.get("url")
        host = entry.get("verified_host")
        if (not https_link(url) or not https_link(entry.get("program_url"))
                or any(ch.isspace() or ord(ch) < 33 for ch in url)
                or not isinstance(host, str) or urlsplit(url).hostname != host.lower()
                or url == next(record["url"] for record in records if record["id"] == slug)):
            raise ValueError(f"Invalid or unverified affiliate URL: {slug}")
        try:
            date.fromisoformat(entry["approved_on"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("Affiliate approval date is required") from exc
        if slug in by_id:
            by_id[slug]["affiliate_url"] = url
    return approved


def load_published_records():
    records = json.loads((ROOT / 'data/tools.json').read_text(encoding='utf-8'))
    affiliates = json.loads((ROOT / 'data/affiliate_links.json').read_text(encoding='utf-8'))
    return published_records(records, affiliates)


def main():
    approved = load_published_records()
    (ROOT / 'site/tools.json').write_text(json.dumps(approved, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'Built {len(approved)} approved listings')


if __name__ == '__main__':
    main()
