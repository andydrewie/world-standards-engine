"""Optional rebuild of assets/taiwan.xy, using the cited Natural Earth archive."""
import hashlib
from pathlib import Path
import struct
import sys
from zipfile import ZipFile

source = Path(sys.argv[1])
expected = 'bfa04cdbcbef07ef90dfca1dabb48062eca29900a113df0f389303e255484017'
assert hashlib.sha256(source.read_bytes()).hexdigest() == expected
with ZipFile(source) as archive:
    assert archive.read('ne_10m_coastline.VERSION.txt').strip() == b'5.0.0-pre9'
    geom = archive.read('ne_10m_coastline.shp')

offset = 100
while offset < len(geom):
    rec, words = struct.unpack_from('>ii', geom, offset)
    offset += 8
    if rec == 205:
        kind, west, south, east, north, n, m, start = struct.unpack_from('<i4diii', geom, offset)
        assert (kind,n,m,start) == (3,1,406,0)
        assert 120 < west < 121 < 122 < east < 123 and 21 < south < 22 < 25 < north < 26
        points = list(struct.iter_unpack('<dd', geom[offset + 48:offset + 2 * words]))
        assert len(points) == m and points[0] == points[-1]
        out = Path(__file__).resolve().parent / 'assets' / 'taiwan.xy'
        out.write_text(''.join(f'{lon!r} {lat!r}\n' for lon,lat in points), encoding='ascii')
        print(hashlib.sha256(out.read_bytes()).hexdigest(), out)
        break
    offset += 2 * words
else:
    raise RuntimeError('Coastline record 205 missing')
