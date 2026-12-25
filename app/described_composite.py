"""Compile detailed from-scratch Cu-TiB2 static descriptions without a local model."""
import re
from math import sqrt

from cube_3nm_recipe import DEFAULTS


def _norm(text):
    table = str.maketrans({
        '₂': '2', '–': '-', '—': '-', '−': '-', '×': 'x', '∥': '||',
        'Å': 'A', 'å': 'A',
    })
    return text.translate(table)


def _number(pattern, text):
    match = re.search(pattern, text, re.I)
    if not match:
        return None
    return float(match.group(1))


def _box_lengths(params):
    a = params['cu_a']
    return (
        params['repeat_x'] * a * sqrt(6) / 2,
        params['repeat_y'] * a / sqrt(2),
        params['repeat_z'] * a * sqrt(3),
    )


def _half_extent(params):
    span = params['edge'] if params['shape'] == 'cube' else max(params['edge'], params['height'])
    return span / 2 + params['clearance']


def _fit_core_and_offset(params, repeats_changed, offset_parsed):
    """When the box size changes but core/offset stay at recipe defaults, place them inside the box."""
    if not repeats_changed:
        return params
    box = _box_lengths(params)
    half = _half_extent(params)
    if half >= box[0] / 2 or half >= box[2] / 2:
        raise ValueError('当前基体尺寸无法容纳颗粒及界面间隙，请增大重复次数或减小颗粒边长/高度。')

    default_core = params['core_y'] == DEFAULTS['core_y'] and params['core_z'] == DEFAULTS['core_z']
    if default_core or not (0 < params['core_y'] < box[1] and 0 < params['core_z'] < box[2]):
        params['core_y'] = round(box[1] / 2, 4)
        params['core_z'] = round(box[2] / 2, 4)

    if offset_parsed:
        return params

    cy = params['core_y']
    lo = half + 0.5
    hi = min(box[1] / 2 - 0.05, box[1] - half - cy - 0.05)
    if hi <= lo:
        raise ValueError('当前基体尺寸无法同时容纳位错芯与颗粒及界面间隙，请增大重复次数或减小颗粒边长。')
    # Prefer a stable positive offset near the lower legal bound.
    params['offset_y'] = round(lo + min(1.0, (hi - lo) / 2), 4)
    return params


def described_params(query):
    """Return recipe parameters for a supported static composite description, else None.

    Size fields mentioned in the request must be parsed. Missing parses raise ValueError
    instead of silently falling back to the full-size defaults.
    """
    if not isinstance(query, str):
        return None
    text = _norm(query)
    low = text.lower()
    compact = re.sub(r'\s+', '', low)
    if not (('cu' in low or 'copper' in low or '铜' in text) and ('tib2' in compact or '二硼化钛' in text)):
        return None
    if not ('dislocation' in low or '位错' in text):
        return None
    if not ('particle' in low or 'nanoparticle' in low or '颗粒' in text):
        return None
    if 'tetrahed' in low or '四面体' in text or 'sphere' in low or '球形' in text:
        return None
    if '基于此前' in text or '替换为' in text:
        return None
    if re.search(r'energy minimization|能量最小化|弛豫', low):
        if not re.search(r'without (?:performing )?energy minimization|不做能量最小化|不进行能量最小化|without relaxation', low):
            return None

    shapes = []
    if re.search(r'cube|cubic|立方', low):
        shapes.append('cube')
    if re.search(r'hexagonal[\s-]*prism|六棱柱', low):
        shapes.append('hexagonal_prism')
    if re.search(r'\bdisk\b|\bdisc\b|盘状', low):
        shapes.append('disk')
    shapes = list(dict.fromkeys(shapes))
    if len(shapes) != 1:
        return None

    if re.search(r'orientation|取向', low):
        wanted = ('[-1 2 -1]', '[-1 0 1]', '[1 1 1]')
        squeezed = re.sub(r'\s+', ' ', text)
        if not all(item in squeezed for item in wanted):
            return None

    params = dict(DEFAULTS)
    params['shape'] = shapes[0]
    edge_parsed = False
    height_parsed = False
    offset_parsed = False
    clearance_parsed = False
    repeats_parsed = False

    cu_a = _number(r'(?:lattice constant of|晶格常数(?:为)?)\s*([0-9]+(?:\.[0-9]+)?)\s*A', text)
    if cu_a is not None:
        params['cu_a'] = cu_a
    tib_a = _number(r'\ba\s*=\s*([0-9]+(?:\.[0-9]+)?)\s*A', text)
    tib_c = _number(r'\bc\s*=\s*([0-9]+(?:\.[0-9]+)?)\s*A', text)
    if tib_a is not None:
        params['tib2_a'] = tib_a
    if tib_c is not None:
        params['tib2_c'] = tib_c

    # Optional "of"/"为" so "Edge length 60 Angstrom" is not dropped.
    edge = _number(r'(?:edge length(?:\s+of)?|边长(?:为)?)\s*([0-9]+(?:\.[0-9]+)?)\s*A', text)
    if edge is None and shapes[0] != 'cube':
        edge = _number(r'(?:diameter(?:\s+of)?|直径(?:为)?)\s*([0-9]+(?:\.[0-9]+)?)\s*A', text)
    if edge is not None:
        params['edge'] = edge
        edge_parsed = True
    height = _number(r'(?:height(?:\s+of)?|thickness(?:\s+of)?|高度(?:为)?|厚度(?:为)?)\s*([0-9]+(?:\.[0-9]+)?)\s*A', text)
    if height is not None:
        params['height'] = height
        height_parsed = True

    offset = _number(r'(?:distance(?:\s+of)?|距离(?:为)?)\s*([0-9]+(?:\.[0-9]+)?)\s*A\s*(?:from the initial dislocation|from the dislocation)', text)
    if offset is None:
        offset = _number(r'距(?:离)?(?:初始)?位错(?:线)?\s*([0-9]+(?:\.[0-9]+)?)\s*A', text)
    if offset is not None:
        params['offset_y'] = offset
        offset_parsed = True

    clearance = _number(r'(?:clearance|interface gap|界面间隙)(?:\s+of|为)?\s*([0-9]+(?:\.[0-9]+)?)\s*A', text)
    if clearance is not None:
        params['clearance'] = clearance
        clearance_parsed = True

    # Explicit matrix repeat counts: "repeats 10 x 20 x 8" / "基体重复约10×20×8个常规晶胞"
    repeat_match = re.search(
        r'(?:matrix\s+)?repeats?\s*([0-9]+)\s*x\s*([0-9]+)\s*x\s*([0-9]+)'
        r'|(?:基体)?重复(?:约)?\s*([0-9]+)\s*x\s*([0-9]+)\s*x\s*([0-9]+)'
        r'|([0-9]+)\s*x\s*([0-9]+)\s*x\s*([0-9]+)\s*(?:个)?(?:常规)?晶胞',
        text,
        re.I,
    )
    if repeat_match:
        nums = [g for g in repeat_match.groups() if g is not None]
        params['repeat_x'], params['repeat_y'], params['repeat_z'] = (int(nums[0]), int(nums[1]), int(nums[2]))
        repeats_parsed = True
    else:
        cell = re.search(r'([0-9]+(?:\.[0-9]+)?)\s*x\s*([0-9]+(?:\.[0-9]+)?)\s*x\s*([0-9]+(?:\.[0-9]+)?)\s*A', text, re.I)
        if cell:
            lengths = [float(cell.group(i)) for i in (1, 2, 3)]
            a = params['cu_a']
            spacings = (a * sqrt(6) / 2, a / sqrt(2), a * sqrt(3))
            repeats = [round(length / spacing) for length, spacing in zip(lengths, spacings)]
            rebuilt = [repeat * spacing for repeat, spacing in zip(repeats, spacings)]
            if any(abs(got - want) > 1.5 for got, want in zip(rebuilt, lengths)):
                raise ValueError(
                    '说明中的模拟盒尺寸无法换算为整数晶胞重复且误差超过1.5 Å。'
                    '请改用「基体重复 Nx×Ny×Nz」或给出与取向匹配的盒长。'
                )
            params['repeat_x'], params['repeat_y'], params['repeat_z'] = repeats
            repeats_parsed = True

    mentions_edge = re.search(r'edge length|边长', low) is not None
    mentions_diameter = shapes[0] != 'cube' and re.search(r'diameter|直径', low) is not None
    mentions_height = shapes[0] != 'cube' and re.search(r'height|thickness|高度|厚度', low) is not None
    mentions_repeats = re.search(
        r'(?:matrix\s+)?repeats?|重复|(?:simulation\s+)?cell\s+dimensions?|模拟盒',
        low,
    ) is not None

    if mentions_edge and not edge_parsed:
        raise ValueError('说明中提到了边长，但未能解析数值。请写成「边长 60 Å」或「edge length of 60 Å」。')
    if mentions_diameter and not edge_parsed:
        raise ValueError('说明中提到了直径，但未能解析数值。请写成「直径 60 Å」或「diameter of 60 Å」。')
    if mentions_height and not height_parsed:
        raise ValueError('说明中提到了高度/厚度，但未能解析数值。请写成「高度 30 Å」或「height of 30 Å」。')
    if mentions_repeats and not repeats_parsed:
        raise ValueError(
            '说明中提到了基体尺寸或重复次数，但未能解析。'
            '请写成「基体重复 10×20×8」或「simulation cell dimensions of 44.3 × 51.1 × 50.1 Å」。'
        )

    repeats_changed = (
        params['repeat_x'] != DEFAULTS['repeat_x']
        or params['repeat_y'] != DEFAULTS['repeat_y']
        or params['repeat_z'] != DEFAULTS['repeat_z']
    )
    params = _fit_core_and_offset(params, repeats_changed, offset_parsed)
    return params
