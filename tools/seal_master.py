"""Seal a private master package, without changing its immutable source lock.
Use only after human review and recorded QA. Sealing does not approve motion.
The public source checkout is intentionally not a complete private package.
"""
from pathlib import Path
import argparse,hashlib,json,zipfile
from master import verify,ROOT

def files():
    return sorted(p for p in ROOT.rglob('*') if p.is_file() and p!=ROOT/'MANIFEST_SHA256.json' and '__pycache__' not in p.parts and p.suffix not in ('.pyc','.pyo'))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path);a=p.parse_args()
    verify(public=True)
    assert (ROOT/'qa/MASTER_VERIFICATION.json').is_file(),'record the actual verification status first'
    assert (ROOT/'shared/ep01_pose_bank.jsonl.gz').is_file(),'private package required'
    for f in files():
        assert f.suffix.lower() not in ('.ttf','.otf','.woff','.woff2'),f'Font binary not allowed: {f}'
    m={'master':'STICKMAN_SERIES_MASTER_V4','algorithm':'SHA-256','files':{f.relative_to(ROOT).as_posix():{'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()} for f in files()}}
    (ROOT/'MANIFEST_SHA256.json').write_text(json.dumps(m,indent=2)+'\n')
    report=verify()
    if a.output:
        out=a.output.resolve();assert not out.exists() and not out.is_relative_to(ROOT),'use a new ZIP outside the master'
        with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True) as z:
            for f in files()+[ROOT/'MANIFEST_SHA256.json']:
                c=zipfile.ZIP_STORED if f.suffix.lower() in ('.mp4','.gz','.zip','.png','.jpg','.jpeg','.blend') else zipfile.ZIP_DEFLATED
                z.write(f,arcname=ROOT.name+'/'+f.relative_to(ROOT).as_posix(),compress_type=c)
        with zipfile.ZipFile(out) as z:assert z.testzip() is None;assert len(z.infolist())==len(m['files'])+1
        report.update(zip=str(out),zip_bytes=out.stat().st_size,zip_sha256=hashlib.sha256(out.read_bytes()).hexdigest())
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
