"""Summarize the saved CTest JUnit files; no test invocation or source mutation."""
from pathlib import Path
import json
import xml.etree.ElementTree as ET
import pandas as pd

root = Path(__file__).resolve().parent
related_names = pd.read_csv(root.parent / 'test-cost-20261130/timings.csv')['test']
summary = {}
frames = []
for configuration in ('release', 'debug'):
    junit = ET.parse(root / f'{configuration}-tests.xml').getroot()
    frame = pd.DataFrame([
        dict(test=test.get('name'), seconds=float(test.get('time')), status=test.get('status'),
             failed=test.find('failure') is not None)
        for test in junit.iter('testcase')
    ])
    frame.to_csv(root / f'{configuration}-timings.csv', index=False)
    related = frame[frame.test.isin(related_names)].copy()
    related = related[['test', 'seconds']].rename(columns={'seconds': configuration})
    frames.append(related)
    maximum = frame.loc[frame.seconds.idxmax()]
    match_maximum = frame[frame.test.isin(related_names)].sort_values('seconds').iloc[-1]
    summary[configuration] = {
        'targets': len(frame), 'failed_targets': int(frame.failed.sum()),
        'match_targets': len(related), 'match_maximum_seconds': match_maximum.seconds,
        'match_slowest_target': match_maximum.test,
        'all_maximum_seconds': maximum.seconds, 'all_slowest_target': maximum.test,
        'all_targets_over_30_seconds': frame[frame.seconds >= 30].test.to_list(),
    }
    assert len(frame) == 211 and not frame.failed.any()
    assert len(related) == 59 and match_maximum.seconds < 30
comparison = frames[0].merge(frames[1], on='test', validate='one_to_one')
comparison.sort_values('debug', ascending=False).to_csv(root / 'match-timings.csv', index=False)
(root / 'validation.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(summary, indent=2))
print(comparison.sort_values('debug', ascending=False).head(6).to_string(index=False))
