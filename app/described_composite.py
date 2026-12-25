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


def described_params(query):
    """Return recipe parameters for a supported static composite description, else None."""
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

    cu_a = _number(r'(?:lattice constant of|晶格常数(?:为)?)\s*([0-9]+(?:\.[0-9]+)?)\s*A', text)
    if cu_a is not None:
        params['cu_a'] = cu_a
    tib_a = _number(r'\ba\s*=\s*([0-9]+(?:\.[0-9]+)?)\s*A', text)
    tib_c = _number(r'\bc\s*=\s*([0-9]+(?:\.[0-9]+)?)\s*A', text)
    if tib_a is not None:
        params['tib2_a'] = tib_a
    if tib_c is not None:
        params['tib2_c'] = tib_c

    edge = _number(r'(?:edge length of|边长(?:为)?)\s*([0-9]+(?:\.[0-9]+)?)\s*A', text)
    if edge is None and shapes[0] != 'cube':
        edge = _number(r'(?:diameter of|直径(?:为)?)\s*([0-9]+(?:\.[0-9]+)?)\s*A', text)
    if edge is not None:
        params['edge'] = edge
    height = _number(r'(?:height of|thickness of|高度(?:为)?|厚度(?:为)?)\s*([0-9]+(?:\.[0-9]+)?)\s*A', text)
    if height is not None:
        params['height'] = height

    offset = _number(r'(?:distance of|距离(?:为)?)\s*([0-9]+(?:\.[0-9]+)?)\s*A\s*(?:from the initial dislocation|from the dislocation)', text)
    if offset is None:
        offset = _number(r'距(?:离)?(?:初始)?位错(?:线)?\s*([0-9]+(?:\.[0-9]+)?)\s*A', text)
    if offset is not None:
        params['offset_y'] = offset

    clearance = _number(r'(?:clearance|interface gap|界面间隙)(?: of|为)?\s*([0-9]+(?:\.[0-9]+)?)\s*A', text)
    if clearance is not None:
        params['clearance'] = clearance

    cell = re.search(r'([0-9]+(?:\.[0-9]+)?)\s*x\s*([0-9]+(?:\.[0-9]+)?)\s*x\s*([0-9]+(?:\.[0-9]+)?)\s*A', text, re.I)
    if cell:
        lengths = [float(cell.group(i)) for i in (1, 2, 3)]
        a = params['cu_a']
        spacings = (a * sqrt(6) / 2, a / sqrt(2), a * sqrt(3))
        repeats = [round(length / spacing) for length, spacing in zip(lengths, spacings)]
        rebuilt = [repeat * spacing for repeat, spacing in zip(repeats, spacings)]
        if any(abs(got - want) > 1.5 for got, want in zip(rebuilt, lengths)):
            return None
        params['repeat_x'], params['repeat_y'], params['repeat_z'] = repeats
    return params
