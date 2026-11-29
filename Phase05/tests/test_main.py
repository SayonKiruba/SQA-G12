from decimal import Decimal
import runpy
import sys
from pathlib import Path

import pytest

import main as backend_module
from main import BackEnd, main
from models import User, Game, GameOwnership
from file_manager import FileManager
from transaction_manager import TransactionManager
from transaction_backend import TransactionStore
from users_backend import UserStore


@pytest.fixture
def master_files(tmp_path):
    paths = [tmp_path / name for name in backend_module.DEFAULT_FILES]
    paths[0].write_text('Alice FS 100.00\nEND\n', encoding='utf-8')
    paths[1].write_text('Minecraft Alice 020.00\nEND\n', encoding='utf-8')
    paths[2].write_text('Portal Alice\nEND\n', encoding='utf-8')
    paths[3].write_text('06 Alice FS 50.00\n00\n', encoding='utf-8')
    return paths


class TestBackEnd:
    def setup_method(self):
        self.backend = BackEnd()

    def test_be_01_initialize(self):
        assert isinstance(self.backend.user_store, UserStore)
        assert isinstance(self.backend.file_manager, FileManager)
        assert isinstance(self.backend.transaction_manager, TransactionManager)
        assert isinstance(self.backend.transaction_store, TransactionStore)

    def test_be_02_load_all(self, master_files):
        self.backend.load_all(*master_files[:4])
        assert self.backend.user_store.users == [User('Alice', 'FS', Decimal('100.00'))]
        assert self.backend.transaction_manager.users is self.backend.user_store.users
        assert self.backend.transaction_manager.games == [Game('Minecraft', 'Alice', Decimal('20.00'))]
        assert self.backend.transaction_manager.collections == [GameOwnership('Portal', 'Alice')]
        assert self.backend.transaction_store.transactions == ['06 Alice FS 50.00', '00']

    def test_be_03_apply_all_transactions(self):
        self.backend.transaction_store.transactions = ['01 Alice FS 100.00', '06 Alice FS 50.00']
        self.backend.apply_all_transactions()
        assert self.backend.user_store.users == [User('Alice', 'FS', Decimal('150.00'))]

    def test_be_04_skip_invalid_transaction(self, capsys):
        self.backend.transaction_store.transactions = ['99 invalid', '01 Alice FS 100.00']
        self.backend.apply_all_transactions()
        assert "Skipped bad record '99 invalid': unknown transaction code '99'" in capsys.readouterr().out
        assert self.backend.user_store.users == [User('Alice', 'FS', Decimal('100.00'))]

    def test_be_05_end_of_session(self, capsys):
        self.backend.user_store.users = [User('Alice', 'FS', Decimal('100.00'))]
        self.backend.apply_transaction('00')
        assert self.backend.user_store.users == [User('Alice', 'FS', Decimal('100.00'))]
        assert self.backend.transaction_manager.games == []
        assert self.backend.transaction_manager.collections == []
        assert capsys.readouterr().out == ''

    def test_be_06_create_transaction(self):
        self.backend.apply_transaction('01 Alice FS 100.00')
        assert self.backend.user_store.users == [User('Alice', 'FS', Decimal('100.00'))]

    def test_be_07_delete_transaction(self):
        self.backend.user_store.users = [User('Alice', 'FS', Decimal('100.00'))]
        self.backend.apply_transaction('02 Alice FS 100.00')
        assert self.backend.user_store.users == []

    # These three cases document the current Phase 04 dispatch behaviour.
    # The actual transaction operations are not wired into this dispatcher yet.
    def test_be_08_sell_transaction(self, capsys):
        self.backend.apply_transaction('03 Minecraft Alice 020.00')
        assert 'Not implemented yet (Phase 5): transaction code 03' in capsys.readouterr().out
        assert self.backend.transaction_manager.games == []

    def test_be_09_buy_transaction(self, capsys):
        self.backend.apply_transaction('04 Minecraft Alice Bob')
        assert 'Not implemented yet (Phase 5): transaction code 04' in capsys.readouterr().out
        assert self.backend.transaction_manager.collections == []

    def test_be_10_refund_transaction(self, capsys):
        alice = User('Alice', 'FS', Decimal('100.00'))
        bob = User('Bob', 'FS', Decimal('50.00'))
        self.backend.user_store.users = [alice, bob]
        self.backend.apply_transaction('05 Alice Bob 20.00')
        assert 'Not implemented yet (Phase 5): transaction code 05' in capsys.readouterr().out
        assert alice.credit == Decimal('100.00')
        assert bob.credit == Decimal('50.00')

    def test_be_11_add_credit_transaction(self):
        self.backend.user_store.users = [User('Alice', 'FS', Decimal('100.00'))]
        self.backend.apply_transaction('06 Alice FS 50.00')
        assert self.backend.user_store.users == [User('Alice', 'FS', Decimal('150.00'))]

    def test_be_12_unknown_transaction(self):
        with pytest.raises(ValueError, match='unknown transaction code'):
            self.backend.apply_transaction('99 invalid')

    def test_be_13_save_all(self, master_files):
        self.backend.user_store.users = [User('Alice', 'FS', Decimal('100.00'))]
        self.backend.transaction_manager.games = [Game('Minecraft', 'Alice', Decimal('20.00'))]
        self.backend.transaction_manager.collections = [GameOwnership('Portal', 'Alice')]
        self.backend.save_all(*master_files[4:])
        assert master_files[4].read_text(encoding='utf-8') == 'Alice'.ljust(15) + ' FS 000100.00\nEND\n'
        assert master_files[5].read_text(encoding='utf-8') == 'Minecraft'.ljust(26) + ' ' + 'Alice'.ljust(15) + ' 020.00\nEND\n'
        assert master_files[6].read_text(encoding='utf-8') == 'Portal'.ljust(26) + ' ' + 'Alice'.ljust(15) + '\nEND\n'

    def test_be_14_apply_create(self):
        self.backend._apply_create('Alice FS 100.00')
        assert self.backend.user_store.users == [User('Alice', 'FS', Decimal('100.00'))]

    def test_be_15_apply_duplicate_create(self, capsys):
        self.backend.user_store.users = [User('Alice', 'FS', Decimal('100.00'))]
        self.backend._apply_create('Alice BS 50.00')
        assert self.backend.user_store.users == [User('Alice', 'FS', Decimal('100.00'))]
        assert "Create failed: 'Alice' already exists" in capsys.readouterr().out

    def test_be_16_apply_delete(self):
        self.backend.user_store.users = [User('Alice', 'FS', Decimal('100.00'))]
        self.backend.transaction_manager.games = [Game('Minecraft', 'Alice', Decimal('20.00'))]
        self.backend.transaction_manager.collections = [GameOwnership('Portal', 'Alice')]
        self.backend._apply_delete('Alice FS 100.00')
        assert self.backend.user_store.users == []
        assert self.backend.transaction_manager.games == []
        assert self.backend.transaction_manager.collections == []

    def test_be_17_apply_missing_delete(self, capsys):
        self.backend.user_store.users = [User('Alice', 'FS', Decimal('100.00'))]
        self.backend._apply_delete('Bob FS 0.00')
        assert self.backend.user_store.users == [User('Alice', 'FS', Decimal('100.00'))]
        assert "Delete failed: 'Bob' does not exist" in capsys.readouterr().out

    def test_be_18_apply_add_credit(self):
        self.backend.user_store.users = [User('Alice', 'FS', Decimal('100.00'))]
        self.backend._apply_add_credit('Alice FS 50.00')
        assert self.backend.user_store.users[0].credit == Decimal('150.00')

    def test_be_19_apply_missing_add_credit(self, capsys):
        self.backend.user_store.users = [User('Alice', 'FS', Decimal('100.00'))]
        self.backend._apply_add_credit('Bob FS 50.00')
        assert self.backend.user_store.users[0].credit == Decimal('100.00')
        assert "Add credit failed for 'Bob'" in capsys.readouterr().out

    def test_be_20_apply_excess_credit(self, capsys):
        self.backend.user_store.users = [User('Alice', 'FS', Decimal('999999.99'))]
        self.backend._apply_add_credit('Alice FS 1.00')
        assert self.backend.user_store.users[0].credit == Decimal('999999.99')
        assert "Add credit failed for 'Alice'" in capsys.readouterr().out


class TestMain:
    def test_mn_01_custom_paths(self, master_files):
        assert main([str(path) for path in master_files]) == 0
        assert master_files[4].read_text(encoding='utf-8') == 'Alice'.ljust(15) + ' FS 000150.00\nEND\n'
        assert all(path.exists() for path in master_files[4:])

    def test_mn_02_default_paths(self, master_files, monkeypatch):
        monkeypatch.chdir(master_files[0].parent)
        assert main([]) == 0
        assert all(path.exists() for path in master_files[4:])
        assert master_files[4].read_text(encoding='utf-8') == 'Alice'.ljust(15) + ' FS 000150.00\nEND\n'

    def test_mn_03_missing_input(self, master_files, capsys):
        master_files[0].unlink()
        assert main([str(path) for path in master_files]) == 1
        assert 'Fatal error reading input files:' in capsys.readouterr().out
        assert not any(path.exists() for path in master_files[4:])

    def test_mn_04_malformed_input(self, master_files, capsys):
        master_files[0].write_text('Alice FS\nEND\n', encoding='utf-8')
        assert main([str(path) for path in master_files]) == 1
        assert 'Fatal error reading input files:' in capsys.readouterr().out
        assert not any(path.exists() for path in master_files[4:])

    def test_mn_05_module_entry_point(self, master_files, monkeypatch):
        script = str(Path(backend_module.__file__).resolve())
        monkeypatch.setattr(sys, 'argv', [script] + [str(path) for path in master_files])
        with pytest.raises(SystemExit) as error:
            runpy.run_path(script, run_name='__main__')
        assert error.value.code == 0
        assert all(path.exists() for path in master_files[4:])
