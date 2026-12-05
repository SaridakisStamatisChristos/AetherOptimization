"""Prepare or verify a native, hashed, offline installation bundle."""
import argparse
import email
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import zipfile

ROOT=Path(__file__).resolve().parents[1]
def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()
def inspect(wheel):
    with zipfile.ZipFile(wheel) as z:
        names=[n for n in z.namelist() if n.endswith(".dist-info/METADATA")]
        if len(names)!=1:raise ValueError("ambiguous wheel metadata")
        m=email.message_from_bytes(z.read(names[0]))
        if not m.get("Name") or not m.get("Version"):raise ValueError("missing package metadata")
        licenses=[n for n in z.namelist() if ".dist-info/licenses/" in n or n.lower().endswith(("/license","/license.txt","/license.md","/copying"))]
        return dict(name=m["Name"],version=m["Version"],license_expression=m.get("License-Expression"),license=m.get("License"),license_classifiers=[v for v in m.get_all("Classifier",[]) if v.startswith("License ::")],license_files=licenses,project_urls=m.get_all("Project-URL",[]),filename=wheel.name,sha256=sha(wheel))
def environment():return dict(platform=platform.system(),machine=platform.machine(),python=".".join(map(str,sys.version_info[:2])))
def prepare(root):
    root.mkdir(parents=True,exist_ok=False)
    subprocess.run([sys.executable,"-m","pip","download","--only-binary=:all:","--dest",str(root),"-r",str(ROOT/"requirements-runtime.txt")],check=True)
    subprocess.run([sys.executable,"-m","pip","wheel","--no-deps","--wheel-dir",str(root),str(ROOT)],check=True)
    packages=[inspect(p) for p in sorted(root.glob("*.whl"))]
    names=[p["name"].lower().replace("_","-") for p in packages]
    if len(set(names))!=len(names) or "aetheroptimization" not in names:raise ValueError("ambiguous or missing application wheel")
    lock="".join(p["name"]+"=="+p["version"]+" --hash=sha256:"+p["sha256"]+"\n" for p in packages)
    (root/"requirements.lock").write_text(lock,encoding="utf-8")
    manifest=dict(schema="aether.wheelhouse/v1",environment=environment(),packages=packages,lock_sha256=sha(root/"requirements.lock"))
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
    print("Verified",len(expected),"wheel hashes for",environment())
def main():
    parser=argparse.ArgumentParser();parser.add_argument("action",choices=["prepare","verify"]);parser.add_argument("path",type=Path);args=parser.parse_args()
    if sys.version_info[:2] not in ((3,11),(3,12)):raise SystemExit("Python 3.11 or 3.12 required")
    root=args.path.resolve()
    (prepare if args.action=="prepare" else verify)(root)
if __name__=="__main__":main()
