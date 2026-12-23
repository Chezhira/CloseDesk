import tempfile,shutil
from engine import root,run
a,b=[root/'inputs'/('2026-11-'+d) for d in ['21','22']]
assert 'Ready for review' in run(a)["page"]
assert 'HOLD' in run(b)["page"] and '$5,600.00' in run(b)["page"]
for name,edit in [('Duplicate',lambda s:s+s.splitlines(True)[1]),('Incomplete',lambda s:s.rsplit('daily10',1)[0]),('Source totals',lambda s:s.replace('$25000','$25001')),('Wrong trading date',lambda s:s.replace('11-22','11-23'))]:
    with tempfile.TemporaryDirectory() as tmp:
        folder=shutil.copytree(b,root.__class__(tmp)/b.name)
        f=folder/'daily.csv'
        f.write_text(edit(f.read_text()))
        try: run(folder)
        except ValueError as e: assert name in str(e)
        else: raise RuntimeError(name)
print('Six checks passed')
for diff,hold in [(249.99,False),(250,True),(251,True)]:
    with tempfile.TemporaryDirectory() as tmp:
        folder=shutil.copytree(a,root.__class__(tmp)/a.name)
        f=folder/'ledger.csv'
        f.write_text(f.read_text().replace('$1500',f'${1500+diff:.2f}').replace('$2500',f'${2500-diff:.2f}'))
        assert bool(run(folder)['flags'])==hold
print('Three offset and threshold checks passed')
