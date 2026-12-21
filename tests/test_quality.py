import sys
import pandas as pd
sys.path.append("src")
from quality import find_problems


def make_good_table():
    return pd.DataFrame({
        "id": [1, 2, 3],
        "repo_name": ["a/b", "a/b", "c/d"],
        "title": ["x", "y", "z"],
        "html_url": ["u1", "u2", "u3"],
        "language": ["python", "python", "java"]
    })


def test_empty_input_fails():
    problems = find_problems(pd.DataFrame(), None)
    assert len(problems) > 0


def test_big_row_drop_fails():
    problems = find_problems(make_good_table(), 100)
    assert len(problems) > 0


def test_good_table_passes():
    problems = find_problems(make_good_table(), 3)
    assert problems == []