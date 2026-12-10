"""BUG-255: core.tf_parser (root_locus, vector_freq_response expression
boxes). Valid textbook forms must give exactly the coefficient strings the old
parser produced (one exception: (s+1)^2, which it read as s); malformed input
must raise instead of being silently truncated."""
import pytest

from core.tf_parser import parse_tf_expression

VALID = [
    ('(s+1)/(s^2+2s+1)', ('1, 1', '1, 2, 1')),
    ('G(s) = 10/(s(s+2))', ('10', '1, 2, 0')),
    ('H(s)=1/(s+1)', ('1', '1, 1')),
    ('3(s+2)/(s+4)', ('3, 6', '1, 4')),
    ('1/(s(s+1))', ('1', '1, 1, 0')),
    ('(s^2+1)/(s+1)^2', ('1, 0, 1', '1, 2, 1')),
    ('2(s+1)(s+3)', ('2, 8, 6', '1')),
    ('(s+1)(s-2)/(s^3+6s^2+11s+6)', ('1, -1, -2', '1, 6, 11, 6')),
    ('s/(s^2+4)', ('1, 0', '1, 0, 4')),
    ('10/(s^2+2s+10)', ('10', '1, 2, 10')),
    ('0.5(s+2)/(s+0.25)', ('0.5, 1', '1, 0.25')),
    ('5/(s+1)', ('5', '1, 1')),
    ('1', ('1', '1')),
    ('s', ('1, 0', '1')),
    ('(s+1)/(s^2 + 3s + 2)', ('1, 1', '1, 3, 2')),
    ('100/(s(s+10)(s+20))', ('100', '1, 30, 200, 0')),
    ('(2s+1)/(4s^2+2s+1)', ('2, 1', '4, 2, 1')),
    ('1/(s^2)', ('1', '1, 0, 0')),
    ('(s-1)/(s+1)', ('1, -1', '1, 1')),
    ('S/(S+1)', ('1, 0', '1, 1')),
]


@pytest.mark.parametrize("expr,expected", VALID)
def test_valid_forms_unchanged(expr, expected):
    assert parse_tf_expression(expr) == expected


@pytest.mark.parametrize("bad", ["s^", "s+", "(s+1", "s+1)", "s^2.5", "1/(s-)", "abc",
                                 "s/0", "1/0", "", "s^-1", "1/s/s", "x+1", "sin(s)", "E"])
def test_malformed_input_raises(bad):
    with pytest.raises(ValueError):
        parse_tf_expression(bad)
