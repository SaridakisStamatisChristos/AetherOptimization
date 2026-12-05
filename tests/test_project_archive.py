import io
import zipfile
import pytest
from aetheroptimization import solve
from aetheroptimization.gallery import load_example
from aetheroptimization.project import pack_run,unpack_run,ProjectStore

def test_archive_recovery(tmp_path):
    p=load_example("F01-production");r=solve(p)
    raw=pack_run(p,r)
    q,s=unpack_run(raw)
    assert q.model_hash==p.model_hash and s==r
    store=ProjectStore(tmp_path/"local project α")
    store.save_result(p,r)
    (store.root/"runs"/"interrupted").mkdir()
    recovered=store.recover()
    assert len(recovered["committed"])==1 and len(recovered["rejected"])==1

def test_archive_path_traversal():
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,"w") as z:
        z.writestr("../escape","bad")
        z.writestr("model.json","{}")
        z.writestr("result.json","{}")
    with pytest.raises(ValueError):unpack_run(stream.getvalue())
