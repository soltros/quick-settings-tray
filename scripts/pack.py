#!/usr/bin/env python3
"""Build the GNOME Extensions submission archive from runtime files only."""
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

root = Path(__file__).resolve().parent.parent
metadata = json.loads((root / 'metadata.json').read_text())
schema = root / 'schemas' / f'{metadata["settings-schema"]}.gschema.xml'
if not schema.is_file():
    raise SystemExit(f'Missing schema: {schema}')
files = [root / name for name in ('metadata.json', 'stylesheet.css', 'LICENSE')]
files += sorted(root.glob('*.js'))
files += sorted((root / 'interfaces-xml').glob('*.xml'))
files += [schema]
output = root / 'dist' / f'{metadata["uuid"]}.zip'
output.parent.mkdir(exist_ok=True)
with ZipFile(output, 'w', ZIP_DEFLATED) as archive:
    for file in files:
        archive.write(file, file.relative_to(root))
print(output)
