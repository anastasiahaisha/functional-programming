from copy import deepcopy

import pytest

from core import (
    Student,
    average,
    boost_group,
    build_pipeline,
    compose,
    enough_scores,
    pipe,
    reduce_stats,
    sort_by_avg_desc,
    with_avg,
)


@pytest.fixture
def students() -> list[Student]:
    return [
        {"id": 1, "name": " ada lovelace ", "group": "A", "scores": [80.0, 90.0, 100.0]},
        {"id": 2, "name": "tim berners", "group": "B", "scores": [90.0, 90.0, 90.0]},
        {"id": 3, "name": "grace hopper", "group": "A", "scores": [70.0, 70.0, 70.0]},
        {"id": 4, "name": "few scores", "group": "B", "scores": [100.0]},
    ]


def test_top_n_and_order(students: list[Student]) -> None:
    result = build_pipeline(min_scores=3, boost_group_name="A", bonus=5.0, top_n=2)(students)
    # Ada: 90+5=95; Tim: 90; Grace: 70+5=75; id=4 відсіяний
    assert [s["id"] for s in result] == [1, 2]
    assert result[0]["avg"] == pytest.approx(95.0)


def test_tie_breaker_by_id(students: list[Student]) -> None:
    result = build_pipeline(min_scores=3, boost_group_name="A", bonus=0.0, top_n=None)(students)
    # Ada і Tim мають по 90 -> спершу менший id
    assert [s["id"] for s in result][:2] == [1, 2]


def test_no_mutation(students: list[Student]) -> None:
    original = deepcopy(students)
    build_pipeline(min_scores=3, boost_group_name="A", bonus=5.0, top_n=None)(students)
    assert students == original


def test_referential_transparency(students: list[Student]) -> None:
    f = build_pipeline(min_scores=3, boost_group_name="A", bonus=5.0, top_n=3)
    assert f(students) == f(students)


def test_names_normalized(students: list[Student]) -> None:
    result = build_pipeline(min_scores=3, boost_group_name="A", bonus=0.0, top_n=None)(students)
    assert result[0]["name"] == "Ada Lovelace"


def test_enough_scores_filter(students: list[Student]) -> None:
    assert [s["id"] for s in enough_scores(3)(students)] == [1, 2, 3]


def test_boost_only_selected_group(students: list[Student]) -> None:
    scored = list(with_avg()(students))
    boosted = list(boost_group("B", 10.0)(scored))
    assert boosted[0]["avg"] == scored[0]["avg"]  # група A без змін
    assert boosted[1]["avg"] == pytest.approx(scored[1]["avg"] + 10.0)
    assert boosted[0] is not scored[0]  # нові об'єкти


def test_reduce_stats(students: list[Student]) -> None:
    ranked = build_pipeline(min_scores=3, boost_group_name="A", bonus=5.0, top_n=None)(students)
    stats = reduce_stats(ranked)
    # 95 + 90 + 75 = 260; група A: (95+75)/2 = 85; група B: 90
    assert stats["count"] == 3
    assert stats["sum_avg"] == pytest.approx(260.0)
    assert stats["group_avg"]["A"] == pytest.approx(85.0)
    assert stats["group_avg"]["B"] == pytest.approx(90.0)


def test_reduce_stats_empty() -> None:
    assert reduce_stats([]) == {"count": 0, "sum_avg": 0.0, "group_avg": {}}


def test_average_empty() -> None:
    assert average([]) == 0.0


def test_compose_and_pipe_order() -> None:
    add_one = lambda x: x + 1
    double = lambda x: x * 2
    assert compose(add_one, double)(3) == 7  # add_one(double(3))
    assert pipe(3, add_one, double) == 8  # double(add_one(3))


def test_sort_by_avg_desc(students: list[Student]) -> None:
    scored = list(with_avg()(students))
    assert sort_by_avg_desc()(scored)[0]["id"] == 4  # avg 100
