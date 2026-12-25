"""Clarification gates for underspecified modeling requests."""
import re


def _named_enough(query):
    lower = query.lower()
    named = sum(1 for word in ('pymatgen', 'atomman', 'atomsk', 'lammps') if word in lower)
    if re.search(r'\bASE\b|使用\s*ASE|用\s*ASE', query):
        named += 1
    return named >= 3 or '混合调用' in query


def underspecified_nanowire_error(query):
    """Return a clear error message, or None."""
    if not re.search(r'纳米线|nanowire', query, re.I):
        return None
    if _named_enough(query):
        return None
    has_diam = re.search(r'直径|半径|diameter|radius', query, re.I)
    has_len = re.search(r'长度|length|轴向重复', query, re.I)
    if has_diam and has_len:
        return None
    missing = []
    if not has_diam:
        missing.append('直径或半径（Å）')
    if not has_len:
        missing.append('轴向长度（Å）或轴向晶胞重复数')
    return (
        '纳米线请求缺少关键尺寸：'
        + '、'.join(missing)
        + '。请补充后再建模；不会擅自填默认直径/长度冒充完成。'
    )


def underspecified_monopoly_error(query):
    """Single-element nano-polycrystal without box/grains must not invent sizes."""
    if not re.search(r'纳米多晶|多晶体', query):
        return None
    if re.search(r'polycrystal_cnt|双相|碳管|碳纳米管', query):
        return None
    if _named_enough(query):
        return None
    if re.search(r'加入|插入|嵌入|并在.+中加入', query):
        return None
    has_box = re.search(
        r'模拟盒|盒子|盒尺寸|box|\d+\s*[×xX]\s*\d+\s*[×xX]\s*\d+',
        query,
        re.I,
    )
    has_grains = re.search(
        r'晶粒(?:数|数目|数量)?\s*(?:为|是|=|：|:)?\s*\d+|\d+\s*个晶粒|grains\s*=?\s*\d+',
        query,
        re.I,
    )
    if has_box and has_grains:
        return None
    missing = []
    if not has_box:
        missing.append('模拟盒尺寸（Å）')
    if not has_grains:
        missing.append('晶粒数')
    return (
        '单质纳米多晶请求缺少：'
        + '、'.join(missing)
        + '。请补充后再建模；不会用示例默认盒长/晶粒数冒充已按你的尺寸完成。'
        '若要做 Fe/Cu 双相嵌碳管，请改用已支持的 polycrystal_cnt 分步说明。'
    )

