import pytest

from transaction_backend import TransactionStore


class TestTransactionStore:
    def setup_method(self):
        self.store = TransactionStore()

    def test_ts_01_initialize(self):
        assert self.store.transactions == []

    def test_ts_02_load_transactions(self, tmp_path):
        path = tmp_path / 'transactions.txt'
        path.write_text('01 Alice FS 100.00\n\nEND\n01 Bob FS 0.00\n', encoding='utf-8')
        self.store.load_transactions(path)
        assert self.store.transactions == ['01 Alice FS 100.00']

    def test_ts_03_load_session_boundaries(self, tmp_path):
        path = tmp_path / 'transactions.txt'
        records = ['01 Alice FS 100.00', '00', '06 Alice FS 50.00', '00']
        path.write_text('\n'.join(records) + '\n', encoding='utf-8')
        self.store.load_transactions(path)
        assert self.store.transactions == records

    def test_ts_04_load_missing_file(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            self.store.load_transactions(tmp_path / 'missing.txt')

    def test_ts_05_append_transactions(self, tmp_path):
        path = tmp_path / 'transactions.txt'
        path.write_text('01 Alice FS 100.00\n', encoding='utf-8')
        self.store.transactions = ['06 Alice FS 50.00', '00']
        self.store.write_daily_transactions(path)
        assert path.read_text(encoding='utf-8') == '01 Alice FS 100.00\n06 Alice FS 50.00\n00\n'

    def test_ts_06_record_valid_transaction(self):
        self.store.record_transaction('01 Alice FS 100.00')
        assert self.store.transactions == ['01 Alice FS 100.00']

    def test_ts_07_record_empty_transaction(self):
        for record in ('', '   '):
            with pytest.raises(ValueError):
                self.store.record_transaction(record)
        assert self.store.transactions == []

    def test_ts_08_record_multiline_transaction(self):
        for record in ('01 Alice FS 100.00\n00', '01 Alice FS 100.00\r00'):
            with pytest.raises(ValueError):
                self.store.record_transaction(record)
        assert self.store.transactions == []

    def test_ts_09_record_end_sentinel(self):
        with pytest.raises(ValueError):
            self.store.record_transaction('END')
        assert self.store.transactions == []

    def test_ts_10_clear_transactions(self):
        self.store.transactions = ['01 Alice FS 100.00', '00']
        self.store.clear_transactions()
        assert self.store.transactions == []
