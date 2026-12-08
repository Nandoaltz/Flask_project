from utils import format_currency

def test_format_currency_with_decimal():
    result = format_currency(50.90)
    assert result == '50,90'

def test_format_currency_with_integer():
    assert format_currency(80) == '80,00'

def test_format_currency_with_zero():
    assert format_currency(0) == '0,00'