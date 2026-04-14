"""Unit tests for DashboardScreen helper functions."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../'))

from tui.screens.dashboard import _budget_bar, _fmt_rands


def test_fmt_rands_positive():
    assert _fmt_rands(150000) == "R 1,500"


def test_fmt_rands_negative():
    assert _fmt_rands(-89000000) == "-R 890,000"


def test_fmt_rands_zero():
    assert _fmt_rands(0) == "R 0"


def test_budget_bar_ok():
    result = _budget_bar(4000, 10000)  # 40% — green
    assert "color2" in result
    assert "40%" in result
    assert "!" not in result


def test_budget_bar_warning():
    result = _budget_bar(8500, 10000)  # 85% — yellow
    assert "color3" in result
    assert "85%" in result


def test_budget_bar_over():
    result = _budget_bar(12000, 10000)  # 120% — red
    assert "color1" in result
    assert "!" in result


def test_budget_bar_no_budget():
    result = _budget_bar(5000, 0)
    assert "no budget set" in result


def test_budget_bar_exactly_100():
    result = _budget_bar(10000, 10000)
    assert "color1" in result
    assert "!" in result
