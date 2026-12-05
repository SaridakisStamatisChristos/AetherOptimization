"""Prepare or verify a native, hashed, offline installation bundle."""
import argparse
import email
import hashlib
import json
from pathlib import Path
import platform
import re
import subprocess
import sys
import zipfile

ROOT=Path(__file__).resolve().parents[1]
def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()
def inspect(wheel,notices=None):
    with zipfile.ZipFile(wheel) as z:
        names=[n for n in z.namelist() if n.endswith(".dist-info/METADATA")]
        if len(names)!=1:raise ValueError("ambiguous wheel metadata")
        m=email.message_from_bytes(z.read(names[0]))
        if not m.get("Name") or not m.get("Version"):raise ValueError("missing package metadata")
        licenses=[n for n in z.namelist() if not n.endswith("/") and (".dist-info/licenses/" in n or re.match(r"^(license|copying|notice|copyright)([._-]|$)",n.rsplit("/",1)[-1],re.I))]
        bundled=[n for n in z.namelist() if re.search(r"\.(dll|pyd|so(?:\.\d+)*|dylib|ttf|otf)$",n,re.I)]
        extracted=[]
        if notices is not None:
            dest=notices/re.sub(r"[^a-z0-9._-]","_",m["Name"].lower())
            dest.mkdir(parents=True,exist_ok=True)
            for i,n in enumerate([names[0]]+licenses):
                data=z.read(n)
                fname=f"{i:04d}-"+re.sub(r"[^a-zA-Z0-9._-]","_",n.rsplit("/",1)[-1])
                target=dest/fname;target.write_bytes(data)
                extracted.append(dict(member=n,file=target.relative_to(notices.parent).as_posix(),sha256=sha(target)))
        return dict(name=m["Name"],version=m["Version"],license_expression=m.get("License-Expression"),license=m.get("License"),license_classifiers=[v for v in m.get_all("Classifier",[]) if v.startswith("License ::")],license_files=licenses,bundled_native_or_font_files=bundled,notice_copies=extracted,project_urls=m.get_all("Project-URL",[]),filename=wheel.name,sha256=sha(wheel))
def environment():return dict(platform=platform.system(),machine=platform.machine(),python=".".join(map(str,sys.version_info[:2])))
def prepare(root):
    if platform.machine().lower() not in ("amd64","x86_64"):raise ValueError("qualified wheels require x86-64")
    target={"Linux":"linux","Windows":"win"}.get(platform.system())
    if target is None:raise ValueError("no qualified platform lock")
    lock_path=ROOT/"locks"/(target+str(sys.version_info.major)+str(sys.version_info.minor)+".txt")
    if not lock_path.is_file():raise ValueError("no qualified Python ABI lock")
    root.mkdir(parents=True,exist_ok=False)
    subprocess.run([sys.executable,"-m","pip","download","--only-binary=:all:","--require-hashes","--dest",str(root),"-r",str(lock_path)],check=True)
    subprocess.run([sys.executable,"-m","pip","wheel","--no-deps","--wheel-dir",str(root),str(ROOT)],check=True)
    packages=[inspect(p,root/"notices") for p in sorted(root.glob("*.whl"))]
    names=[p["name"].lower().replace("_","-") for p in packages]
    if len(set(names))!=len(names) or "aetheroptimization" not in names:raise ValueError("ambiguous or missing application wheel")
    lock="".join(p["name"]+"=="+p["version"]+" --hash=sha256:"+p["sha256"]+"\n" for p in packages)
    (root/"requirements.lock").write_text(lock,encoding="utf-8")
    manifest=dict(schema="aether.wheelhouse/v1",environment=environment(),packages=packages,lock_sha256=sha(root/"requirements.lock"),source_runtime_lock=lock_path.name,source_runtime_lock_sha256=sha(lock_path))
    (root/"manifest.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding="utf-8")
    # SPDX-style inventory with observed package metadata, not a legal clearance.
    sbom={"bomFormat":"CycloneDX","specVersion":"1.5","version":1,"components":[{"type":"library","name":p["name"],"version":p["version"],"hashes":[{"alg":"SHA-256","content":p["sha256"]}],"properties":[{"name":"aether:license-disposition","value":"review-required"},{"name":"aether:wheel","value":p["filename"]}]} for p in packages]}
    (root/"sbom.cdx.json").write_text(json.dumps(sbom,indent=2),encoding="utf-8")
    verify(root)
def verify(root):
    manifest=json.loads((root/"manifest.json").read_text(encoding="utf-8"))
    if manifest["schema"]!="aether.wheelhouse/v1" or manifest["environment"]!=environment():raise ValueError("wheelhouse OS/ABI mismatch")
    if sha(root/"requirements.lock")!=manifest["lock_sha256"]:raise ValueError("lock hash mismatch")
    expected={p["filename"]:p for p in manifest["packages"]}
    if set(expected)!={p.name for p in root.glob("*.whl")}:raise ValueError("unexpected or missing wheel")
    for name,p in expected.items():
        path=root/name
        if Path(name).name!=name or path.is_symlink() or sha(path)!=p["sha256"]:raise ValueError("wheel hash mismatch: "+name)
    for p in manifest["packages"]:
        for n in p.get("notice_copies",[]):
            target=root/n["file"]
            if not target.resolve().is_relative_to(root.resolve()) or target.is_symlink() or sha(target)!=n["sha256"]:raise ValueError("notice integrity mismatch")
    print("Verified",len(expected),"wheel hashes and recorded notice copies for",environment())
def main():
    parser=argparse.ArgumentParser();parser.add_argument("action",choices=["prepare","verify"]);parser.add_argument("path",type=Path);args=parser.parse_args()
    if sys.version_info[:2] not in ((3,11),(3,12)):raise SystemExit("Python 3.11 or 3.12 required")
    root=args.path.resolve()
    (prepare if args.action=="prepare" else verify)(root)
if __name__=="__main__":main()
