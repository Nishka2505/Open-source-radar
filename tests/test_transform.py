import pandas as pd


def test_no_duplicate_ids():
    issues_table = pd.read_csv("data/clean/issues_clean.csv")
    assert issues_table["id"].duplicated().sum() == 0