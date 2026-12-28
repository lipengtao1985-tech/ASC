"""Deterministic search and integration of built-in ASC example modeling frameworks.

A framework is the reusable skeleton of an example: ordered structure steps,
tool roles, and parameter roles. Numeric defaults are never silently treated
as the user's requested sizes.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

from model_recipes import BY_ID, MODELS, new_steps

NUMBER = r"\d+(?:\.\d+)?"
UNIT = r"(Å|埃|nm|纳米|A)?"

CN_ELEMENTS = {
    "铜": "Cu", "金": "Au", "铝": "Al", "镍": "Ni", "铁": "Fe", "铂": "Pt",
    "银": "Ag", "硅": "Si", "镁": "Mg", "钛": "Ti", "钨": "W", "钼": "Mo",
}

CAPABILITY_TAGS = {
    "nanowire": {"query": r"纳米线|nanowire", "ids": ("wire", "cavs_mg_nanowire"), "tokens": ("纳米线", "nanowire", "圆柱")},
    "sphere": {"query": r"球形|纳米颗粒|nanoparticle|sphere", "ids": ("sphere", "io_atomsk_si_sphere", "io_lmp_sphere"), "tokens": ("球形", "纳米颗粒", "sphere")},
    "void": {"query": r"孔洞|空腔|void|球形孔", "ids": ("void",), "tokens": ("孔洞", "void")},
    "poly": {"query": r"多晶|voronoi|polycrystal", "ids": ("poly", "columnar", "bicrystal", "io_atomsk_polyx"), "tokens": ("多晶", "晶粒", "voronoi", "polycrystal")},
    "twin": {"query": r"孪晶|twin", "ids": ("official_twin",), "tokens": ("孪晶", "twin", "镜像")},
    "edge": {"query": r"刃型位错|位错对|edge.?dislocation|异号位错|位错", "ids": ("edge", "cavs_al_edge"), "tokens": ("刃型", "位错", "dislocation", "edge")},
    "screw": {"query": r"螺型位错|screw.?dislocation", "ids": ("screw",), "tokens": ("螺型", "screw")},
    "vacancy": {"query": r"空位|vacancy", "ids": ("vacancy", "cavs_cu_vacancy", "io_atomsk_vacancy", "io_am_vacancy"), "tokens": ("空位", "vacancy")},
    "interstitial": {"query": r"间隙原子|interstitial", "ids": ("interstitial", "cavs_cu_interstitial"), "tokens": ("间隙", "interstitial")},
    "graphene": {"query": r"石墨烯|graphene", "ids": ("graphene", "io_ase_graphene"), "tokens": ("石墨烯", "graphene")},
    "nanotube": {"query": r"碳纳米管|纳米管|nanotube", "ids": ("nanotube", "io_atomsk_cnt", "io_ase_nanotube"), "tokens": ("纳米管", "nanotube", "碳管")},
    "slab": {"query": r"薄膜|自由表面|\\bslab\\b", "ids": ("slab", "io_ase_fcc111", "io_pmg_slab111"), "tokens": ("薄膜", "slab")},
    "alloy": {"query": r"固溶|合金|alloy|置换", "ids": ("alloy",), "tokens": ("固溶", "合金", "alloy")},
    "gb": {"query": r"晶界|grain.?boundary|STGB|Sigma|Σ\d", "ids": ("bicrystal", "cavs_al_sigma5", "cavs_fe_stgb", "cavs_al_gb_research", "cavs_mg_gb"), "tokens": ("晶界", "boundary", "sigma", "stgb")},
    "strain": {"query": r"拉伸|压缩|应变|tension|compression|strain", "ids": ("strain", "cavs_al_tension", "cavs_al_compression", "cavs_mg_tension"), "tokens": ("拉伸", "压缩", "应变", "tension", "compression")},
    "dislocation": {"query": r"位错|dislocation|刃型|螺型|edge.?disloc|screw.?disloc", "ids": ("edge", "cavs_al_edge", "io_atomsk_al_edge", "io_atomsk_al_screw", "io_am_al_edge", "io_am_al_screw"), "tokens": ("位错", "刃型", "螺型", "dislocation")},
    "stacking": {"query": r"层错|stacking.?fault|ISF", "ids": ("fault", "cavs_al_stacking", "cavs_ni_isf", "io_atomsk_stacking"), "tokens": ("层错", "stacking", "isf")},
    "bilayer": {"query": r"双层|bilayer|异质结", "ids": ("bilayer", "cavs_ni_al_bilayer", "io_pmg_interface", "io_atomsk_cuta"), "tokens": ("双层", "bilayer")},
    "pillar": {"query": r"纳米柱|pillar|阵列", "ids": ("official_box_pillar", "official_cylinder_pillar", "official_box_array", "official_cylinder_array"), "tokens": ("纳米柱", "pillar", "阵列")},
    "unitcell": {"query": r"晶胞|unit.?cell|原胞", "ids": ("unitcell", "cavs_al_cell", "io_ase_bulk_cu", "io_pmg_spacegroup_cu", "io_lmp_fcc_box", "io_atomsk_orient"), "tokens": ("晶胞", "unitcell")},
}

TOOL_ROLE_ATOMSK = "Atomsk：按阶段构建几何晶体并写出检查点"
TOOL_ROLE_CHECK = "ASC：结构检查（原子数/元素/晶胞），不做能量弛豫"
TOOL_ROLE_EXPORT = "ASC：导出选定格式"
SIZE_KEYS = {"nx", "ny", "nz", "lx", "ly", "lz", "radius", "grains", "number", "percent", "epsilon", "vacuum", "inner"}
_INDEX = None


def _scale(value, unit):
    number = float(value)
    if unit in ("nm", "纳米"):
        return number * 10.0
    return number


def _terms(text):
    text = text.lower()
    words = set(re.findall(r"[a-z_]{2,}", text))
    for segment in re.findall(r'[\u4e00-\u9fff]+', text):
        words.update(segment[i:i + 2] for i in range(max(0, len(segment) - 1)))
        if len(segment) == 1:
            words.add(segment)
    for name, symbol in CN_ELEMENTS.items():
        if name in text:
            words.add(symbol.lower())
            words.add(name)
    return words


def _allow_example_defaults(query):
    return bool(re.search(r"按(?:例子|示例|教程|官网|CAVS)|使用默认|沿用默认|教程尺寸|例子默认", query, re.I))


def _detected_capabilities(query):
    found = []
    for name, spec in CAPABILITY_TAGS.items():
        if re.search(spec['query'], query, re.I):
            found.append(name)
    # Prefer screw over generic edge when both patterns hit
    if "screw" in found and "edge" in found and not re.search(r"刃型", query):
        if not re.search(r"位错对|edge", query, re.I):
            found = [c for c in found if c != "edge"]
    return found


def _detected_elements(query):
    found = []
    for name, symbol in CN_ELEMENTS.items():
        if name in query:
            found.append(symbol)
    from material_operations import MATERIALS
    symbols = set(MATERIALS) | {"Pt", "Ag", "Pd", "W", "Mo", "Ti", "Mg", "Zn", "Co", "Cr", "V", "Nb", "Ta", "Al", "Ni", "Cu", "Au", "Fe", "Si"}
    for symbol in re.findall(r"(?<![A-Za-z])([A-Z][a-z]?)(?![a-z])", query):
        if symbol in symbols:
            found.append(symbol)
    return list(dict.fromkeys(found))


def _tool_role(stage_key, category):
    if stage_key == "high_order_build":
        return "ASC/NumPy：生成原子结构与 LAMMPS 输入脚本"
    if stage_key == "molsim_build":
        return "ASC/NumPy：生成分子模拟原子结构与 LAMMPS 输入脚本"
    if stage_key == "classic_build":
        return "ASC：Python 构建结构、LAMMPS 模拟与 OVITO 分析"
    if stage_key == "check":
        return TOOL_ROLE_CHECK
    if stage_key == "export":
        return TOOL_ROLE_EXPORT
    return TOOL_ROLE_ATOMSK


def framework_card(model):
    mid = model["id"]
    try:
        live = new_steps(mid)
    except Exception:
        live = []
    stages = []
    search_parts = [mid, model.get("title") or "", model.get("category") or "", model.get("summary") or "", model.get("caution") or ""]
    for s in live:
        fields = []
        for f in s.get("fields") or []:
            fields.append({
                "key": f["key"],
                "label": f.get("label") or f["key"],
                "kind": f.get("kind") or "text",
                "role": f.get("label") or f["key"],
                "has_default": "default" in f or f["key"] in (s.get("params") or {}),
            })
            search_parts.append(f.get("label") or "")
            search_parts.append(f["key"])
        stages.append({
            "key": s["key"],
            "title": s.get("title") or s["key"],
            "description": s.get("description") or "",
            "tool_role": _tool_role(s["key"], model.get("category") or ""),
            "params": fields,
        })
        search_parts.append(s.get("title") or "")
        search_parts.append(s.get("description") or "")
        search_parts.append(s["key"])
    blob = " ".join(search_parts)
    return {
        "id": mid,
        "title": model.get("title") or mid,
        "category": model.get("category") or "",
        "summary": model.get("summary") or "",
        "caution": model.get("caution") or "",
        "stages": stages,
        "stage_keys": [s["key"] for s in stages],
        "search_blob": blob,
        "terms": _terms(blob),
    }


def index(refresh=False):
    global _INDEX
    if _INDEX is not None and not refresh:
        return _INDEX
    cards = [framework_card(model) for model in MODELS]
    _INDEX = cards
    return cards


def search(query, limit=5, min_score=0.08):
    """Rank example frameworks for a new modeling request. Deterministic."""
    if not isinstance(query, str) or not query.strip():
        return []
    wanted = _terms(query)
    caps = _detected_capabilities(query)
    elements = {e.lower() for e in _detected_elements(query)}
    from lammps_classic_examples import BY_ID as CLASSIC_BY_ID, resolve as resolve_classic
    normalized = query.strip().casefold()
    exact = resolve_classic(query.strip())
    ranked = []
    from lammps_high_order_examples import relevant_to_query
    include_high_order = relevant_to_query(query)
    from lammps_molsim_examples import relevant_to_query as relevant_to_molsim
    include_molsim = relevant_to_molsim(query)
    for card in index():
        if card["id"].startswith("ho_") and not include_high_order:
            continue
        if card["id"].startswith("ms_") and not include_molsim:
            continue
        overlap = len(wanted & card['terms']) / max(1, len(wanted | card['terms']))
        score = overlap
        for cap in caps:
            spec = CAPABILITY_TAGS[cap]
            if card["id"] in spec["ids"]:
                score += 0.45
            elif any(tok.lower() in card['search_blob'].lower() for tok in spec['tokens']):
                score += 0.12
        # Element affinity from id/title only — not generic field help text like "如 Cu 或 Mg".
        title_l = (card.get("title") or "").lower()
        id_parts = set(card["id"].lower().replace("-", "_").split("_"))
        for el in elements:
            if el in id_parts or re.search(r"(?<![a-z])" + re.escape(el) + r"(?![a-z0-9])", title_l):
                score += 0.35
        # Penalize material-specific examples that conflict with the requested element.
        material_prefix = {
            "cavs_mg": "mg", "cavs_al": "al", "cavs_cu": "cu", "cavs_ni": "ni", "cavs_fe": "fe",
            "io_atomsk_al": "al", "io_atomsk_fe": "fe", "io_atomsk_si": "si",
            "io_am_al": "al",
        }
        for prefix, el in material_prefix.items():
            if card["id"].startswith(prefix) and elements and el not in elements:
                score -= 0.55
        # Catch io_*_<element>_... / cavs_* patterns such as io_atomsk_al_edge.
        id_l = card["id"].lower()
        for part in id_l.replace("-", "_").split("_"):
            if part in {"al", "mg", "cu", "ni", "fe", "si", "w", "au", "ag"} and elements and part not in elements:
                if id_l.startswith(("cavs_", "io_", "official_")):
                    score -= 0.35
                    break
        if card["id"].startswith(("cavs_", "official_")) and caps:
            score += 0.05
        if card["id"] in {"unitcell", "single"} and caps and not set(caps) <= {"unitcell"}:
            score -= 0.25
        if card["id"] in CLASSIC_BY_ID:
            title = CLASSIC_BY_ID[card["id"]]["title"].casefold()
            if card["id"] == exact or normalized == title or normalized == card["title"].casefold():
                score += 2.0
            elif not any(word in normalized for word in ("经典", "进阶", "lammps", "ovito")):
                # Preserve the ranking of the original modeling library for general requests.
                score *= 0.5
        if score < min_score:
            continue
        ranked.append({
            **card,
            "score": round(score, 4),
            "matched_capabilities": caps,
            "matched_elements": _detected_elements(query),
        })
    ranked.sort(key=lambda c: (-c["score"], c["id"]))
    chosen = ranked[:limit]
    # When the query asks for multiple capabilities, keep a preferred example for each.
    if len(caps) >= 2:
        have = {c["id"] for c in chosen}
        for cap in caps:
            if cap == "unitcell":
                continue
            preferred = CAPABILITY_TAGS[cap]["ids"]
            if any(cid in have for cid in preferred):
                continue
            for card in ranked:
                if card["id"] in preferred and card["id"] not in have:
                    chosen.append(card)
                    have.add(card["id"])
                    break
        chosen.sort(key=lambda c: (-c["score"], c["id"]))
    from lammps_high_order_examples import exact_matches
    exact = exact_matches(query)
    if exact:
        preferred = [dict(card, score=10.0, matched_capabilities=caps,
                          matched_elements=_detected_elements(query))
                     for card in index() if card["id"] in exact]
        chosen = (preferred + [c for c in chosen if c["id"] not in exact])[:max(limit, len(preferred))]
    from lammps_molsim_examples import exact_matches as exact_molsim
    exact_ms = exact_molsim(query)
    if exact_ms:
        preferred_ms = [dict(card, score=10.0, matched_capabilities=caps,
                             matched_elements=_detected_elements(query))
                        for card in index() if card["id"] in exact_ms]
        chosen = (preferred_ms + [c for c in chosen if c["id"] not in exact_ms])[:max(limit, len(preferred_ms))]
    return chosen

def _measure(query, labels):
    match = re.search(r"(?:" + labels + r")\s*(?:为|是|=|：|:)?\s*(" + NUMBER + r")\s*" + UNIT, query, re.I)
    if not match:
        return None
    return _scale(match.group(1), match.group(2))


def _repeat_triplet(query):
    match = re.search(r"(\d+)\s*[x×*]\s*(\d+)\s*[x×*]\s*(\d+)", query, re.I)
    if match:
        return tuple(int(x) for x in match.groups())
    named = {}
    for axis, key in (("x", "nx"), ("y", "ny"), ("z", "nz")):
        m = re.search(rf"(?:{key}|{axis}\s*方向(?:复制|重复)(?:数)?)\s*(?:为|是|=|：|:)?\s*(\d+)", query, re.I)
        if m:
            named[key] = int(m.group(1))
    if len(named) == 3:
        return named["nx"], named["ny"], named["nz"]
    return None

def _bind_params(query, card):
    """Map user-stated values onto framework parameter roles. No invention."""
    bindings = {}
    elements = _detected_elements(query)
    lattice = None
    m_lat = re.search(r"\b(FCC|BCC|HCP|diamond|sc|rocksalt|perovskite)\b", query, re.I)
    if m_lat:
        lattice = m_lat.group(1).lower()
    stated_a = _measure(query, r"晶格常数|晶格参数|(?<![A-Za-z])a")
    radius = _measure(query, r"半径|radius")
    diameter = _measure(query, r"直径|diameter")
    if radius is None and diameter is not None:
        radius = diameter / 2.0
    vacuum = _measure(query, r"真空|vacuum")
    grains = None
    m_g = re.search(r"晶粒(?:数|数目|数量)?\s*(?:为|是|=|：|:)?\s*(\d+)|(\d+)\s*个晶粒|grains\s*=?\s*(\d+)", query, re.I)
    if m_g:
        grains = int(next(g for g in m_g.groups() if g))
    number = None
    m_vac_n = re.search(r"(\d+)\s*个空位|空位(?:数|数量|数目)?\s*(?:为|是|=|：|:)?\s*(\d+)", query)
    if m_vac_n:
        number = int(next(g for g in m_vac_n.groups() if g))
    repeats = _repeat_triplet(query)
    box = None
    m_box = re.search(r"(?:模拟盒|盒子|盒尺寸|box)[^\d]{0,12}(" + NUMBER + r")\s*[×xX]\s*(" + NUMBER + r")\s*[×xX]\s*(" + NUMBER + r")", query, re.I)
    if m_box:
        box = tuple(_scale(m_box.group(i), None) for i in range(1, 4))
    epsilon = _measure(query, r"应变|epsilon|ε")
    percent = _measure(query, r"浓度|百分比|percent|at\s*%")

    for stage in card["stages"]:
        vals = {}
        keys = {p["key"] for p in stage["params"]}
        if "species" in keys and len(elements) == 1:
            vals["species"] = elements[0]
        if "lattice" in keys and lattice:
            vals["lattice"] = lattice
        if "a" in keys and stated_a is not None:
            vals["a"] = stated_a
        if "radius" in keys and radius is not None:
            vals["radius"] = radius
        if "vacuum" in keys and vacuum is not None:
            vals["vacuum"] = vacuum
        if "grains" in keys and grains is not None:
            vals["grains"] = grains
        if "number" in keys and number is not None:
            vals["number"] = number
        if repeats and {"nx", "ny", "nz"} <= keys:
            vals["nx"], vals["ny"], vals["nz"] = repeats
        if box and {"lx", "ly", "lz"} <= keys:
            vals["lx"], vals["ly"], vals["lz"] = box
        if "epsilon" in keys and epsilon is not None:
            vals["epsilon"] = epsilon
        if "percent" in keys and percent is not None:
            vals["percent"] = percent
        if "solute" in keys and len(elements) >= 2:
            vals["solute"] = elements[1]
            if "species" in keys:
                vals["species"] = elements[0]
        if vals:
            bindings[stage["key"]] = vals
    return bindings


def _critical_questions(query, card, bindings):
    """Ask for missing critical geometry/composition; never invent them."""
    questions = []
    caps = set(card.get("matched_capabilities") or _detected_capabilities(query))
    stage_keys = set(card["stage_keys"])
    elements = _detected_elements(query)
    allow_defaults = _allow_example_defaults(query)

    def bound(stage, key):
        return key in (bindings.get(stage) or {})

    if not elements and any(p["key"] == "species" for s in card["stages"] for p in s["params"]):
        questions.append("请写明材料/元素（例如 Cu、Al、Mg），不会擅自指定元素冒充完成。")

    if allow_defaults:
        return questions

    if "nanowire" in caps or ("shape" in stage_keys and card["id"] in {"wire", "cavs_mg_nanowire"}):
        if not bound("shape", "radius") and _measure(query, r"半径|直径|radius|diameter") is None:
            questions.append("纳米线缺少半径或直径（Å）；不会用例子默认半径冒充你的尺寸。")
        if _repeat_triplet(query) is None and _measure(query, r"(?:轴向)?长度|length") is None:
            questions.append("纳米线缺少轴向长度（Å）或晶胞重复数；不会用例子默认扩胞冒充完成。")

    if card["id"] == "sphere" and not bound("shape", "radius"):
        questions.append("球形颗粒缺少半径（Å）；不会用例子默认半径冒充完成。")

    if "poly" in caps and card["id"] in {"poly", "columnar"}:
        if not bound("grains", "grains"):
            questions.append("多晶缺少晶粒数；不会用例子默认晶粒数冒充完成。")
        if not bound("grains", "lx"):
            questions.append("多晶缺少模拟盒尺寸（Å）；不会用例子默认盒长冒充完成。")

    if "vacancy" in caps and "vacancy" in stage_keys and not bound("vacancy", "number"):
        questions.append("空位请求未给出删除数量；请写明空位个数，不会擅自填数量。")

    if "twin" in caps and card["id"] == "official_twin":
        if _repeat_triplet(query) is None:
            questions.append("孪晶请求未给出扩胞重复数（如 3×8×3）；不会用教程默认扩胞冒充你的尺寸。若要沿用教程尺寸请写明「按例子默认」。")

    if "edge" in caps and card["id"] in {"edge", "cavs_al_edge"}:
        if _repeat_triplet(query) is None:
            questions.append("位错超胞未给出扩胞重复数；不会用例子默认尺寸冒充完成。若要沿用例子默认请写明「按例子默认」。")

    return questions


def integrate(query, hits=None):
    """Select and merge frameworks for the current task."""
    hits = list(hits if hits is not None else search(query))
    from lammps_high_order_examples import exact_matches
    exact = exact_matches(query)
    if exact and hits and hits[0]["id"] in exact:
        hits = hits[:1]
    from lammps_molsim_examples import exact_matches as exact_molsim
    exact_ms = exact_molsim(query)
    if exact_ms and hits and hits[0]["id"] in exact_ms:
        hits = hits[:1]
    caps = _detected_capabilities(query)
    if not hits:
        return {
            "mode": "no_match",
            "capabilities": caps,
            "selected": [],
            "integrated_steps": [],
            "bindings": {},
            "questions": [],
            "reason": "已有例子中未检索到足够相似的建模框架。",
        }

    primary = hits[0]
    if primary["id"] in BY_ID and BY_ID[primary["id"]].get("execution_mode") == "lammps_classic":
        caps = []
    primary_caps = set()
    for cap, spec in CAPABILITY_TAGS.items():
        if cap not in caps:
            continue
        if primary["id"] in spec["ids"] or any(tok.lower() in primary["search_blob"].lower() for tok in spec["tokens"]):
            primary_caps.add(cap)
    uncovered = [c for c in caps if c not in primary_caps and c not in {"unitcell"}]
    secondary = []
    if len(caps) >= 2 and uncovered:
        for card in hits[1:]:
            for cap in list(uncovered):
                spec = CAPABILITY_TAGS[cap]
                if card["id"] in spec["ids"]:
                    secondary.append(card)
                    uncovered = [c for c in uncovered if c != cap]
                    break
        seen = {primary["id"]} | {s["id"] for s in secondary}
        # If a capability was crowded out of the top hits, pull its preferred card.
        if uncovered:
            pool = hits if len(hits) >= 20 else search(query, limit=20)
            for cap in list(uncovered):
                preferred = CAPABILITY_TAGS[cap]["ids"]
                for card in pool:
                    if card["id"] in preferred and card["id"] not in seen:
                        secondary.append(card)
                        seen.add(card["id"])
                        uncovered = [c for c in uncovered if c != cap]
                        break
        uniq = []
        seen2 = {primary["id"]}
        for s in secondary:
            if s["id"] not in seen2:
                uniq.append(s)
                seen2.add(s["id"])
        secondary = uniq

    secondary = [c for c in secondary
                 if BY_ID.get(c["id"], {}).get("execution_mode") != "lammps_classic"]
    selected = [primary] + secondary
    integrated_steps = []
    for card in selected:
        for stage in card["stages"]:
            integrated_steps.append({
                "source_example": card["id"],
                "source_title": card["title"],
                "key": stage["key"],
                "title": stage["title"],
                "description": stage["description"],
                "tool_role": stage["tool_role"],
                "params": stage["params"],
            })

    mode = "compose" if secondary else "single"
    bindings = {}
    questions = []
    for card in selected:
        card = {**card, "matched_capabilities": caps}
        b = _bind_params(query, card)
        bindings[card["id"]] = b
        questions.extend(_critical_questions(query, card, b))
    questions = list(dict.fromkeys(questions))

    return {
        "mode": mode,
        "capabilities": caps,
        "selected": [{"id": c["id"], "title": c["title"], "score": c.get("score"), "category": c["category"], "stage_keys": c["stage_keys"]} for c in selected],
        "integrated_steps": integrated_steps,
        "bindings": bindings,
        "questions": questions,
        "reason": (
            "检索到多个互补例子，已按结构步骤/工具分工/参数角色整合。"
            if mode == "compose"
            else ("检索到最接近的例子框架：%s（%s）。" % (primary["title"], primary["id"]))
        ),
    }


def _apply_material_table(species, params, assumptions):
    from material_operations import MATERIALS
    if species in MATERIALS:
        lattice, a = MATERIALS[species]
        if "lattice" not in params:
            params["lattice"] = lattice
            assumptions.append(f"{species} 晶格类型未在原文写出，采用软件已验证材料表：{lattice}。")
        if "a" not in params:
            params["a"] = a
            assumptions.append(f"{species} 晶格常数未在原文写出，采用软件已验证材料表：a={a:g} Å。")


def _named_multi_tool(query):
    lower = query.lower()
    named = sum(1 for word in ("pymatgen", "atomman", "atomsk", "lammps") if word in lower)
    if re.search(r"\bASE\b|使用\s*ASE|用\s*ASE", query):
        named += 1
    return named >= 3 or "混合调用" in query


def compile_from_frameworks(query, project=None):
    """If examples cover the task, return an executable ai-plan record; else None.

    Raises ValueError when examples match but critical parameters are missing.
    """
    if _named_multi_tool(query):
        # Still record search for audit, but do not own execution.
        hits = search(query)
        integration = integrate(query, hits)
        if project is not None:
            _write_search(project, hits, integration)
        return None

    hits = search(query)
    integration = integrate(query, hits)
    if project is not None:
        _write_search(project, hits, integration)

    if integration["mode"] == "no_match":
        return None
    if integration["questions"]:
        raise ValueError(
            "已在例子中检索到建模框架（"
            + "、".join(s["id"] for s in integration["selected"])
            + "），但关键参数不足："
            + "；".join(integration["questions"])
        )

    if integration["mode"] == "single":
        return _compile_single(query, integration, hits[0])
    return _compile_compose(query, integration, hits)


def _write_search(project, hits, integration):
    Path(project).mkdir(parents=True, exist_ok=True)
    payload = {
        "hits": [{"id": h["id"], "title": h["title"], "score": h["score"], "stage_keys": h["stage_keys"]} for h in hits],
        "integration": {
            "mode": integration["mode"],
            "capabilities": integration["capabilities"],
            "selected": integration["selected"],
            "bindings": integration["bindings"],
            "questions": integration["questions"],
            "reason": integration["reason"],
        },
        "integrated_steps": integration["integrated_steps"],
    }
    (Path(project) / "example-framework-search.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def _compile_single(query, integration, card):
    route = card["id"]
    if route not in BY_ID:
        return None
    steps_template = new_steps(route)
    bound = integration["bindings"].get(route) or {}
    assumptions = [integration["reason"], "结构步骤框架来自例子 %s。" % route]
    decomposition = [
        f"{i+1}. [{stage['tool_role']}] {stage['title']}（参数角色：{', '.join(p['key'] for p in stage['params']) or '无'}）"
        for i, stage in enumerate(card["stages"])
    ]
    plan_steps = {}
    for stage in steps_template:
        values = dict(bound.get(stage["key"]) or {})
        if stage["key"] == "cell" and "species" in values:
            _apply_material_table(values["species"], values, assumptions)
        if stage["key"] == "expand" and "nx" not in values:
            length = _measure(query, r"(?:轴向)?长度|length")
            a = (bound.get("cell") or {}).get("a")
            if a is None and "species" in (bound.get("cell") or {}):
                from material_operations import MATERIALS
                sp = bound["cell"]["species"]
                if sp in MATERIALS:
                    a = MATERIALS[sp][1]
            if length is not None and a:
                values["nz"] = max(1, int(round(length / float(a))))
                radius = (bound.get("shape") or {}).get("radius")
                if radius is not None:
                    transverse = int(math.floor((2.0 * radius) / float(a))) + 1
                    while transverse * float(a) / 2.0 <= radius + 1e-9:
                        transverse += 1
                    values["nx"] = values["ny"] = transverse
                assumptions.append("轴向长度 %g Å 按 a=%g Å 换算为 nz=%s。" % (length, float(a), values.get("nz")))
        plan_steps[stage["key"]] = values

    for stage in steps_template:
        plan_steps.setdefault(stage["key"], {})

    allow_defaults = _allow_example_defaults(query)
    missing_sizes = []
    for stage in steps_template:
        key = stage["key"]
        defaults = stage.get("params") or {}
        overrides = plan_steps[key]
        for param_key, default in defaults.items():
            if param_key in overrides:
                continue
            if param_key in SIZE_KEYS:
                if allow_defaults:
                    overrides[param_key] = default
                    assumptions.append(f"{key}.{param_key} 按用户声明沿用例子默认值 {default}。")
                elif param_key == "vacuum":
                    overrides[param_key] = default
                    assumptions.append(f"{key}.{param_key} 未在原文给出，沿用例子框架的隔离真空 {default} Å；这不是用户指定的模型尺寸。")
                else:
                    missing_sizes.append(f"{key}.{param_key}")
                    continue
            else:
                overrides[param_key] = default
        plan_steps[key] = overrides

    if route == "sphere":
        radius = (plan_steps.get("shape") or {}).get("radius")
        a = (plan_steps.get("cell") or {}).get("a")
        expand = plan_steps.get("expand") or {}
        if radius is not None and a and any(k in missing_sizes for k in ("expand.nx", "expand.ny", "expand.nz")):
            repeats = int(math.floor((2.0 * float(radius)) / float(a))) + 1
            while repeats * float(a) / 2.0 <= float(radius) + 1e-9:
                repeats += 1
            for key in ("nx", "ny", "nz"):
                if f"expand.{key}" in missing_sizes:
                    expand[key] = repeats
                    missing_sizes = [m for m in missing_sizes if m != f"expand.{key}"]
            plan_steps["expand"] = expand
            assumptions.append("球形颗粒的扩胞按半径 %g Å 和 a=%g Å 取 %s×%s×%s，使球能放入盒子；这不是例子里的默认扩胞。" % (float(radius), float(a), expand.get("nx"), expand.get("ny"), expand.get("nz")))

    if missing_sizes:
        raise ValueError(
            "已在例子中检索到建模框架（%s），但关键尺寸未给出：%s。请补充这些尺寸，或写明「按例子默认」。不会用例子默认尺寸冒充完成。"
            % (route, "、".join(missing_sizes))
        )

    plan = {
        "route": route,
        "summary": "先检索例子建模框架并适配：%s。按框架步骤构建，不绕开已有例子另起流程。" % card["title"],
        "steps": plan_steps,
        "decomposition": decomposition,
        "assumptions": assumptions,
        "questions": [],
    }
    from ai_planner import normalize_inactive, validate_plan
    normalize_inactive(plan)
    validate_plan(plan)
    return {
        "plan": plan,
        "model": None,
        "status": "ready",
        "example": {"route": route, "reason": integration["reason"], "method": "example_framework_search"},
        "example_frameworks": integration,
    }



MODIFICATION_KEYS = {
    "shape", "cavs_cylinder", "vacuum_xy", "vacuum_xyz", "vacuum_z",
    "dislocation", "cavs_edge_pair", "wrap", "vacancy", "interstitial",
    "alloy", "strain", "fault", "crack", "loop", "clean", "cavs_clean",
    "monolayer",
}
DISLOCATION_KEYS = {"dislocation", "cavs_edge_pair", "fault", "loop"}


def _card_position(query, card_id):
    positions = []
    for spec in CAPABILITY_TAGS.values():
        if card_id not in spec["ids"]:
            continue
        match = re.search(spec["query"], query, re.I)
        if match:
            positions.append(match.start())
    return min(positions) if positions else 10**9


def _step_map(model_id):
    return {step["key"]: step for step in new_steps(model_id)}


def _compose_sequence(query, selected):
    ordered = sorted(selected, key=lambda card: (_card_position(query, card["id"]), selected.index(card)))
    first_id = ordered[0]["id"]
    sequence = []
    for step in new_steps(first_id):
        if step["key"] in {"check", "export"}:
            continue
        sequence.append({"model_id": first_id, "step": step})

    unsupported = []
    for card in ordered[1:]:
        model_id = card["id"]
        later = new_steps(model_id)
        has_orient = any(item["step"]["key"] == "orient" for item in sequence)
        needs_orient = any(step["key"] == "orient" for step in later) and any(step["key"] in DISLOCATION_KEYS for step in later)
        if needs_orient and not has_orient:
            orient = next(step for step in later if step["key"] == "orient")
            insert_at = next((i for i, item in enumerate(sequence) if item["step"]["key"] == "expand"), len(sequence))
            sequence.insert(insert_at, {"model_id": model_id, "step": orient})
        for step in later:
            key = step["key"]
            if key in {"cell", "orient", "expand", "check", "export"}:
                continue
            if key not in MODIFICATION_KEYS:
                unsupported.append(f"{model_id}:{key}")
                continue
            if any(item["step"]["key"] == key for item in sequence):
                continue
            sequence.append({"model_id": model_id, "step": step})
        if any(step["key"] in DISLOCATION_KEYS for step in later) and not any(item["step"]["key"] == "wrap" for item in sequence):
            wrap = next((step for step in later if step["key"] == "wrap"), None)
            if wrap is not None:
                sequence.append({"model_id": model_id, "step": wrap})

    export_source = first_id
    export = next((step for step in new_steps(export_source) if step["key"] == "export"), None)
    if export is not None:
        sequence.append({"model_id": export_source, "step": export})
    return ordered, sequence, unsupported


def _apply_bindings(query, sequence, integration):
    assumptions = []
    missing = []
    allow_defaults = _allow_example_defaults(query)
    elements = _detected_elements(query)
    length = _measure(query, r"(?:轴向)?长度|length")
    repeats = _repeat_triplet(query)
    for item in sequence:
        step = item["step"]
        source = item["model_id"]
        params = dict(step.get("params") or {})
        bound = (integration["bindings"].get(source) or {}).get(step["key"]) or {}
        params.update(bound)
        if step["key"] == "cell":
            if len(elements) == 1:
                params["species"] = elements[0]
            if "species" in params:
                _apply_material_table(params["species"], params, assumptions)
        if step["key"] == "expand" and repeats:
            params["nx"], params["ny"], params["nz"] = repeats
        if step["key"] == "expand" and not repeats and length is not None and "nz" not in bound:
            a = None
            for other in sequence:
                if other["step"]["key"] == "cell":
                    a = (other["step"].get("params") or {}).get("a")
            if a:
                params["nz"] = max(1, int(round(length / float(a))))
                assumptions.append("轴向长度 %g Å 按 a=%g Å 换算为 nz=%s。" % (length, float(a), params["nz"]))
        defaults = step.get("params") or {}
        for param_key, default in defaults.items():
            if param_key in bound or (step["key"] == "expand" and repeats and param_key in {"nx", "ny", "nz"}):
                continue
            if step["key"] == "expand" and param_key == "nz" and not repeats and length is not None:
                continue
            if param_key in params and params[param_key] != default:
                continue
            if param_key not in SIZE_KEYS:
                params.setdefault(param_key, default)
                continue
            if param_key in bound:
                continue
            if allow_defaults:
                params[param_key] = default
                assumptions.append(f"{step['key']}.{param_key} 按用户声明沿用例子默认值 {default}。")
            elif param_key == "vacuum":
                params[param_key] = default
                assumptions.append(f"{step['key']}.{param_key} 未在原文给出，沿用例子框架的隔离真空 {default} Å；这不是用户指定的模型尺寸。")
            elif param_key in params and step["key"] == "expand" and not repeats and length is not None and param_key in {"nx", "ny"}:
                # transverse repeats may be derived below for a cylinder
                pass
            else:
                # keep default only if it was already replaced by a derived value
                if param_key not in bound and not (step["key"] == "cell" and param_key in {"a", "c"}):
                    if not (step["key"] == "expand" and length is not None and param_key == "nz"):
                        missing.append(f"{source}:{step['key']}.{param_key}")
        step["params"] = params

    # Cylinder transverse repeats from stated radius, matching the single-wire compiler.
    radius = None
    for item in sequence:
        if item["step"]["key"] in {"shape", "cavs_cylinder"}:
            radius = (item["step"].get("params") or {}).get("radius")
    if radius is not None and not repeats:
        for item in sequence:
            if item["step"]["key"] != "expand":
                continue
            a = None
            for other in sequence:
                if other["step"]["key"] == "cell":
                    a = (other["step"].get("params") or {}).get("a")
            if not a:
                continue
            transverse = int(math.floor((2.0 * float(radius)) / float(a))) + 1
            while transverse * float(a) / 2.0 <= float(radius) + 1e-9:
                transverse += 1
            params = item["step"]["params"]
            if "nx" not in ((integration["bindings"].get(item["model_id"]) or {}).get("expand") or {}):
                params["nx"] = transverse
                missing = [m for m in missing if not m.endswith("expand.nx")]
            if "ny" not in ((integration["bindings"].get(item["model_id"]) or {}).get("expand") or {}):
                params["ny"] = transverse
                missing = [m for m in missing if not m.endswith("expand.ny")]
            assumptions.append("横向重复按半径 %g Å 和 a=%g Å 取 nx=ny=%s，使圆柱能放入盒子。" % (float(radius), float(a), transverse))
    return assumptions, list(dict.fromkeys(missing))


def _commands_from_sequence(sequence):
    import numpy as np
    from model_recipes import build_command

    built = []
    commands = []
    files = []
    last_output = None
    for item in sequence:
        from copy import deepcopy
        step = deepcopy(item["step"])
        step["params"] = dict(step.get("params") or {})
        built.append(step)
        if len(built) >= 2:
            prev = built[-2]
            if not prev.get("summary"):
                prev["summary"] = {
                    "count": 1000000,
                    "cell": np.diag([1000.0, 1000.0, 1000.0]).tolist(),
                    "species": ["Cu"],
                }
            if not prev.get("output"):
                prev["output"] = last_output
        if step["key"] == "check":
            step["output"] = last_output
            continue
        suffix = step["params"].get("format", "lmp") if step["key"] == "export" else "cfg"
        output = "step_%02d_%s.%s" % (len(commands) + 1, step["key"], suffix)
        args, generated = build_command(item["model_id"], built, len(built) - 1, output)
        for name, content in generated.items():
            files.append({"name": name, "text": content})
        if not args:
            step["output"] = last_output
            continue
        inputs = []
        for arg in args:
            if arg == output:
                continue
            if re.search(r"\.[A-Za-z][A-Za-z0-9]*$", str(arg)) and arg not in inputs:
                inputs.append(arg)
        commands.append({
            "title": "%s · %s" % (item["model_id"], step["title"]),
            "argv": [str(a) for a in args],
            "inputs": inputs,
            "outputs": [{"name": output, "kind": "structure", "atoms": 0}],
        })
        step["output"] = output
        last_output = output
    return commands, files


def _compile_compose(query, integration, hits):
    selected = integration["selected"]
    primary_id = selected[0]["id"]
    primary_keys = set(selected[0]["stage_keys"])
    caps = set(integration["capabilities"])
    coverage = True
    for cap in caps:
        ids = CAPABILITY_TAGS[cap]["ids"]
        if primary_id in ids:
            continue
        needed = None
        for h in hits:
            if h["id"] in ids:
                needed = set(h["stage_keys"]) - {"check", "export", "cell", "expand", "orient", "wrap", "clean"}
                break
        if needed and not needed.issubset(primary_keys):
            coverage = False
            break
    if coverage:
        card = next(h for h in hits if h["id"] == primary_id)
        single_integration = {
            **integration,
            "mode": "single",
            "bindings": {primary_id: integration["bindings"].get(primary_id, {})},
            "selected": [selected[0]],
        }
        return _compile_single(query, single_integration, card)

    ordered, sequence, unsupported = _compose_sequence(query, selected)
    if unsupported:
        raise ValueError(
            "已在例子中检索并整合多个建模框架（"
            + " + ".join(card["id"] for card in ordered)
            + "），但这些步骤不能按先后顺序接到同一结构上："
            + "、".join(unsupported)
            + "。没有生成合并结果，也不会把未完成的整合说成已经完成。"
        )

    assumptions, missing = _apply_bindings(query, sequence, integration)
    if missing and not _allow_example_defaults(query):
        raise ValueError(
            "已在例子中检索并整合多个建模框架（"
            + " + ".join(card["id"] for card in ordered)
            + "），但关键尺寸未给出："
            + "、".join(missing)
            + "。请补充这些尺寸，或写明「按例子默认」。不会用例子默认尺寸冒充完成。"
        )

    commands, files = _commands_from_sequence(sequence)
    decomposition = []
    for i, item in enumerate(sequence, 1):
        decomposition.append(
            "%d. 来自 %s：%s / %s" % (i, item["model_id"], item["step"].get("title") or item["step"]["key"], item["step"]["key"])
        )
    assumptions = [
        "检索到多个互补例子，已按任务中的先后顺序整合为一条可执行命令流程："
        + " + ".join(card["id"] for card in ordered)
        + "。",
        *assumptions,
    ]
    plan = {
        "route": "commands",
        "summary": "先检索例子建模框架，再按顺序整合并生成可执行步骤："
        + " + ".join(card["id"] for card in ordered)
        + "。",
        "assumptions": assumptions,
        "questions": [],
        "files": files,
        "commands": commands,
    }
    from command_plan import validate
    validate(plan)
    return {
        "plan": plan,
        "model": None,
        "status": "ready",
        "example": {
            "route": "commands",
            "reason": integration["reason"],
            "method": "example_framework_search",
            "sources": [card["id"] for card in ordered],
        },
        "example_frameworks": integration,
    }
