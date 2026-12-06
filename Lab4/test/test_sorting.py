"""Unit tests for Task 1: generic bubble sort and patience sort."""

import array

import pytest

from sorting import (
    Asset,
    bubble_sort,
    bubble_sorted,
    deal_into_piles,
    get_sort_key,
    patience_sort,
    patience_sort_inplace,
)


def test_get_sort_key():
    asset = Asset(100.0, 2, "Cash")
    assert get_sort_key(42) == 42
    assert get_sort_key(asset, key=lambda a: a.name) == "Cash"
    assert "Cash" in str(asset)


@pytest.mark.parametrize(
    "data",
    [
        [],
        [1],
        [1, 2, 3, 4],
        [5, 4, 3, 2, 1],
        [3, 1, 4, 1, 5, 9, 2, 6, 5],
        [-10, 0, 5, -3, 2],
    ],
)
def test_bubble_and_patience_sort_ints(data):
    expected_asc = sorted(data)
    expected_desc = sorted(data, reverse=True)

    arr_asc = list(data)
    bubble_sort(arr_asc)
    assert arr_asc == expected_asc

    arr_desc = list(data)
    bubble_sort(arr_desc, descending=True)
    assert arr_desc == expected_desc

    assert bubble_sorted(data) == expected_asc
    assert bubble_sorted(data, descending=True) == expected_desc
    assert patience_sort(data) == expected_asc
    assert patience_sort(data, descending=True) == expected_desc


def test_sort_floats_and_strings():
    floats = [3.14, 1.41, 2.71, 0.5, 1.41]
    assert bubble_sorted(floats) == sorted(floats)
    assert patience_sort(floats, descending=True) == sorted(floats, reverse=True)

    words = ["pear", "apple", "orange", "banana", "apple"]
    w1 = list(words)
    bubble_sort(w1)
    assert w1 == sorted(words)
    assert patience_sort(words) == sorted(words)
    by_len = patience_sort(words, key=len)
    assert [len(w) for w in by_len] == [len(w) for w in sorted(words, key=len)]
    assert sorted(by_len) == sorted(words)


def test_sort_python_arrays():
    int_arr_1 = array.array("i", [9, 2, 7, 4, 2, 8])
    int_arr_2 = array.array("i", [9, 2, 7, 4, 2, 8])
    bubble_sort(int_arr_1)
    patience_sort_inplace(int_arr_2, descending=True)

    assert list(int_arr_1) == [2, 2, 4, 7, 8, 9]
    assert list(int_arr_2) == [9, 8, 7, 4, 2, 2]

    dbl_arr = array.array("d", [2.5, -1.5, 0.0, 4.25])
    assert patience_sort(dbl_arr) == [-1.5, 0.0, 2.5, 4.25]
    bubble_sort(dbl_arr, descending=True)
    assert list(dbl_arr) == [4.25, 2.5, 0.0, -1.5]


def test_sort_custom_asset_objects():
    assets = [
        Asset(1500.0, 4, "BTC"),
        Asset(500.0, 1, "Cash"),
        Asset(2500.0, 2, "Bond"),
        Asset(1500.0, 3, "AAPL"),
    ]

    # Default dataclass order (dollar_equivalent, risk_lvl, name)
    by_default_bubble = bubble_sorted(assets)
    by_default_patience = patience_sort(assets)
    assert by_default_bubble == sorted(assets)
    assert by_default_patience == sorted(assets)

    # Custom key: risk_lvl (including equal keys tie-breaking)
    assets_dup_risk = assets + [Asset(900.0, 3, "MSFT")]
    by_risk_bubble = bubble_sorted(assets_dup_risk, key=lambda a: a.risk_lvl)
    by_risk_patience = patience_sort(assets_dup_risk, key=lambda a: a.risk_lvl)
    assert [a.risk_lvl for a in by_risk_bubble] == [1, 2, 3, 3, 4]
    assert [a.risk_lvl for a in by_risk_patience] == [1, 2, 3, 3, 4]

    # Custom key: name descending
    by_name_desc = patience_sort(assets, key=lambda a: a.name, descending=True)
    assert [a.name for a in by_name_desc] == ["Cash", "Bond", "BTC", "AAPL"]


def test_deal_into_piles_and_generator_input():
    piles = deal_into_piles([4, 3, 2, 5, 1])
    assert len(piles) == 2
    assert patience_sort(x * x for x in [-3, 1, -2]) == [1, 4, 9]


def test_inplace_sort_type_errors():
    with pytest.raises(TypeError):
        bubble_sort((3, 1, 2))  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        patience_sort_inplace((3, 1, 2))  # type: ignore[arg-type]
