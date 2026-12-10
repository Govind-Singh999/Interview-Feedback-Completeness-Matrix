'Check completeness of fictional interview form fields by panel member and rubric item without evaluating candidates.'
import argparse, json, re, math, unicodedata, hashlib, struct
from pathlib import Path
from collections import Counter, defaultdict
from decimal import Decimal

def require(ok, message='invalid input'):
    if not ok: raise ValueError(message)

def fields(x, keys):
    require(isinstance(x, dict) and set(x) == set(keys.split()), 'invalid fields')
    return x

def rows(x, limit=10000):
    require(isinstance(x, list) and len(x) <= limit, 'invalid list')
    return x

def integer(x, low=0, high=10**12):
    require(type(x) is int and low <= x <= high, 'invalid integer')
    return x

def label(x):
    require(isinstance(x, str) and 0 < len(x) <= 128 and not any(unicodedata.category(c).startswith('C') for c in x), 'invalid label')
    return x

def unique_pairs(pairs):
    out = {}
    for k,v in pairs:
        require(k not in out, 'duplicate JSON key')
        out[k] = v
    return out

def reject_constant(value):
    raise ValueError('nonfinite constant')

def parse_json(data):
    return json.loads(data, object_pairs_hook=unique_pairs, parse_constant=reject_constant)


def analyze(p):
    fields(p,'reviewers items submitted'); a=[label(x) for x in rows(p['reviewers'],100)]; b=[label(x) for x in rows(p['items'],100)]; require(len(set(a))==len(a) and len(set(b))==len(b)); expected={(x,y) for x in a for y in b}; seen=set()
    for x in rows(p['submitted']):
        require(isinstance(x,list) and len(x)==2); pair=tuple(label(v) for v in x); require(pair in expected and pair not in seen); seen.add(pair)
    return {'expected':len(expected),'submitted':len(seen),'missing':[list(x) for x in sorted(expected-seen)]}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    args=parser.parse_args()
    try:
        require(args.input.is_file(), 'regular file required')
        with args.input.open('rb') as stream: data=stream.read(2_000_001)
        require(len(data)<=2_000_000, 'input too large')
        print(json.dumps(analyze(parse_json(data)), indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, OverflowError, RecursionError):
        parser.exit(2, 'Invalid input\n')

if __name__=='__main__': main()
