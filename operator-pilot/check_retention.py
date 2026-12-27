from pathlib import Path
from tempfile import TemporaryDirectory
import json
from retention_audit import run,ts
p=Path(__file__).parent
sample=p/'SAMPLE-SYNTHETIC.csv'
def audit(file=sample): return run(file,ts('2026-12-10T00:00:00Z'),ts('2026-12-17T00:00:00Z'),'synthetic',30)
a=audit()
assert (a['entered'],a['exited_by_day_7'],a['retained_at_day_7'],a['day_7_unknown'])==(8,4,2,2)
assert (a['exit_share_of_known'],a['exit_share_all_lower_upper'])==(0.666667,[0.5,0.75])
assert set(a['exits_by_protection_timing'].values())=={1}
assert a['excluded_outside_cohort']==1
assert a==json.loads((p/'SAMPLE-SYNTHETIC-REPORT.json').read_text())
with TemporaryDirectory() as d:
    x=Path(d)/'rows.csv'
    text=sample.read_text()
    for payload in [
        text+text.splitlines()[1]+'\n',
        text.replace('2026-12-14T23:59:00Z','2026-12-18T00:00:00Z'),
        text.replace('2026-12-02T09:00:00Z','2026-12-01T09:00:00Z'),
        text.replace('2026-12-01T10:00:00Z','2026-12-01T10:00:00'),
    ]:
        x.write_text(payload)
        try:audit(x)
        except ValueError:pass
        else:raise AssertionError('Invalid input accepted')
    x.write_text(text.splitlines()[0]+'\n'+text.splitlines()[6]+'\n')
    assert audit(x)['exit_share_of_known'] is None
print('PASS: cohort dates, day-7 boundary, unresolved cases, exit timing, synthetic label and four input errors.')
