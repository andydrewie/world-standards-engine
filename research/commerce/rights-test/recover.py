"""Optional reproduction of the pre-existing public synthetic principal file, no service import."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import check_output,run
from hashlib import sha256
import sys,gzip

HERE=Path(__file__).resolve().parent
VERSION='7d4da26e55ec79480c87aed2de258262109b148d'


def obtain(root,tempdir):
    with TemporaryDirectory(dir=tempdir,prefix='service-old-') as temp:
        archive=check_output(['git','archive',VERSION,'wse','schemas','adapters'],cwd=root)
        run(['tar','-x','-C',temp],input=archive,check=True)
        sys.path.insert(0,temp)
        from wse.commerce import principal_examples, principal, wire
        p=principal_examples.example('cleared')
        print('Prior context',wire.sha(principal.context(p['roles'],p['allocation'])))
        return wire.canonical(p)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--tempdir',type=Path,default=Path('/dev/shm'))
    parser.add_argument('--create',action='store_true',help='initial creation only')
    args=parser.parse_args()
    raw=obtain(args.root,args.tempdir)
    name=HERE/'principal.json.gz'
    if args.create:
        with name.open('xb') as f:
            f.write(gzip.compress(raw,mtime=0))
    if raw!=gzip.decompress(name.read_bytes()):
        raise ValueError('earlier principal changed')
    print('Prior principal',sha256(raw).hexdigest())
