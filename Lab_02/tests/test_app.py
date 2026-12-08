from pathlib import Path

from app import load_students, render
from core import build_pipeline


def test_load_and_render(tmp_path: Path) -> None:
    p = tmp_path / "d.json"
    p.write_text(
        '[{"id": 1, "name": "x", "group": "A", "scores": [90, 90, 90]}]',
        encoding="utf-8",
    )
    students = load_students(str(p))
    ranked = build_pipeline(min_scores=3, boost_group_name="A", bonus=1.0, top_n=None)(students)
    text = render(ranked, ranked)
    assert "91.00" in text
