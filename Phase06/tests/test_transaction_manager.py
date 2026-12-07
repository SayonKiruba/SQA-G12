from decimal import Decimal
from types import SimpleNamespace

from models import User, Game, GameOwnership
from transaction_manager import TransactionManager


class TestTransactionManager:
    def setup_method(self):
        self.manager = TransactionManager()
        self.game = Game('Minecraft', 'Alice', Decimal('20.00'))
        self.transaction = SimpleNamespace(game_name='Minecraft', seller='Alice',
                                           buyer='Bob', price=Decimal('20.00'))

    def test_tm_01_initialize(self):
        assert self.manager.users == []
        assert self.manager.games == []
        assert self.manager.collections == []

    def test_tm_02_load_data(self):
        users = [User('Alice', 'FS', Decimal('100.00'))]
        games = [self.game]
        collections = [GameOwnership('Portal', 'Bob')]
        self.manager.loadData(users, games, collections)
        assert self.manager.users == users
        assert self.manager.games == games
        assert self.manager.collections == collections

    def test_tm_03_find_existing_game(self):
        self.manager.games = [self.game]
        assert self.manager.findGame('Minecraft', 'Alice') is self.game

    def test_tm_04_find_missing_game(self):
        self.manager.games = [self.game]
        assert self.manager.findGame('Portal', 'Alice') is None

    def test_tm_05_find_wrong_seller(self):
        self.manager.games = [self.game]
        assert self.manager.findGame('Minecraft', 'Bob') is None

    def test_tm_06_owns_game(self):
        self.manager.collections = [GameOwnership('Minecraft', 'Bob')]
        assert self.manager.ownsGame('Bob', 'Minecraft') is True

    def test_tm_07_does_not_own_game(self):
        self.manager.collections = [GameOwnership('Portal', 'Bob'),
                                    GameOwnership('Minecraft', 'Alice')]
        assert self.manager.ownsGame('Bob', 'Minecraft') is False

    def test_tm_08_sell_new_game(self):
        assert self.manager.sellGame(self.transaction) is True
        assert self.manager.games == [self.game]

    def test_tm_09_sell_duplicate_game(self, capsys):
        self.manager.games = [self.game]
        assert self.manager.sellGame(self.transaction) is False
        assert self.manager.games == [self.game]
        assert 'ERROR: Sell: seller already has this game for sale:' in capsys.readouterr().out

    def test_tm_10_buy_available_game(self):
        self.manager.games = [self.game]
        self.manager.collections = [GameOwnership('Portal', 'Bob')]
        assert self.manager.buyGame(self.transaction) is True
        assert self.manager.games == []
        assert self.manager.collections == [GameOwnership('Portal', 'Bob'),
                                            GameOwnership('Minecraft', 'Bob')]

    def test_tm_11_buy_unavailable_game(self, capsys):
        assert self.manager.buyGame(self.transaction) is False
        assert self.manager.games == []
        assert self.manager.collections == []
        assert 'ERROR: Buy: game is not for sale:' in capsys.readouterr().out

    def test_tm_12_buy_already_owned_game(self, capsys):
        self.manager.games = [self.game]
        self.manager.collections = [GameOwnership('Minecraft', 'Bob')]
        assert self.manager.buyGame(self.transaction) is False
        assert self.manager.games == [self.game]
        assert self.manager.collections == [GameOwnership('Minecraft', 'Bob')]
        assert 'ERROR: Buy: buyer already owns this game:' in capsys.readouterr().out

    def test_tm_13_remove_user_games(self):
        other_game = Game('Portal', 'Bob', Decimal('10.00'))
        self.manager.games = [self.game, other_game]
        self.manager.collections = [GameOwnership('Portal', 'Alice'),
                                    GameOwnership('Minecraft', 'Bob')]
        self.manager.removeUserGames('Alice')
        assert self.manager.games == [other_game]
        assert self.manager.collections == [GameOwnership('Minecraft', 'Bob')]

    def test_tm_14_remove_user_without_games(self):
        self.manager.games = [self.game]
        self.manager.collections = [GameOwnership('Portal', 'Alice')]
        self.manager.removeUserGames('Bob')
        assert self.manager.games == [self.game]
        assert self.manager.collections == [GameOwnership('Portal', 'Alice')]
