from decimal import Decimal

import pytest

from models import User
from users_backend import UserStore


class TestUserStore:
    def setup_method(self):
        self.store = UserStore()

    def test_us_01_initialize(self):
        assert self.store.users == []

    def test_us_02_load_valid_user(self, tmp_path):
        path = tmp_path / 'users.txt'
        path.write_text('Alice FS 100.00\nEND\n', encoding='utf-8')
        self.store.load_users(path)
        assert self.store.users == [User('Alice', 'FS', Decimal('100.00'))]

    def test_us_03_load_empty_file(self, tmp_path):
        path = tmp_path / 'users.txt'
        path.write_text('END\n', encoding='utf-8')
        self.store.load_users(path)
        assert self.store.users == []

    def test_us_04_load_malformed_record(self, tmp_path):
        path = tmp_path / 'users.txt'
        path.write_text('Alice FS\nEND\n', encoding='utf-8')
        with pytest.raises(ValueError):
            self.store.load_users(path)

    def test_us_05_save_user(self, tmp_path):
        self.store.users = [User('Alice', 'FS', Decimal('100.00'))]
        path = tmp_path / 'users.txt'
        self.store.save_users(path)
        expected = 'Alice' + ' ' * 11 + 'FS 000100.00\nEND\n'
        assert path.read_text(encoding='utf-8') == expected
        assert len(expected.splitlines()[0]) == 28

    def test_us_06_save_empty_list(self, tmp_path):
        path = tmp_path / 'users.txt'
        self.store.save_users(path)
        assert path.read_text(encoding='utf-8') == 'END\n'

    def test_us_07_find_existing_user(self):
        alice = User('Alice', 'FS', Decimal('100.00'))
        self.store.users = [alice]
        assert self.store.find_user('Alice') is alice

    def test_us_08_find_missing_user(self):
        self.store.users = [User('Alice', 'FS', Decimal('100.00'))]
        assert self.store.find_user('Bob') is None

    def test_us_09_search_ignoring_case(self):
        alice = User('Alice', 'FS', Decimal('100.00'))
        self.store.users = [alice, User('Bob', 'BS', Decimal('0.00'))]
        assert self.store.search_users('ALI') == [alice]

    def test_us_10_search_no_matches(self):
        self.store.users = [User('Alice', 'FS', Decimal('100.00'))]
        assert self.store.search_users('xyz') == []

    def test_us_11_add_user(self):
        assert self.store.add_user('Alice', 'FS', Decimal('100.00')) is True
        assert self.store.users == [User('Alice', 'FS', Decimal('100.00'))]

    def test_us_12_add_duplicate_user(self):
        alice = User('Alice', 'FS', Decimal('100.00'))
        self.store.users = [alice]
        assert self.store.add_user('Alice', 'BS', Decimal('50.00')) is False
        assert self.store.users == [alice]
        assert alice.credit == Decimal('100.00')
        assert alice.user_type == 'FS'

    def test_us_13_add_default_credit(self):
        assert self.store.add_user('Bob', 'FS') is True
        assert self.store.users == [User('Bob', 'FS', Decimal('0.00'))]

    def test_us_14_remove_existing_user(self):
        bob = User('Bob', 'BS', Decimal('0.00'))
        self.store.users = [User('Alice', 'FS', Decimal('100.00')), bob]
        assert self.store.remove_user('Alice') is True
        assert self.store.users == [bob]

    def test_us_15_remove_missing_user(self):
        alice = User('Alice', 'FS', Decimal('100.00'))
        self.store.users = [alice]
        assert self.store.remove_user('Bob') is False
        assert self.store.users == [alice]

    # Full path coverage: adjust_credit (normal Decimal inputs).
    def test_us_16_adjust_missing_user(self):  # Path 1
        alice = User('Alice', 'FS', Decimal('100.00'))
        self.store.users = [alice]
        assert self.store.adjust_credit('Bob', Decimal('50.00')) is False
        assert self.store.users == [alice]
        assert alice.credit == Decimal('100.00')

    def test_us_17_adjust_below_zero(self):  # Path 2
        alice = User('Alice', 'FS', Decimal('100.00'))
        self.store.users = [alice]
        assert self.store.adjust_credit('Alice', Decimal('-101.00')) is False
        assert alice.credit == Decimal('100.00')

    def test_us_18_adjust_above_maximum(self):  # Path 3
        alice = User('Alice', 'FS', Decimal('999999.99'))
        self.store.users = [alice]
        assert self.store.adjust_credit('Alice', Decimal('1.00')) is False
        assert alice.credit == Decimal('999999.99')

    def test_us_19_adjust_valid_credit(self):  # Path 4
        alice = User('Alice', 'FS', Decimal('100.00'))
        self.store.users = [alice]
        assert self.store.adjust_credit('Alice', Decimal('50.00')) is True
        assert alice.credit == Decimal('150.00')

    def test_us_20_adjust_to_minimum(self):
        alice = User('Alice', 'FS', Decimal('100.00'))
        self.store.users = [alice]
        assert self.store.adjust_credit('Alice', Decimal('-100.00')) is True
        assert alice.credit == Decimal('0.00')

    def test_us_21_adjust_to_maximum(self):
        alice = User('Alice', 'FS', Decimal('999999.00'))
        self.store.users = [alice]
        assert self.store.adjust_credit('Alice', Decimal('0.99')) is True
        assert alice.credit == Decimal('999999.99')

    def test_us_22_read_record_lines(self, tmp_path):
        path = tmp_path / 'users.txt'
        path.write_text('Alice FS 100.00\n\n  \nEND\nBob BS 0.00\n', encoding='utf-8')
        assert self.store._record_lines(path) == ['Alice FS 100.00']

    def test_us_23_write_record_lines(self, tmp_path):
        path = tmp_path / 'users.txt'
        self.store._write_lines(path, ['Alice FS 100.00'])
        assert path.read_text(encoding='utf-8') == 'Alice FS 100.00\nEND\n'
