"""Audit exact wheel inventory and retained upstream notices; not legal clearance."""
import json, re, sys
from pathlib import Path
from wheelhouse import verify, sha

FAMILIES = {
    "aetheroptimization":"MIT", "annotated-types":"MIT", "anyio":"MIT",
    "click":"BSD-3-Clause", "contourpy":"BSD-3-Clause", "cycler":"BSD",
    "fastapi":"MIT", "fonttools":"MIT; bundled notices", "h11":"MIT",
    "idna":"BSD-3-Clause", "kiwisolver":"BSD", "matplotlib":"PSF-derived; font notices",
    "numpy":"BSD; native library notices", "packaging":"Apache-2.0 OR BSD-2-Clause",
    "pillow":"MIT-CMU; bundled native notices", "pydantic":"MIT", "pydantic-core":"MIT",
    "pyparsing":"MIT", "python-dateutil":"BSD-3-Clause; bundled notices",
    "scipy":"BSD; native library notices", "starlette":"BSD-3-Clause",
    "threadpoolctl":"BSD-3-Clause", "typing-extensions":"PSF-2.0",
    "typing-inspection":"MIT", "tzdata":"Apache-2.0", "uvicorn":"BSD-3-Clause",
}
def audit(root, output):
    verify(root)
    manifest=json.loads((root/"manifest.json").read_text(encoding="utf-8"))
    packages=manifest["packages"]
    names={re.sub(r"[-_.]+","-",p["name"].lower()) for p in packages}
    if names!=set(FAMILIES) or len(packages)!=len(names):
        raise ValueError("unreviewed or missing dependency: "+str(names^set(FAMILIES)))
    rows=[]
    for p in packages:
        name=re.sub(r"[-_.]+","-",p["name"].lower())
        copied={n["member"]:n for n in p["notice_copies"]}
        if not p["license_files"] or not set(p["license_files"])<=set(copied):
            raise ValueError("missing retained license notice: "+name)
        rows.append(dict(name=name,version=p["version"],sha256=p["sha256"],
            source="current application build" if name=="aetheroptimization" else "upstream package wheel from locked dependency resolution",
            project_urls=p["project_urls"],observed_license_expression=p["license_expression"],
            observed_classifiers=p["license_classifiers"],reviewed_family=FAMILIES[name],
            notices=[copied[n] for n in p["license_files"]],
            bundled_native_or_font_files=p["bundled_native_or_font_files"],
            disposition="MIT application source/wheel" if name=="aetheroptimization" else "unmodified upstream wheel for local installation; public binary redistribution requires separate review"))
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(dict(schema="aether.license-inventory/v1",manifest_sha256=sha(root/"manifest.json"),scope="technical inventory and retention check; not legal clearance",packages=rows),indent=2),encoding="utf-8")
    print("Audited",len(rows),"locked wheel notices")
if __name__=="__main__":
    audit(Path(sys.argv[1]),Path(sys.argv[2]))
