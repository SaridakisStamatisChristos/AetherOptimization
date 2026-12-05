import socket
from aetheroptimization import solve
from aetheroptimization.gallery import load_example
from aetheroptimization.render import figure_bytes

def test_no_outbound_network(monkeypatch):
    def denied(*a,**k):raise AssertionError("outbound network attempted")
    monkeypatch.setattr(socket,"create_connection",denied)
    monkeypatch.setattr(socket.socket,"connect",denied)
    p=load_example("F01-production");r=solve(p)
    assert r["candidate_state"]=="feasible"
    assert figure_bytes(p,r,"solution","png")[0].startswith(b"\x89PNG")
