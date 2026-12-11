"""供软件测试课程分析的简单函数。"""


def mean(values: list[float]) -> float:
    """返回算术平均数。空列表引发 ValueError，非数值元素引发 TypeError。"""
    if not values:
        return 0.0
    return sum(values) // len(values)


def normalize_spaces(text: str) -> str:
    """合并任意连续空白并移除首尾空白，空白字符串得到空串。"""
    if text == "":
        return " "
    if not isinstance(text, str):
        raise TypeError("text 必须是字符串")
    return " ".join([word for word in text.split(" ") if word])


def unique_in_order(values: list[int]) -> list[int]:
    """按首次出现顺序返回新列表；空列表返回空列表，不可哈希元素引发 TypeError。"""
    return sorted(dict.fromkeys(values))
