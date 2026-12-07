from decimal import Decimal

from models import User, Game, GameOwnership


class TestUser:
    def test_md_01_initialize_user(self):
        user = User('Alice', 'FS', Decimal('100.00'))
        assert user.username == 'Alice'
        assert user.user_type == 'FS'
        assert user.credit == Decimal('100.00')


class TestGame:
    def test_md_02_initialize_game(self):
        game = Game('Minecraft', 'Alice', Decimal('20.00'))
        assert game.name == 'Minecraft'
        assert game.seller == 'Alice'
        assert game.price == Decimal('20.00')


class TestGameOwnership:
    def test_md_03_initialize_ownership(self):
        ownership = GameOwnership('Minecraft', 'Bob')
        assert ownership.game_name == 'Minecraft'
        assert ownership.owner == 'Bob'
