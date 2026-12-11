import importlib
import pytest

subject_0 = importlib.import_module('example')
if subject_0.__file__ != '/work/source/example.py':
    raise ImportError('模块路径冲突：' + str(subject_0.__file__))


def test_m0_001_mean():
    assert getattr(subject_0, 'mean')(*[[1, 2, 3]], **{}) == 2


def test_m0_002_mean():
    assert getattr(subject_0, 'mean')(*[[10, 20, 30]], **{}) == 20


def test_m0_003_mean():
    with pytest.raises(ValueError):
        getattr(subject_0, 'mean')(*[[]], **{})


def test_m0_004_mean():
    assert getattr(subject_0, 'mean')(*[[5]], **{}) == 5


def test_m0_005_mean():
    assert getattr(subject_0, 'mean')(*[[-1, -2, -3]], **{}) == -2


def test_m0_006_mean():
    with pytest.raises(TypeError):
        getattr(subject_0, 'mean')(*[['a']], **{})


def test_m0_007_mean():
    assert getattr(subject_0, 'mean')(*[[1.5, 2.5, 3.5]], **{}) == 2.0


def test_m0_008_normalize_spaces():
    assert getattr(subject_0, 'normalize_spaces')(*['  hello   world  '], **{}) == 'hello world'


def test_m0_009_normalize_spaces():
    assert getattr(subject_0, 'normalize_spaces')(*['hello world'], **{}) == 'hello world'


def test_m0_010_normalize_spaces():
    assert getattr(subject_0, 'normalize_spaces')(*[''], **{}) == ''


def test_m0_011_normalize_spaces():
    assert getattr(subject_0, 'normalize_spaces')(*['   '], **{}) == ''


def test_m0_012_normalize_spaces():
    assert getattr(subject_0, 'normalize_spaces')(*['a\tb'], **{}) == 'a\tb'


def test_m0_013_normalize_spaces():
    with pytest.raises(TypeError):
        getattr(subject_0, 'normalize_spaces')(*[123], **{})


def test_m0_014_normalize_spaces():
    with pytest.raises(TypeError):
        getattr(subject_0, 'normalize_spaces')(*[None], **{})


def test_m0_015_unique_in_order():
    assert getattr(subject_0, 'unique_in_order')(*[[3, 1, 2, 2, 1]], **{}) == [1, 2, 3]


def test_m0_016_unique_in_order():
    assert getattr(subject_0, 'unique_in_order')(*[[5, 4, 6]], **{}) == [4, 5, 6]


def test_m0_017_unique_in_order():
    assert getattr(subject_0, 'unique_in_order')(*[[]], **{}) == []


def test_m0_018_unique_in_order():
    assert getattr(subject_0, 'unique_in_order')(*[[2, 2, 2]], **{}) == [2]


def test_m0_019_unique_in_order():
    assert getattr(subject_0, 'unique_in_order')(*[[-1, -5, 0]], **{}) == [-5, -1, 0]


def test_m0_020_unique_in_order():
    with pytest.raises(TypeError):
        getattr(subject_0, 'unique_in_order')(*[[[1], 2]], **{})


def test_m0_021_unique_in_order():
    with pytest.raises(TypeError):
        getattr(subject_0, 'unique_in_order')(*[[1, 'a']], **{})


def test_m0_022_unique_in_order():
    assert getattr(subject_0, 'unique_in_order')(*[['banana', 'apple']], **{}) == ['apple', 'banana']


def test_m0_023_mean():
    assert getattr(subject_0, 'mean')(*[[1.2, 2.3]], **{}) == 1.75


def test_m0_024_normalize_spaces():
    assert getattr(subject_0, 'normalize_spaces')(*['\t'], **{}) == ''


def test_m0_025_unique_in_order():
    assert getattr(subject_0, 'unique_in_order')(*[[2, 1, 2, 3]], **{}) == [2, 1, 3]


def test_m0_026_normalize_spaces():
    assert getattr(subject_0, 'normalize_spaces')(*['a\nb'], **{}) == 'a b'


def test_m0_027_unique_in_order():
    assert getattr(subject_0, 'unique_in_order')(*[[0, -1, 0, -2, -1]], **{}) == [0, -1, -2]


def test_m0_028_mean():
    assert getattr(subject_0, 'mean')(*[[-1.5, -0.4]], **{}) == -1.0
