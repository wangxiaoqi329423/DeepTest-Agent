import importlib
import pytest

subject_0 = importlib.import_module('example')
if subject_0.__file__ != '/work/source/example.py':
    raise ImportError('模块路径冲突：' + str(subject_0.__file__))


def test_m0_001_mean():
    assert getattr(subject_0, 'mean')(*[[1, 2, 3]], **{}) == 2


def test_m0_002_mean():
    assert getattr(subject_0, 'mean')(*[[10, 20, 30]], **{}) == 20


def test_m0_003_normalize_spaces():
    assert getattr(subject_0, 'normalize_spaces')(*['  hello   world  '], **{}) == 'hello world'


def test_m0_004_normalize_spaces():
    assert getattr(subject_0, 'normalize_spaces')(*['hello world'], **{}) == 'hello world'


def test_m0_005_unique_in_order():
    assert getattr(subject_0, 'unique_in_order')(*[[3, 1, 2, 2, 1]], **{}) == [1, 2, 3]


def test_m0_006_unique_in_order():
    assert getattr(subject_0, 'unique_in_order')(*[[5, 4, 6]], **{}) == [4, 5, 6]


def test_m0_007_mean():
    assert getattr(subject_0, 'mean')(*[[1.2, 2.3]], **{}) == 1.75


def test_m0_008_mean():
    with pytest.raises(ValueError):
        getattr(subject_0, 'mean')(*[[]], **{})


def test_m0_009_normalize_spaces():
    assert getattr(subject_0, 'normalize_spaces')(*['\\t hello \\n world  '], **{}) == 'hello world'


def test_m0_010_unique_in_order():
    assert getattr(subject_0, 'unique_in_order')(*[[3, 1, 2, 1]], **{}) == [3, 1, 2]
