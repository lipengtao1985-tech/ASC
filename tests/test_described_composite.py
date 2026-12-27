from unittest_compat import Raises

from described_composite import described_params
from cube_3nm_recipe import checked_params, DEFAULTS


ENGLISH = """1. Cube-shaped TiB₂ nanoparticle
Construct an atomistic model of a copper matrix composite containing a cube-shaped TiB2 nanoparticle and an edge dislocation.
1. Construct a single-crystal FCC Cu matrix with a lattice constant of 3.615 Å and approximate simulation cell dimensions of 306 × 354 × 187 Å. Set the crystallographic orientations as x ∥ [-1 2 -1], y ∥ [-1 0 1], and z ∥ [1 1 1].
2. Introduce an edge dislocation on the (111) slip plane using the dislocation line direction and Burgers vector of the original pure Cu reference model. Save the resulting Cu matrix as matrix.
3. Independently construct a hexagonal AlB2-type TiB2 crystal with space group P6/mmm and lattice parameters a = 3.03 Å and c = 3.23 Å.
4. Replicate the TiB2 crystal and perform three-dimensional box-shaped cropping to obtain a cubic nanoparticle with an edge length of 60 Å. Name the particle cube_particle and preserve its original crystal structure and prescribed orientation.
5. Remove the Cu atoms occupying the corresponding cubic region and embed the TiB2 nanoparticle into the Cu matrix. Position the geometric center of the particle on the (111) slip plane at a distance of 160.5 Å from the initial dislocation line.
9. Save all construction parameters and execution records without performing energy minimization.
"""


def test_english_cube_description_uses_requested_edge():
    params = described_params(ENGLISH)
    assert params['shape'] == 'cube'
    assert params['edge'] == 60
    assert (params['repeat_x'], params['repeat_y'], params['repeat_z']) == (69, 138, 30)
    assert params['offset_y'] == 160.5
    assert params['cu_a'] == 3.615
    assert params['tib2_a'] == 3.03
    assert params['tib2_c'] == 3.23
    checked_params(params)


def test_unrelated_and_replacement_requests_are_not_compiled():
    assert described_params('帮我生成一颗Au球形') is None
    assert described_params('基于此前已成功构建的Cu–TiB₂球形颗粒工程，将TiB₂颗粒替换为边长60 Å的正四面体颗粒。') is None


def test_edge_length_without_of_is_not_silently_defaulted():
    params = described_params(
        'Create a static Cu matrix with an edge dislocation and an embedded TiB2 cube nanoparticle. '
        'Edge length 60 Angstrom. Clearance 2 Angstrom.'
    )
    assert params['edge'] == 60
    assert params['clearance'] == 2
    assert params['repeat_x'] == DEFAULTS['repeat_x']
    checked_params(params)


def test_chinese_matrix_repeats_are_applied_and_core_fits():
    params = described_params(
        '从零构建含刃型位错的铜基体，嵌入边长8Å的TiB2立方颗粒，界面间隙2Å。'
        '基体重复约10×20×8个常规晶胞。'
    )
    assert params['edge'] == 8
    assert params['clearance'] == 2
    assert (params['repeat_x'], params['repeat_y'], params['repeat_z']) == (10, 20, 8)
    assert params['core_y'] != DEFAULTS['core_y']
    assert params['core_z'] != DEFAULTS['core_z']
    assert params['offset_y'] != DEFAULTS['offset_y']
    checked_params(params)


def test_english_matrix_repeats_are_applied():
    params = described_params(
        'Create a static Cu matrix with an edge dislocation and an embedded TiB2 cube nanoparticle. '
        'Edge length of 8 Angstrom. Clearance of 2 Angstrom. Matrix repeats 10 x 20 x 8.'
    )
    assert (params['repeat_x'], params['repeat_y'], params['repeat_z']) == (10, 20, 8)
    assert params['edge'] == 8
    checked_params(params)


def test_simulation_cell_size_refits_core_instead_of_failing():
    params = described_params(
        'Create a static Cu matrix with an edge dislocation and an embedded TiB2 cube nanoparticle. '
        'Edge length of 8 Angstrom. Clearance of 2 Angstrom. '
        'Simulation cell 44.3 x 51.1 x 50.1 A.'
    )
    assert (params['repeat_x'], params['repeat_y'], params['repeat_z']) == (10, 20, 8)
    checked_params(params)


def test_mentioned_edge_that_cannot_be_parsed_raises():
    with Raises(ValueError, match='边长'):
        described_params(
            '从零构建含刃型位错的铜基体，嵌入边长未知的TiB2立方颗粒，界面间隙2Å。'
        )


def test_mentioned_repeats_that_cannot_be_parsed_raises():
    with Raises(ValueError, match='基体尺寸|重复'):
        described_params(
            'Create a static Cu matrix with an edge dislocation and an embedded TiB2 cube nanoparticle. '
            'Edge length of 8 Angstrom. Clearance of 2 Angstrom. Matrix repeats something reasonable.'
        )

def load_tests(loader, tests, pattern):
    import sys
    from unittest_compat import function_suite
    tests.addTests(function_suite(sys.modules[__name__]))
    return tests
