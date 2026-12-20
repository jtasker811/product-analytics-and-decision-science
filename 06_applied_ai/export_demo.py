"""Build the portable dashboard from the same model and SQL as the live app."""
from pathlib import Path
import json
from zipfile import ZipFile, ZIP_DEFLATED
from engine import warehouse, DATES, DIMS, METRICS, DEFINITIONS, explain, anomaly

root = Path(__file__).parent
rows = warehouse()
data = {}
for m in range(3):
    for w in range(112, 92, -1):
        for lag in (1,4):
            for d in range(4):
                y, parts, _ = explain(rows,m,d,w,lag)
                if d == 0:
                    flagged = anomaly(y,w,lag)[0]
                data[f'{m}-{w}-{lag}-{d}'] = [
                    y[w-15:w+1].tolist(),flagged,
                    [[r['name'], *r['share'], *r['rates'], r['mix'], r['within'],int(r['n'][1])] for r in parts]]
settings = [METRICS, DIMS, DEFINITIONS, [v.strftime('%b %d, %Y') for v in DATES], data]
source = (root/'portable.template').read_text().replace('__DATA__',json.dumps(settings,separators=(',',':')))
(root/'Finora.html').write_text(source)

with ZipFile(root/'Finora.zip', 'w', ZIP_DEFLATED) as archive:
    archive.write(root/'Finora.html', 'Finora.html')
