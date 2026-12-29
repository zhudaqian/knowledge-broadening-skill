"""Offline format, archive and numeric parity tests; not integration tests of agent hosts."""
from pathlib import Path
from zipfile import ZipFile
from fractions import Fraction
from importlib.util import spec_from_file_location, module_from_spec
import json, re
repo=Path(__file__).resolve().parents[1]
root=repo/'knowledge-broadening'
skill=(root/'SKILL.md').read_text()
front,body=skill.split('---',2)[1:]
fields=dict(line.split(': ',1) for line in front.strip().splitlines())
assert set(fields)=={'name','description'}
assert fields['name']==root.name and re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',root.name)
assert len(root.name)<=64 and 0<len(fields['description'])<=1024
assert len(body.splitlines())<500 and len(body.encode())<24000
for file in [root/'SKILL.md', *root.glob('references/*.md')]:
    for link in re.findall(r'\]\(([^)]+)\)',file.read_text()):
        if '://' not in link and not link.startswith('#'):
            target=(file.parent/link).resolve()
            assert target.is_relative_to(root) and target.is_file(),(file,link)
expected={'README.md'} | {p.relative_to(repo).as_posix() for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
with ZipFile(repo/'knowledge-broadening-skill-v2.2.zip') as current, ZipFile(repo/'knowledge-broadening-skill-v2.1.zip') as previous:
    assert current.testzip() is None and len(current.namelist())==len(expected)
    assert set(current.namelist())==expected
    for name in expected:
        assert current.read(name)==(repo/name).read_bytes()
    for name in ('assets/checkpoint-v2.json','assets/diagnostic-bank-v2.json','assets/extension-bank-v2.1.json','scripts/score_baseline.py'):
        path=f'knowledge-broadening/{name}'
        assert current.read(path)==previous.read(path),name
# Manual formula parity on synthetic marks, all 4**3 complete patterns and
# partial cases, including absent raw tier versus observed zero.
spec=spec_from_file_location('score',root/'scripts/score_baseline.py')
sc=module_from_spec(spec); spec.loader.exec_module(sc)
bank=json.loads((root/'assets/diagnostic-bank-v2.json').read_text())
geo=next(d for d in bank['domains'] if d['domain_id']=='GEO')
from itertools import product
for raw in product([None,0,1,2,3],repeat=3):
    rows=[]
    for n,item in zip(raw,geo['items'][:3]):
        if n is None: continue
        rows.append(dict(item_id=item['item_id'],domain_id='GEO',level=item['level'],comparable=True,
          attempt_status='scored',response_format='open',assistance='independent',criteria=item['criteria_zh'],
          criteria_met=[j<n for j in range(3)],score=n))
    got=sc.summarize(dict(bank_id=bank['bank_id'],items=rows))['domain_results'][0]
    lower=sum(Fraction(n*w,3) for n,w in zip(raw,[25,35,40]) if n is not None)
    upper=lower+sum(w for n,w in zip(raw,[25,35,40]) if n is None)
    assert got['coverage']==f'{sum(n is not None for n in raw)}/3'
    expected_bounds=[float(round(lower,1)),float(round(upper,1))]
    if None in raw:
        assert got['domain_percent'] is None and got['possible_score_bounds_percent']==expected_bounds
    else:
        assert got['domain_percent']==expected_bounds[0]
print('PASS: standard frontmatter, relative links, Antigravity size bounds, exact ZIP content, prior v2.1 banks/checkpoint/scorer byte parity, 125 manual formula patterns.')
