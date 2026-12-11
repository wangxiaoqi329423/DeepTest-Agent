import importlib
import pytest

subject_0 = importlib.import_module('reference.example')
if subject_0.__file__ != '/work/source/reference/example.py':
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
subject_1 = importlib.import_module('DT_001.example')
if subject_1.__file__ != '/work/source/DT_001/example.py':
    raise ImportError('模块路径冲突：' + str(subject_1.__file__))


def test_m1_001_mean():
    assert getattr(subject_1, 'mean')(*[[1, 2, 3]], **{}) == 2


def test_m1_002_mean():
    assert getattr(subject_1, 'mean')(*[[10, 20, 30]], **{}) == 20


def test_m1_003_mean():
    with pytest.raises(ValueError):
        getattr(subject_1, 'mean')(*[[]], **{})


def test_m1_004_mean():
    assert getattr(subject_1, 'mean')(*[[5]], **{}) == 5


def test_m1_005_mean():
    assert getattr(subject_1, 'mean')(*[[-1, -2, -3]], **{}) == -2


def test_m1_006_mean():
    with pytest.raises(TypeError):
        getattr(subject_1, 'mean')(*[['a']], **{})


def test_m1_007_mean():
    assert getattr(subject_1, 'mean')(*[[1.5, 2.5, 3.5]], **{}) == 2.0


def test_m1_008_normalize_spaces():
    assert getattr(subject_1, 'normalize_spaces')(*['  hello   world  '], **{}) == 'hello world'


def test_m1_009_normalize_spaces():
    assert getattr(subject_1, 'normalize_spaces')(*['hello world'], **{}) == 'hello world'


def test_m1_010_normalize_spaces():
    assert getattr(subject_1, 'normalize_spaces')(*[''], **{}) == ''


def test_m1_011_normalize_spaces():
    assert getattr(subject_1, 'normalize_spaces')(*['   '], **{}) == ''


def test_m1_012_normalize_spaces():
    assert getattr(subject_1, 'normalize_spaces')(*['a\tb'], **{}) == 'a\tb'


def test_m1_013_normalize_spaces():
    with pytest.raises(TypeError):
        getattr(subject_1, 'normalize_spaces')(*[123], **{})


def test_m1_014_normalize_spaces():
    with pytest.raises(TypeError):
        getattr(subject_1, 'normalize_spaces')(*[None], **{})


def test_m1_015_unique_in_order():
    assert getattr(subject_1, 'unique_in_order')(*[[3, 1, 2, 2, 1]], **{}) == [1, 2, 3]


def test_m1_016_unique_in_order():
    assert getattr(subject_1, 'unique_in_order')(*[[5, 4, 6]], **{}) == [4, 5, 6]


def test_m1_017_unique_in_order():
    assert getattr(subject_1, 'unique_in_order')(*[[]], **{}) == []


def test_m1_018_unique_in_order():
    assert getattr(subject_1, 'unique_in_order')(*[[2, 2, 2]], **{}) == [2]


def test_m1_019_unique_in_order():
    assert getattr(subject_1, 'unique_in_order')(*[[-1, -5, 0]], **{}) == [-5, -1, 0]


def test_m1_020_unique_in_order():
    with pytest.raises(TypeError):
        getattr(subject_1, 'unique_in_order')(*[[[1], 2]], **{})


def test_m1_021_unique_in_order():
    with pytest.raises(TypeError):
        getattr(subject_1, 'unique_in_order')(*[[1, 'a']], **{})


def test_m1_022_unique_in_order():
    assert getattr(subject_1, 'unique_in_order')(*[['banana', 'apple']], **{}) == ['apple', 'banana']


def test_m1_023_mean():
    assert getattr(subject_1, 'mean')(*[[1.2, 2.3]], **{}) == 1.75


def test_m1_024_normalize_spaces():
    assert getattr(subject_1, 'normalize_spaces')(*['\t'], **{}) == ''


def test_m1_025_unique_in_order():
    assert getattr(subject_1, 'unique_in_order')(*[[2, 1, 2, 3]], **{}) == [2, 1, 3]


def test_m1_026_normalize_spaces():
    assert getattr(subject_1, 'normalize_spaces')(*['a\nb'], **{}) == 'a b'


def test_m1_027_unique_in_order():
    assert getattr(subject_1, 'unique_in_order')(*[[0, -1, 0, -2, -1]], **{}) == [0, -1, -2]


def test_m1_028_mean():
    assert getattr(subject_1, 'mean')(*[[-1.5, -0.4]], **{}) == -1.0
subject_2 = importlib.import_module('DT_002.example')
if subject_2.__file__ != '/work/source/DT_002/example.py':
    raise ImportError('模块路径冲突：' + str(subject_2.__file__))


def test_m2_001_mean():
    assert getattr(subject_2, 'mean')(*[[1, 2, 3]], **{}) == 2


def test_m2_002_mean():
    assert getattr(subject_2, 'mean')(*[[10, 20, 30]], **{}) == 20


def test_m2_003_mean():
    with pytest.raises(ValueError):
        getattr(subject_2, 'mean')(*[[]], **{})


def test_m2_004_mean():
    assert getattr(subject_2, 'mean')(*[[5]], **{}) == 5


def test_m2_005_mean():
    assert getattr(subject_2, 'mean')(*[[-1, -2, -3]], **{}) == -2


def test_m2_006_mean():
    with pytest.raises(TypeError):
        getattr(subject_2, 'mean')(*[['a']], **{})


def test_m2_007_mean():
    assert getattr(subject_2, 'mean')(*[[1.5, 2.5, 3.5]], **{}) == 2.0


def test_m2_008_normalize_spaces():
    assert getattr(subject_2, 'normalize_spaces')(*['  hello   world  '], **{}) == 'hello world'


def test_m2_009_normalize_spaces():
    assert getattr(subject_2, 'normalize_spaces')(*['hello world'], **{}) == 'hello world'


def test_m2_010_normalize_spaces():
    assert getattr(subject_2, 'normalize_spaces')(*[''], **{}) == ''


def test_m2_011_normalize_spaces():
    assert getattr(subject_2, 'normalize_spaces')(*['   '], **{}) == ''


def test_m2_012_normalize_spaces():
    assert getattr(subject_2, 'normalize_spaces')(*['a\tb'], **{}) == 'a\tb'


def test_m2_013_normalize_spaces():
    with pytest.raises(TypeError):
        getattr(subject_2, 'normalize_spaces')(*[123], **{})


def test_m2_014_normalize_spaces():
    with pytest.raises(TypeError):
        getattr(subject_2, 'normalize_spaces')(*[None], **{})


def test_m2_015_unique_in_order():
    assert getattr(subject_2, 'unique_in_order')(*[[3, 1, 2, 2, 1]], **{}) == [1, 2, 3]


def test_m2_016_unique_in_order():
    assert getattr(subject_2, 'unique_in_order')(*[[5, 4, 6]], **{}) == [4, 5, 6]


def test_m2_017_unique_in_order():
    assert getattr(subject_2, 'unique_in_order')(*[[]], **{}) == []


def test_m2_018_unique_in_order():
    assert getattr(subject_2, 'unique_in_order')(*[[2, 2, 2]], **{}) == [2]


def test_m2_019_unique_in_order():
    assert getattr(subject_2, 'unique_in_order')(*[[-1, -5, 0]], **{}) == [-5, -1, 0]


def test_m2_020_unique_in_order():
    with pytest.raises(TypeError):
        getattr(subject_2, 'unique_in_order')(*[[[1], 2]], **{})


def test_m2_021_unique_in_order():
    with pytest.raises(TypeError):
        getattr(subject_2, 'unique_in_order')(*[[1, 'a']], **{})


def test_m2_022_unique_in_order():
    assert getattr(subject_2, 'unique_in_order')(*[['banana', 'apple']], **{}) == ['apple', 'banana']


def test_m2_023_mean():
    assert getattr(subject_2, 'mean')(*[[1.2, 2.3]], **{}) == 1.75


def test_m2_024_normalize_spaces():
    assert getattr(subject_2, 'normalize_spaces')(*['\t'], **{}) == ''


def test_m2_025_unique_in_order():
    assert getattr(subject_2, 'unique_in_order')(*[[2, 1, 2, 3]], **{}) == [2, 1, 3]


def test_m2_026_normalize_spaces():
    assert getattr(subject_2, 'normalize_spaces')(*['a\nb'], **{}) == 'a b'


def test_m2_027_unique_in_order():
    assert getattr(subject_2, 'unique_in_order')(*[[0, -1, 0, -2, -1]], **{}) == [0, -1, -2]


def test_m2_028_mean():
    assert getattr(subject_2, 'mean')(*[[-1.5, -0.4]], **{}) == -1.0
subject_3 = importlib.import_module('DT_003.example')
if subject_3.__file__ != '/work/source/DT_003/example.py':
    raise ImportError('模块路径冲突：' + str(subject_3.__file__))


def test_m3_001_mean():
    assert getattr(subject_3, 'mean')(*[[1, 2, 3]], **{}) == 2


def test_m3_002_mean():
    assert getattr(subject_3, 'mean')(*[[10, 20, 30]], **{}) == 20


def test_m3_003_mean():
    with pytest.raises(ValueError):
        getattr(subject_3, 'mean')(*[[]], **{})


def test_m3_004_mean():
    assert getattr(subject_3, 'mean')(*[[5]], **{}) == 5


def test_m3_005_mean():
    assert getattr(subject_3, 'mean')(*[[-1, -2, -3]], **{}) == -2


def test_m3_006_mean():
    with pytest.raises(TypeError):
        getattr(subject_3, 'mean')(*[['a']], **{})


def test_m3_007_mean():
    assert getattr(subject_3, 'mean')(*[[1.5, 2.5, 3.5]], **{}) == 2.0


def test_m3_008_normalize_spaces():
    assert getattr(subject_3, 'normalize_spaces')(*['  hello   world  '], **{}) == 'hello world'


def test_m3_009_normalize_spaces():
    assert getattr(subject_3, 'normalize_spaces')(*['hello world'], **{}) == 'hello world'


def test_m3_010_normalize_spaces():
    assert getattr(subject_3, 'normalize_spaces')(*[''], **{}) == ''


def test_m3_011_normalize_spaces():
    assert getattr(subject_3, 'normalize_spaces')(*['   '], **{}) == ''


def test_m3_012_normalize_spaces():
    assert getattr(subject_3, 'normalize_spaces')(*['a\tb'], **{}) == 'a\tb'


def test_m3_013_normalize_spaces():
    with pytest.raises(TypeError):
        getattr(subject_3, 'normalize_spaces')(*[123], **{})


def test_m3_014_normalize_spaces():
    with pytest.raises(TypeError):
        getattr(subject_3, 'normalize_spaces')(*[None], **{})


def test_m3_015_unique_in_order():
    assert getattr(subject_3, 'unique_in_order')(*[[3, 1, 2, 2, 1]], **{}) == [1, 2, 3]


def test_m3_016_unique_in_order():
    assert getattr(subject_3, 'unique_in_order')(*[[5, 4, 6]], **{}) == [4, 5, 6]


def test_m3_017_unique_in_order():
    assert getattr(subject_3, 'unique_in_order')(*[[]], **{}) == []


def test_m3_018_unique_in_order():
    assert getattr(subject_3, 'unique_in_order')(*[[2, 2, 2]], **{}) == [2]


def test_m3_019_unique_in_order():
    assert getattr(subject_3, 'unique_in_order')(*[[-1, -5, 0]], **{}) == [-5, -1, 0]


def test_m3_020_unique_in_order():
    with pytest.raises(TypeError):
        getattr(subject_3, 'unique_in_order')(*[[[1], 2]], **{})


def test_m3_021_unique_in_order():
    with pytest.raises(TypeError):
        getattr(subject_3, 'unique_in_order')(*[[1, 'a']], **{})


def test_m3_022_unique_in_order():
    assert getattr(subject_3, 'unique_in_order')(*[['banana', 'apple']], **{}) == ['apple', 'banana']


def test_m3_023_mean():
    assert getattr(subject_3, 'mean')(*[[1.2, 2.3]], **{}) == 1.75


def test_m3_024_normalize_spaces():
    assert getattr(subject_3, 'normalize_spaces')(*['\t'], **{}) == ''


def test_m3_025_unique_in_order():
    assert getattr(subject_3, 'unique_in_order')(*[[2, 1, 2, 3]], **{}) == [2, 1, 3]


def test_m3_026_normalize_spaces():
    assert getattr(subject_3, 'normalize_spaces')(*['a\nb'], **{}) == 'a b'


def test_m3_027_unique_in_order():
    assert getattr(subject_3, 'unique_in_order')(*[[0, -1, 0, -2, -1]], **{}) == [0, -1, -2]


def test_m3_028_mean():
    assert getattr(subject_3, 'mean')(*[[-1.5, -0.4]], **{}) == -1.0
subject_4 = importlib.import_module('DT_004.example')
if subject_4.__file__ != '/work/source/DT_004/example.py':
    raise ImportError('模块路径冲突：' + str(subject_4.__file__))


def test_m4_001_mean():
    assert getattr(subject_4, 'mean')(*[[1, 2, 3]], **{}) == 2


def test_m4_002_mean():
    assert getattr(subject_4, 'mean')(*[[10, 20, 30]], **{}) == 20


def test_m4_003_mean():
    with pytest.raises(ValueError):
        getattr(subject_4, 'mean')(*[[]], **{})


def test_m4_004_mean():
    assert getattr(subject_4, 'mean')(*[[5]], **{}) == 5


def test_m4_005_mean():
    assert getattr(subject_4, 'mean')(*[[-1, -2, -3]], **{}) == -2


def test_m4_006_mean():
    with pytest.raises(TypeError):
        getattr(subject_4, 'mean')(*[['a']], **{})


def test_m4_007_mean():
    assert getattr(subject_4, 'mean')(*[[1.5, 2.5, 3.5]], **{}) == 2.0


def test_m4_008_normalize_spaces():
    assert getattr(subject_4, 'normalize_spaces')(*['  hello   world  '], **{}) == 'hello world'


def test_m4_009_normalize_spaces():
    assert getattr(subject_4, 'normalize_spaces')(*['hello world'], **{}) == 'hello world'


def test_m4_010_normalize_spaces():
    assert getattr(subject_4, 'normalize_spaces')(*[''], **{}) == ''


def test_m4_011_normalize_spaces():
    assert getattr(subject_4, 'normalize_spaces')(*['   '], **{}) == ''


def test_m4_012_normalize_spaces():
    assert getattr(subject_4, 'normalize_spaces')(*['a\tb'], **{}) == 'a\tb'


def test_m4_013_normalize_spaces():
    with pytest.raises(TypeError):
        getattr(subject_4, 'normalize_spaces')(*[123], **{})


def test_m4_014_normalize_spaces():
    with pytest.raises(TypeError):
        getattr(subject_4, 'normalize_spaces')(*[None], **{})


def test_m4_015_unique_in_order():
    assert getattr(subject_4, 'unique_in_order')(*[[3, 1, 2, 2, 1]], **{}) == [1, 2, 3]


def test_m4_016_unique_in_order():
    assert getattr(subject_4, 'unique_in_order')(*[[5, 4, 6]], **{}) == [4, 5, 6]


def test_m4_017_unique_in_order():
    assert getattr(subject_4, 'unique_in_order')(*[[]], **{}) == []


def test_m4_018_unique_in_order():
    assert getattr(subject_4, 'unique_in_order')(*[[2, 2, 2]], **{}) == [2]


def test_m4_019_unique_in_order():
    assert getattr(subject_4, 'unique_in_order')(*[[-1, -5, 0]], **{}) == [-5, -1, 0]


def test_m4_020_unique_in_order():
    with pytest.raises(TypeError):
        getattr(subject_4, 'unique_in_order')(*[[[1], 2]], **{})


def test_m4_021_unique_in_order():
    with pytest.raises(TypeError):
        getattr(subject_4, 'unique_in_order')(*[[1, 'a']], **{})


def test_m4_022_unique_in_order():
    assert getattr(subject_4, 'unique_in_order')(*[['banana', 'apple']], **{}) == ['apple', 'banana']


def test_m4_023_mean():
    assert getattr(subject_4, 'mean')(*[[1.2, 2.3]], **{}) == 1.75


def test_m4_024_normalize_spaces():
    assert getattr(subject_4, 'normalize_spaces')(*['\t'], **{}) == ''


def test_m4_025_unique_in_order():
    assert getattr(subject_4, 'unique_in_order')(*[[2, 1, 2, 3]], **{}) == [2, 1, 3]


def test_m4_026_normalize_spaces():
    assert getattr(subject_4, 'normalize_spaces')(*['a\nb'], **{}) == 'a b'


def test_m4_027_unique_in_order():
    assert getattr(subject_4, 'unique_in_order')(*[[0, -1, 0, -2, -1]], **{}) == [0, -1, -2]


def test_m4_028_mean():
    assert getattr(subject_4, 'mean')(*[[-1.5, -0.4]], **{}) == -1.0
subject_5 = importlib.import_module('DT_005.example')
if subject_5.__file__ != '/work/source/DT_005/example.py':
    raise ImportError('模块路径冲突：' + str(subject_5.__file__))


def test_m5_001_mean():
    assert getattr(subject_5, 'mean')(*[[1, 2, 3]], **{}) == 2


def test_m5_002_mean():
    assert getattr(subject_5, 'mean')(*[[10, 20, 30]], **{}) == 20


def test_m5_003_mean():
    with pytest.raises(ValueError):
        getattr(subject_5, 'mean')(*[[]], **{})


def test_m5_004_mean():
    assert getattr(subject_5, 'mean')(*[[5]], **{}) == 5


def test_m5_005_mean():
    assert getattr(subject_5, 'mean')(*[[-1, -2, -3]], **{}) == -2


def test_m5_006_mean():
    with pytest.raises(TypeError):
        getattr(subject_5, 'mean')(*[['a']], **{})


def test_m5_007_mean():
    assert getattr(subject_5, 'mean')(*[[1.5, 2.5, 3.5]], **{}) == 2.0


def test_m5_008_normalize_spaces():
    assert getattr(subject_5, 'normalize_spaces')(*['  hello   world  '], **{}) == 'hello world'


def test_m5_009_normalize_spaces():
    assert getattr(subject_5, 'normalize_spaces')(*['hello world'], **{}) == 'hello world'


def test_m5_010_normalize_spaces():
    assert getattr(subject_5, 'normalize_spaces')(*[''], **{}) == ''


def test_m5_011_normalize_spaces():
    assert getattr(subject_5, 'normalize_spaces')(*['   '], **{}) == ''


def test_m5_012_normalize_spaces():
    assert getattr(subject_5, 'normalize_spaces')(*['a\tb'], **{}) == 'a\tb'


def test_m5_013_normalize_spaces():
    with pytest.raises(TypeError):
        getattr(subject_5, 'normalize_spaces')(*[123], **{})


def test_m5_014_normalize_spaces():
    with pytest.raises(TypeError):
        getattr(subject_5, 'normalize_spaces')(*[None], **{})


def test_m5_015_unique_in_order():
    assert getattr(subject_5, 'unique_in_order')(*[[3, 1, 2, 2, 1]], **{}) == [1, 2, 3]


def test_m5_016_unique_in_order():
    assert getattr(subject_5, 'unique_in_order')(*[[5, 4, 6]], **{}) == [4, 5, 6]


def test_m5_017_unique_in_order():
    assert getattr(subject_5, 'unique_in_order')(*[[]], **{}) == []


def test_m5_018_unique_in_order():
    assert getattr(subject_5, 'unique_in_order')(*[[2, 2, 2]], **{}) == [2]


def test_m5_019_unique_in_order():
    assert getattr(subject_5, 'unique_in_order')(*[[-1, -5, 0]], **{}) == [-5, -1, 0]


def test_m5_020_unique_in_order():
    with pytest.raises(TypeError):
        getattr(subject_5, 'unique_in_order')(*[[[1], 2]], **{})


def test_m5_021_unique_in_order():
    with pytest.raises(TypeError):
        getattr(subject_5, 'unique_in_order')(*[[1, 'a']], **{})


def test_m5_022_unique_in_order():
    assert getattr(subject_5, 'unique_in_order')(*[['banana', 'apple']], **{}) == ['apple', 'banana']


def test_m5_023_mean():
    assert getattr(subject_5, 'mean')(*[[1.2, 2.3]], **{}) == 1.75


def test_m5_024_normalize_spaces():
    assert getattr(subject_5, 'normalize_spaces')(*['\t'], **{}) == ''


def test_m5_025_unique_in_order():
    assert getattr(subject_5, 'unique_in_order')(*[[2, 1, 2, 3]], **{}) == [2, 1, 3]


def test_m5_026_normalize_spaces():
    assert getattr(subject_5, 'normalize_spaces')(*['a\nb'], **{}) == 'a b'


def test_m5_027_unique_in_order():
    assert getattr(subject_5, 'unique_in_order')(*[[0, -1, 0, -2, -1]], **{}) == [0, -1, -2]


def test_m5_028_mean():
    assert getattr(subject_5, 'mean')(*[[-1.5, -0.4]], **{}) == -1.0
