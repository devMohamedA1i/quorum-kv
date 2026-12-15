from dist_quorum_kv import QuorumKV
from dist_quorum_kv.cli import main


def test_write_read_and_repair():
    kv = QuorumKV(["n1", "n2", "n3", "n4", "n5"], n=3, r=2, w=2)
    result = kv.write("k", "v1")
    assert result["ok"] is True
    pref = result["pref"]
    # simulate losing the updated copy on one primary, read still repairs it
    del kv.store[pref[0]]["k"]
    read = kv.read("k")
    assert read["value"] == "v1"
    assert pref[0] in read["repaired"]
    assert kv.store[pref[0]]["k"]["value"] == "v1"


def test_quorum_failure_without_sloppy():
    from dist_quorum_kv import preference_list

    kv = QuorumKV(["n1", "n2", "n3", "n4", "n5"], n=3, r=2, w=2)
    kv.write("k", "v1")
    kv.set_down(*preference_list("k2", kv.nodes)[:2])
    assert kv.write("k2", "v2")["ok"] is False
    kv2 = QuorumKV(["n1", "n2", "n3", "n4", "n5"], n=3, r=2, w=2)
    kv2.write("k", "v1")
    kv2.set_down(*preference_list("k", kv2.nodes)[:2])
    assert kv2.read("k")["ok"] is False


def test_sloppy_quorum_fallback():
    from dist_quorum_kv import preference_list

    kv = QuorumKV(["n1", "n2", "n3", "n4", "n5"], n=3, r=2, w=2, sloppy=True)
    primaries = preference_list("k", kv.nodes)[:3]
    kv.set_down(primaries[0], primaries[1])
    result = kv.write("k", "v")
    assert result["ok"] is True
    assert any(node not in primaries for node in result["written"])


def test_cli(capsys):
    assert main(["--json"]) == 0
    assert '"write"' in capsys.readouterr().out
