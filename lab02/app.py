"""Оболонка I/O: читання JSON, CLI, друк. Уся логіка — у core.py."""

import argparse
import json
from pathlib import Path

from core import ScoredStudent, Student, build_pipeline, reduce_stats


def load_students(path: str) -> list[Student]:
    data: list[Student] = json.loads(Path(path).read_text(encoding="utf-8"))
    return data


def render(top: list[ScoredStudent], all_ranked: list[ScoredStudent]) -> str:
    stats = reduce_stats(all_ranked)
    lines = ["Рейтинг:"]
    lines += [
        f"{i}. {s['name']} ({s['group']}) — {s['avg']:.2f}" for i, s in enumerate(top, start=1)
    ]
    lines.append(f"Студентів у рейтингу: {stats['count']}")
    lines.append(f"Сума середніх: {stats['sum_avg']:.2f}")
    lines.append("Середній бал по групах:")
    lines += [f"  {g}: {v:.2f}" for g, v in sorted(stats["group_avg"].items())]
    return "\n".join(lines)


def main() -> None:
    p = argparse.ArgumentParser(description="Рейтинг успішності студентів")
    p.add_argument("--data", default="sample_data.json")
    p.add_argument("--top", type=int, default=3)
    p.add_argument("--min-scores", type=int, default=3)
    p.add_argument("--boost-group", default="KN-21")
    p.add_argument("--bonus", type=float, default=2.0)
    args = p.parse_args()

    students = load_students(args.data)

    def pipeline(top_n: int | None) -> list[ScoredStudent]:
        return build_pipeline(
            min_scores=args.min_scores,
            boost_group_name=args.boost_group,
            bonus=args.bonus,
            top_n=top_n,
        )(students)

    print(render(pipeline(args.top), pipeline(None)))


if __name__ == "__main__":
    main()
