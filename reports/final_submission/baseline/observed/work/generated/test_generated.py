import importlib
import pytest

subject_0 = importlib.import_module('example')
if subject_0.__file__ != '/work/source/example.py':
    raise ImportError('模块路径冲突：' + str(subject_0.__file__))


def test_m0_001_mean():
    with pytest.raises(ValueError):
        getattr(subject_0, 'mean')(*[[]], **{})


def test_m0_002_mean():
    assert getattr(subject_0, 'mean')(*[[-3]], **{}) == -3


def test_m0_003_mean():
    assert getattr(subject_0, 'mean')(*[[2, 5]], **{}) == 3.5


def test_m0_004_mean():
    assert getattr(subject_0, 'mean')(*[[-4, 0, 4]], **{}) == 0


def test_m0_005_mean():
    with pytest.raises(TypeError):
        getattr(subject_0, 'mean')(*[[1, 'x']], **{})


def test_m0_006_normalize_spaces():
    assert getattr(subject_0, 'normalize_spaces')(*[''], **{}) == ''


def test_m0_007_normalize_spaces():
    assert getattr(subject_0, 'normalize_spaces')(*['甲'], **{}) == '甲'


def test_m0_008_normalize_spaces():
    assert getattr(subject_0, 'normalize_spaces')(*['  '], **{}) == ''


def test_m0_009_normalize_spaces():
    assert getattr(subject_0, 'normalize_spaces')(*[' 甲\t\n乙 '], **{}) == '甲 乙'


def test_m0_010_normalize_spaces():
    with pytest.raises(TypeError):
        getattr(subject_0, 'normalize_spaces')(*[42], **{})


def test_m0_011_unique_in_order():
    assert getattr(subject_0, 'unique_in_order')(*[[]], **{}) == []


def test_m0_012_unique_in_order():
    assert getattr(subject_0, 'unique_in_order')(*[[4]], **{}) == [4]


def test_m0_013_unique_in_order():
    assert getattr(subject_0, 'unique_in_order')(*[[4, 4]], **{}) == [4]


def test_m0_014_unique_in_order():
    assert getattr(subject_0, 'unique_in_order')(*[[4, 2, 4, 1]], **{}) == [4, 2, 1]


def test_m0_015_unique_in_order():
    with pytest.raises(TypeError):
        getattr(subject_0, 'unique_in_order')(*[[[1]]], **{})
