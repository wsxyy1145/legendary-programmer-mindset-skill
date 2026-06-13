"""Audit script for legendary-programmer-mindset-skill repo.

Run from repo root with: python audit.py
"""
import re
import os
import sys
import yaml
import importlib.util


ROOT = os.path.dirname(os.path.abspath(__file__))


def header(t):
    print(f'\n=== {t} ===')


def fail(msg):
    print(f'  FAIL: {msg}')
    return 1


# 1. YAML frontmatter
header('1. YAML frontmatter')
text = open(os.path.join(ROOT, 'SKILL.md'), 'r', encoding='utf-8').read()
parts = text.split('---', 2)
data = yaml.safe_load(parts[1])
assert data['name'] == 'legendary-programmer-mindset'
for m in ['Carmack', 'Knuth', 'Bellard', 'Hamilton']:
    assert m in data['description'], f'description missing {m}'
print('  OK: frontmatter valid, all 4 masters named')

# 2. Internal markdown link integrity
header('2. Internal markdown link integrity')
problems = 0
for root, _, files in os.walk(ROOT):
    if '.git' in root:
        continue
    for fn in files:
        if not fn.endswith('.md'):
            continue
        p = os.path.join(root, fn)
        text = open(p, 'r', encoding='utf-8').read()
        for m in re.finditer(r'\]\(([^)]+)\)', text):
            target = m.group(1).split('#', 1)[0]
            if not target:
                continue
            if target.startswith('http'):
                continue
            if not os.path.exists(os.path.join(ROOT, target)):
                fail(f'{p} -> {target}')
                problems += 1
if problems == 0:
    print('  OK: all internal links resolve')

# 3. Master names in entry points
header('3. Master names in SKILL.md and README.md')
for p in ['SKILL.md', 'README.md']:
    t = open(os.path.join(ROOT, p), 'r', encoding='utf-8').read()
    for m in ['Carmack', 'Knuth', 'Bellard', 'Hamilton']:
        assert m in t, f'{p} missing {m}'
    print(f'  OK: {p}')

# 4. Anti-patterns matrix 4x4 (12 non-self cells)
header('4. Anti-patterns matrix is 4x4')
t = open(os.path.join(ROOT, 'references/anti-patterns.md'), 'r', encoding='utf-8').read()
cells = [
    'fast but wrong', 'fast but bloated', 'fast but fragile',
    'provable but slow', 'provable but over-engineered', 'provable but unsafe in prod',
    'small but slow', 'small but wrong', 'small but fragile',
    'safe but slow', 'safe but unsound', 'safe but bloated',
]
missing = [c for c in cells if c not in t]
if missing:
    fail(f'missing cells: {missing}')
else:
    print('  OK: 12/12 cells present')

# 5. Checklist has 6 stages (0 Diagnose + 4 gates + Final)
header('5. Checklist stages')
t = open(os.path.join(ROOT, 'references/code-review-checklist.md'), 'r', encoding='utf-8').read()
stages = re.findall(r'## Stage \d+', t)
assert len(stages) == 6, f'expected 6, got {len(stages)}'
print(f'  OK: {len(stages)} stages: {stages}')

# 6. mindsets.md has 4 masters
header('6. mindsets.md sections')
t = open(os.path.join(ROOT, 'references/mindsets.md'), 'r', encoding='utf-8').read()
masters = re.findall(r'## \d+\. ([^—\n]+)', t)
assert len(masters) >= 4
print(f'  OK: 4 masters: {[m.strip() for m in masters[:4]]}')

# 7. Backticked references/ and assets/ paths in SKILL.md and README.md exist
header('7. Backticked file paths in SKILL.md and README.md')
problems = 0
for doc in ['SKILL.md', 'README.md']:
    t = open(os.path.join(ROOT, doc), 'r', encoding='utf-8').read()
    for m in re.finditer(r'`((?:references|assets)/[^`]+)`', t):
        p = m.group(1)
        if not os.path.exists(os.path.join(ROOT, p)):
            fail(f'{doc} -> {p}')
            problems += 1
if problems == 0:
    print('  OK: all backticked paths resolve')

# 8. Template docstring invariants and tests
header('8. Template docstring invariants + tests')
for name in ('robust-pipeline.py', 'minimal-server.py'):
    path = os.path.join(ROOT, 'assets/templates', name)
    src = open(path, 'r', encoding='utf-8').read()
    assert 'INVARIANT of this template' in src, f'{name} missing INVARIANT'
    assert 'Test (' in src or 'Test:' in src, f'{name} missing Test'
    print(f'  OK: {name}')

# 9. C template has invariant and build command
header('9. C template invariant + build')
src = open(os.path.join(ROOT, 'assets/templates/perf-critical-c.c'), 'r', encoding='utf-8').read()
assert 'INVARIANT of this template' in src
assert 'gcc -O3' in src
assert 'objdump -d' in src
print('  OK: perf-critical-c.c has invariant, build, inspect commands')

# 10. Smoke test Python templates
header('10. Smoke test Python templates')
for name in ('robust-pipeline.py', 'minimal-server.py'):
    path = os.path.join(ROOT, 'assets/templates', name)
    spec = importlib.util.spec_from_file_location(name[:-3], path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name[:-3]] = m
    spec.loader.exec_module(m)
    print(f'  OK: {name} loads')
# Functional test on robust-pipeline
spec = importlib.util.spec_from_file_location(
    'rp', os.path.join(ROOT, 'assets/templates/robust-pipeline.py'))
rp = importlib.util.module_from_spec(spec)
sys.modules['rp'] = rp
spec.loader.exec_module(rp)


class S:
    def __init__(self):
        self.seen = set()

    def already_seen(self, k):
        return k in self.seen

    def mark_seen(self, k):
        self.seen.add(k)


s = S()
ok = rp.process_one({'id': 'x', 'timestamp': 0, 'payload': 1}, s)
assert ok.is_ok() and 'x@0' in s.seen
dup = rp.process_one({'id': 'x', 'timestamp': 0, 'payload': 1}, s)
assert dup.value() == {'dedup': True}
err = rp.process_one({}, s)
assert err.is_err() and err.error().reason.startswith('missing_field')
none_err = rp.process_one(None, s)  # type: ignore
assert none_err.is_err() and none_err.error().reason == 'not_an_object'
print('  OK: process_one handles ok / dedup / bad input / None')

# 11. No stale references
header('11. No stale references to deleted files')
stale_patterns = [
    r'example_asset\.txt',
    r'scripts/example\.py',
    r'^scripts/$',
    r'agent_created:',
    r'placeholder for detailed reference',  # old api_reference text
]
problems = 0
for root, _, files in os.walk(ROOT):
    if '.git' in root:
        continue
    for fn in files:
        p = os.path.join(root, fn)
        # Skip the audit script itself — it legitimately contains these literal patterns
        if p == os.path.join(ROOT, 'audit.py'):
            continue
        try:
            text = open(p, 'r', encoding='utf-8').read()
        except UnicodeDecodeError:
            continue
        for pat in stale_patterns:
            if re.search(pat, text, re.MULTILINE):
                fail(f'{p}: still matches {pat}')
                problems += 1
if problems == 0:
    print('  OK: no stale references')

# 12. No pycache, no junk
header('12. No junk in repo')
import shutil
# Step 10 imports the templates and creates __pycache__; clean it before checking
for root, dirs, files in os.walk(ROOT):
    if '.git' in root:
        continue
    for d in list(dirs):
        if d == '__pycache__':
            shutil.rmtree(os.path.join(root, d))
            dirs.remove(d)
junk = []
for root, _, files in os.walk(ROOT):
    if '.git' in root:
        continue
    for fn in files:
        if fn.endswith('.pyc') or fn == '__pycache__' or fn == '.DS_Store':
            junk.append(os.path.join(root, fn))
if junk:
    fail(f'junk files: {junk}')
else:
    print('  OK: no .pyc, no __pycache__, no .DS_Store')

# 13. SKILL.md 5 steps protocol
header('13. SKILL.md 5-step protocol')
t = open(os.path.join(ROOT, 'SKILL.md'), 'r', encoding='utf-8').read()
steps = re.findall(r'### Step \d+\.', t)
assert len(steps) == 5, f'expected 5 steps, got {len(steps)}'
print(f'  OK: 5 steps: {steps}')

# 14. Order of operations present and in order
header('14. Order of operations: Hamilton > Knuth > Carmack > Bellard')
t = open(os.path.join(ROOT, 'SKILL.md'), 'r', encoding='utf-8').read()
positions = []
for m in ['Hamilton', 'Knuth', 'Carmack', 'Bellard']:
    # find first occurrence in the protocol section
    m_iter = list(re.finditer(r'\*\*' + m, t))
    assert m_iter, f'{m} not found'
    positions.append((m, m_iter[0].start()))
positions.sort(key=lambda x: x[1])
order = [p[0] for p in positions]
assert order == ['Hamilton', 'Knuth', 'Carmack', 'Bellard'], f'order is {order}'
print('  OK: order Hamilton > Knuth > Carmack > Bellard preserved')

# 15. No trailing whitespace
header('15. No trailing whitespace on lines')
problems = 0
for root, _, files in os.walk(ROOT):
    if '.git' in root:
        continue
    for fn in files:
        if not (fn.endswith('.md') or fn.endswith('.py') or fn.endswith('.c')):
            continue
        p = os.path.join(root, fn)
        for i, line in enumerate(open(p, 'r', encoding='utf-8').read().splitlines(), 1):
            if line != line.rstrip():
                fail(f'{p}:{i}: trailing whitespace')
                problems += 1
if problems == 0:
    print('  OK: no trailing whitespace')

print('\n=== AUDIT COMPLETE ===')
