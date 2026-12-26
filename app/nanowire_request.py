"""Deterministic cylindrical nanowire plans from stated diameter and length.

The local model previously filled a lattice constant that was not written in the
request, and validation then failed with an internal source error. This compiler
uses only the stated sizes, plus a lattice constant written by the user or the
verified material table already used by the built-in adapters.
"""
import math
import re

NUMBER = r"\d+(?:\.\d+)?"
UNIT = r"(Å|埃|nm|纳米|A)?"

CN_ELEMENTS = {
    "铜": "Cu",
    "金": "Au",
    "铝": "Al",
    "镍": "Ni",
    "铁": "Fe",
    "铂": "Pt",
    "银": "Ag",
    "硅": "Si",
}


def _scale(value, unit):
    number = float(value)
    if unit in ("nm", "纳米"):
        return number * 10.0
    return number


def _named_enough(query):
    lower = query.lower()
    named = sum(1 for word in ("pymatgen", "atomman", "atomsk", "lammps") if word in lower)
    if re.search(r"\bASE\b|使用\s*ASE|用\s*ASE", query):
        named += 1
    return named >= 3 or "混合调用" in query


def _element(query):
    found = []
    for name, symbol in CN_ELEMENTS.items():
        if re.search(name + r"\s*(?:的)?\s*纳米线", query) or re.search(r"纳米线.{0,6}" + name, query):
            found.append(symbol)
    from material_operations import MATERIALS
    symbols = set(MATERIALS) | {"Pt", "Ag", "Pd", "W", "Mo", "Ti", "Mg", "Zn", "Co", "Cr", "V", "Nb", "Ta"}
    for symbol in re.findall(r"(?<![A-Za-z])([A-Z][a-z]?)(?![a-z])", query):
        if symbol in symbols:
            found.append(symbol)
    uniq = list(dict.fromkeys(found))
    if len(uniq) == 1:
        return uniq[0]
    return None


def _measure(query, labels):
    pattern = r"(?:" + labels + r")\s*(?:为|是|=|：|:)?\s*(" + NUMBER + r")\s*" + UNIT
    match = re.search(pattern, query, re.I)
    if not match:
        return None
    return _scale(match.group(1), match.group(2))


def compile_nanowire(query):
    """Return (plan, requirements, repairs), or None if this is not a sized nanowire request."""
    if not re.search(r"纳米线|nanowire", query, re.I):
        return None
    if re.search(r"碳纳米管|碳管|nanotube", query, re.I):
        return None
    if _named_enough(query):
        return None
    if re.search(r"多晶|界面|嵌入|插入|加入|位错|孪晶|空位|层错|晶界|石墨烯", query):
        return None

    diameter = _measure(query, r"直径|diameter")
    radius = _measure(query, r"半径|radius")
    if diameter is not None and radius is not None and not math.isclose(diameter / 2.0, radius, rel_tol=1e-6, abs_tol=1e-6):
        raise ValueError("纳米线同时给出的直径和半径不一致，请核对后再建模。")
    if radius is None and diameter is not None:
        radius = diameter / 2.0
    length = _measure(query, r"(?:轴向)?长度|length")
    axial = re.search(r"轴向(?:晶胞)?重复(?:数)?\s*(?:为|是|=|：|:)?\s*(\d+)", query)
    if radius is None or (length is None and axial is None):
        return None

    element = _element(query)
    if element is None:
        raise ValueError("纳米线请求没有识别到单一元素。请写明元素，例如铜纳米线，并给出直径或半径和轴向长度。")

    from material_operations import MATERIALS
    lattice = None
    a = None
    stated_a = re.search(r"(?:晶格常数|晶格参数|a\s*=)\s*(" + NUMBER + r")", query, re.I)
    stated_lattice = re.search(r"\b(FCC|BCC|HCP|diamond|sc)\b", query, re.I)
    if stated_a:
        a = float(stated_a.group(1))
    if stated_lattice:
        lattice = stated_lattice.group(1).lower()
    assumptions = []
    if element in MATERIALS:
        table_lattice, table_a = MATERIALS[element]
        if lattice is None:
            lattice = table_lattice
        if a is None:
            a = table_a
            assumptions.append(f"{element} 晶格常数未在原文写出，采用软件已验证材料表：{lattice}，a={a:g} Å。")
    if a is None or lattice is None:
        raise ValueError(
            f"{element} 纳米线缺少晶格常数或晶格类型，且软件没有该元素的已验证晶格表。"
            "请补充晶格类型和晶格常数（Å）后再建模；不会擅自填写晶格常数冒充完成。"
        )
    if lattice == "hcp":
        raise ValueError("当前纳米线确定性流程只处理立方晶胞。六方晶格请补充可执行的分步说明。")

    if radius <= 0 or (length is not None and length <= 0):
        raise ValueError("纳米线的直径、半径和长度必须为正数。")

    transverse = math.floor((2.0 * radius) / a) + 1
    while transverse * a / 2.0 <= radius + 1e-9:
        transverse += 1
    if axial is not None:
        nz = int(axial.group(1))
        if nz < 1:
            raise ValueError("轴向晶胞重复数必须是正整数。")
    else:
        nz = max(1, int(round(length / a)))
    if transverse > 300 or nz > 300:
        raise ValueError("纳米线尺寸对应的晶胞重复数超出当前上限。")

    actual_length = nz * a
    if length is not None and not math.isclose(actual_length, length, rel_tol=0, abs_tol=0.05):
        assumptions.append(
            f"轴向长度按完整常规晶胞取整：请求 {length:g} Å，实际晶胞长度 {actual_length:g} Å（{nz} 个晶胞）。"
        )

    name = element + "_nanowire"
    operations = [
        dict(
            op="ase_crystal",
            target="new",
            name=name,
            params=dict(element=element, lattice=lattice, a=a, repeat=[transverse, transverse, nz], periodic=False),
        ),
        dict(
            op="crop_region",
            target=name,
            params=dict(shape="cylinder", keep="inside", radius=radius, axis="z"),
        ),
        dict(op="export", target="all", params=dict(format="xyz")),
    ]
    plan = dict(
        route="tools",
        summary=(
            f"按原文尺寸确定性构建 {element} 圆柱纳米线：半径 {radius:g} Å，"
            f"横向重复 {transverse}×{transverse}，轴向 {nz} 个常规晶胞。不经本地模型补写尺寸。"
        ),
        operations=operations,
        questions=[],
        assumptions=assumptions,
        decomposition=[],
    )
    requirements = [
        dict(kind="operation", source_index=0, quote=query[:500], op=op["op"], target=op["target"], params=op["params"], origin="nanowire_compiler")
        for op in operations
    ]
    return plan, requirements, []
