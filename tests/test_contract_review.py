"""同一套用例的契约复核必须保留输入、顺序及原始断言。"""
from agent.test_planner import Case, Plan
from experiments.paired_study import contract_review


def test_contract_review_only_changes_documented_empty_inputs():
    def case(function, args, kwargs, value):
        return Case(function=function, args=args, kwargs=kwargs, goal="核对边界",
                    category="boundary", expected={"kind": "equals", "value": value})

    original = Plan(cases=[
        case("mean", [], {"values": []}, 0.0),
        case("normalize_spaces", [""], {}, " "),
        case("normalize_spaces", [" "], {}, " "),
        case("mean", [[], 1], {}, 0),
        case("unique_in_order", [[]], {}, []),
    ])
    before = original.model_dump()
    reviewed, changes = contract_review(original)
    assert original.model_dump() == before
    assert [c["index"] for c in changes] == [1, 2]
    assert reviewed.cases[0].expected.model_dump() == {"kind": "raises", "value": "ValueError"}
    assert reviewed.cases[1].expected.model_dump() == {"kind": "equals", "value": ""}
    assert reviewed.cases[2:] == original.cases[2:]
    assert contract_review(reviewed)[1] == []
