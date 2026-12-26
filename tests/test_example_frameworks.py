
import json
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))

from example_frameworks import search, integrate, compile_from_frameworks


def test_search_prefers_cu_wire_not_mg_for_copper_nanowire():
    hits = search("铜纳米线 直径10Å 长度40Å")
    assert hits
    assert hits[0]["id"] == "wire"
    assert hits[0]["score"] >= hits[1]["score"]


def test_search_twin_and_vacancy():
    twin = search("按例子默认做一个铜的孪晶")
    assert twin and twin[0]["id"] == "official_twin"
    vac = search("Cu 空位 超胞 4×4×4 删除1个空位")
    assert vac and vac[0]["id"] in {"cavs_cu_vacancy", "vacancy"}


def test_underspecified_nanowire_asks():
    with pytest.raises(ValueError) as exc:
        compile_from_frameworks("铜纳米线")
    msg = str(exc.value)
    assert "半径" in msg or "直径" in msg
    assert "长度" in msg or "重复" in msg


def test_compile_sized_copper_nanowire(tmp_path):
    result = compile_from_frameworks("铜纳米线 直径10Å 长度40Å", project=tmp_path)
    assert result is not None
    assert result["plan"]["route"] == "wire"
    assert result["example"]["method"] == "example_framework_search"
    assert (tmp_path / "example-framework-search.json").is_file()
    shape = result["plan"]["steps"]["shape"]
    assert abs(float(shape["radius"]) - 5.0) < 1e-6


def test_compile_twin_with_explicit_defaults(tmp_path):
    result = compile_from_frameworks("按例子默认做一个铜的孪晶", project=tmp_path)
    assert result["plan"]["route"] == "official_twin"
    assert result["plan"]["steps"]["cell"]["species"] == "Cu"


def test_compile_al_edge(tmp_path):
    result = compile_from_frameworks("铝FCC刃型位错 扩胞 6×6×6", project=tmp_path)
    assert result["plan"]["route"] in {"cavs_al_edge", "edge"}
    expand = result["plan"]["steps"]["expand"]
    assert [expand["nx"], expand["ny"], expand["nz"]] == [6, 6, 6]


def test_compose_dislocation_and_nanowire():
    hits = search("先建铜刃型位错再裁成半径8Å长度30Å纳米线 扩胞5×5×5")
    integ = integrate("先建铜刃型位错再裁成半径8Å长度30Å纳米线 扩胞5×5×5", hits)
    assert integ["mode"] == "compose"
    assert len(integ["selected"]) >= 2
    ids = {s["id"] for s in integ["selected"]}
    assert ids & {"wire", "cavs_mg_nanowire"} or "wire" in ids or any("nanowire" in i or i == "wire" for i in ids)
    assert ids & {"edge", "cavs_al_edge"}
    with pytest.raises(ValueError) as exc:
        compile_from_frameworks("先建铜刃型位错再裁成半径8Å长度30Å纳米线 扩胞5×5×5")
    assert "整合" in str(exc.value) or "多个建模框架" in str(exc.value)


def test_dispatcher_uses_frameworks(tmp_path):
    from task_dispatcher import generate
    out = generate({"query": "铜纳米线 直径10Å 长度40Å", "model": ""}, tmp_path)
    assert out["plan"]["route"] == "wire"
    assert out.get("example", {}).get("method") == "example_framework_search"


def test_dispatcher_asks_when_underspecified(tmp_path):
    from task_dispatcher import generate
    with pytest.raises(ValueError) as exc:
        generate({"query": "铜纳米线", "model": ""}, tmp_path)
    assert "半径" in str(exc.value) or "直径" in str(exc.value)
