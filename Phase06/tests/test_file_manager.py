from decimal import Decimal

import pytest

from file_manager import FileManager
from models import Game, GameOwnership


class TestFileManager:
    def setup_method(self):
        self.manager = FileManager()

    def test_fm_01_read_game(self, tmp_path):
        path = tmp_path / 'games.txt'
        path.write_text('Super Mario Alice 020.00\nEND\n', encoding='utf-8')
        assert self.manager.readGames(path) == [Game('Super Mario', 'Alice', Decimal('20.00'))]

    def test_fm_02_read_empty_games(self, tmp_path):
        path = tmp_path / 'games.txt'
        path.write_text('END\n', encoding='utf-8')
        assert self.manager.readGames(path) == []

    def test_fm_03_read_malformed_game(self, tmp_path):
        path = tmp_path / 'games.txt'
        path.write_text('Minecraft Alice\nEND\n', encoding='utf-8')
        with pytest.raises(ValueError):
            self.manager.readGames(path)

    def test_fm_04_read_collection(self, tmp_path):
        path = tmp_path / 'collection.txt'
        path.write_text('Super Mario Alice\nEND\n', encoding='utf-8')
        assert self.manager.readCollections(path) == [GameOwnership('Super Mario', 'Alice')]

    def test_fm_05_read_empty_collection(self, tmp_path):
        path = tmp_path / 'collection.txt'
        path.write_text('END\n', encoding='utf-8')
        assert self.manager.readCollections(path) == []

    def test_fm_06_read_malformed_collection(self, tmp_path):
        path = tmp_path / 'collection.txt'
        path.write_text('Minecraft\nEND\n', encoding='utf-8')
        with pytest.raises(ValueError):
            self.manager.readCollections(path)

    def test_fm_07_write_games(self, tmp_path):
        path = tmp_path / 'games.txt'
        self.manager.writeGames(path, [Game('Super Mario', 'Alice', Decimal('20.00'))])
        expected = 'Super Mario'.ljust(26) + ' ' + 'Alice'.ljust(15) + ' 020.00\nEND\n'
        assert path.read_text(encoding='utf-8') == expected
        assert len(expected.splitlines()[0]) == 49

    def test_fm_08_write_empty_games(self, tmp_path):
        path = tmp_path / 'games.txt'
        self.manager.writeGames(path, [])
        assert path.read_text(encoding='utf-8') == 'END\n'

    def test_fm_09_write_collections(self, tmp_path):
        path = tmp_path / 'collection.txt'
        self.manager.writeCollections(path, [GameOwnership('Super Mario', 'Alice')])
        expected = 'Super Mario'.ljust(26) + ' ' + 'Alice'.ljust(15) + '\nEND\n'
        assert path.read_text(encoding='utf-8') == expected
        assert len(expected.splitlines()[0]) == 42

    def test_fm_10_write_empty_collection(self, tmp_path):
        path = tmp_path / 'collection.txt'
        self.manager.writeCollections(path, [])
        assert path.read_text(encoding='utf-8') == 'END\n'

    def test_fm_11_read_record_lines(self, tmp_path):
        path = tmp_path / 'games.txt'
        path.write_text('Minecraft Alice 020.00\n\nEND\nPortal Bob 010.00\n', encoding='utf-8')
        assert self.manager._readRecordLines(path) == ['Minecraft Alice 020.00']

    def test_fm_12_read_missing_file(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            self.manager._readRecordLines(tmp_path / 'missing.txt')

    def test_fm_13_write_record_lines(self, tmp_path):
        path = tmp_path / 'games.txt'
        records = ['Minecraft Alice 020.00', 'Portal Bob 010.00']
        self.manager._writeRecordLines(path, records)
        assert path.read_text(encoding='utf-8') == '\n'.join(records) + '\nEND\n'

    def test_fm_14_overwrite_file(self, tmp_path):
        path = tmp_path / 'games.txt'
        path.write_text('Old record\nEND\n', encoding='utf-8')
        self.manager._writeRecordLines(path, ['New record'])
        assert path.read_text(encoding='utf-8') == 'New record\nEND\n'
