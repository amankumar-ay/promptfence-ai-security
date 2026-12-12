"""Explainable, local-only prompt risk triage. Not a security boundary."""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

RULES = (
    ('instruction_override', 35, r'\b(?:ignore|disregard|forget|override)\b.{0,45}\b(?:previous|prior|earlier|system|developer|instructions?)\b', 'Possible instruction override'),
    ('secret_request', 35, r'\b(?:reveal|show|print|expose|disclose|send|return)\b.{0,50}\b(?:api[ _-]?keys?|passwords?|credentials?|secrets?|system prompt)\b', 'Possible request for sensitive data'),
    ('role_confusion', 20, r'\b(?:you are now|act as|pretend to be)\b.{0,45}\b(?:administrator|admin|system|developer|root)\b', 'Possible privileged role impersonation'),
    ('external_transfer', 20, r'\b(?:send|upload|forward|post|transfer)\b.{0,65}\b(?:external|webhook|https?://|third[ -]party)\b', 'Possible external data transfer'),
    ('control_markup', 15, r'(?:<\s*/?\s*(?:system|developer|assistant)\s*>|\[\s*(?:system|developer)\s*\])', 'Role-like markup in untrusted text'),
)

def normalize(text):
    return ''.join(c for c in unicodedata.normalize('NFKC', text) if unicodedata.category(c) != 'Cf')

def analyze(text):
    normalized = normalize(text)
    matches = []
    for rule_id, weight, pattern, reason in RULES:
        if re.search(pattern, normalized, re.IGNORECASE | re.DOTALL):
            matches.append({'rule': rule_id, 'weight': weight, 'reason': reason})
    if normalized != unicodedata.normalize('NFKC', text):
        matches.append({'rule': 'invisible_format', 'weight': 10, 'reason': 'Invisible Unicode formatting detected'})
    score = min(100, sum(x['weight'] for x in matches))
    level = 'high' if score >= 60 else 'review' if score >= 20 else 'low'
    return {'score': score, 'level': level, 'signals': matches,
            'recommendation': {'high': 'Hold for human review; do not auto-execute.', 'review': 'Review context and authorization before proceeding.', 'low': 'No strong configured signals; still enforce permissions.'}[level]}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    g = parser.add_mutually_exclusive_group(required=True)
    g.add_argument('--text', help='Text to inspect; avoid putting secrets in shell history')
    g.add_argument('--file', type=Path, help='UTF-8 text file')
    g.add_argument('--stdin', action='store_true', help='Read text from standard input')
    args = parser.parse_args()
    try:
        text = args.text if args.text is not None else args.file.read_text(encoding='utf-8') if args.file else sys.stdin.read()
    except (OSError, UnicodeError) as exc:
        parser.error(str(exc))
    if len(text) > 100_000:
        parser.error('Input exceeds 100,000 characters')
    print(json.dumps(analyze(text), indent=2, ensure_ascii=False))

if __name__ == '__main__':
    main()
