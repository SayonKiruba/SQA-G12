import pytest

from record_format import split_from_right


class TestRecordFormat:
    def test_rf_01_split_multiword_field(self):
        assert split_from_right('Super Mario Alice 020.00', 2) == ['Super Mario', 'Alice', '020.00']

    def test_rf_02_split_malformed_record(self):
        with pytest.raises(ValueError, match='expected 3 fields'):
            split_from_right('Alice', 2)

    def test_rf_03_split_padded_record(self):
        assert split_from_right('  Alice      FS 100.00', 2) == ['Alice', 'FS', '100.00']

    def test_rf_04_split_one_trailing_field(self):
        assert split_from_right('Super Mario Alice', 1) == ['Super Mario', 'Alice']
