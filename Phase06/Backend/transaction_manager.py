"""
transaction_manager.py - applies transactions to the data held in memory.

GAMES PART ONLY for now: loading the game data, finding games, ownership checks,
selling and buying. Teammates add the user methods (createUser, deleteUser,
refund, addCredit, findUser, processTransaction ...) to this same class.

A "transaction" passed to sellGame/buyGame is any object with the attributes
game_name, seller, buyer and price (the parsed transaction record).
Rule violations are printed through ErrorLogger and the method returns False.
"""

from error_logger import ErrorLogger
from models import GameOwnership, Game
from decimal import Decimal


class TransactionManager:
    """Holds users, game listings and ownership records and applies transactions to them."""

    def __init__(self):
        """Start with no users, no games for sale and no owned games."""
        self.users = []          # list of User (managed by the user methods)
        self.games = []          # list of Game for sale
        self.collections = []    # list of GameOwnership

    def loadData(self, users, games, collections):
        """Store the loaded accounts, game listings and ownership records for processing."""
        self.users = users
        self.games = games
        self.collections = collections

    # ---------- queries ----------

    def findGame(self, gameName, seller):
        """Return the listing with this game name and seller, or None."""
        for game in self.games:
            if game.name == gameName and game.seller == seller:
                return game
        return None

    def ownsGame(self, username, gameName):
        """Return True if this user already owns this game."""
        return any(ownership.owner == username and ownership.game_name == gameName
                   for ownership in self.collections)

    # ---------- transactions ----------

    def sellGame(self, transaction):
        """List a game for sale; returns False (and logs) if this seller already lists it."""
        seller = self._findUser(transaction.seller)
        if seller is not None and seller.user_type not in ("AA", "FS", "SS"):
            ErrorLogger.logTransactionError(
                "Sell", "seller account type cannot sell", transaction)
            return False
        if self.users and seller is None:
            ErrorLogger.logTransactionError(
                "Sell", "seller does not exist", transaction)
            return False
        price = transaction.price
        if price is not None and (price < 0 or price > Decimal("999.99")):
            ErrorLogger.logTransactionError(
                "Sell", "invalid sale price", transaction)
            return False
        if self.findGame(transaction.game_name, transaction.seller):
            ErrorLogger.logTransactionError(
                "Sell", "seller already has this game for sale", transaction)
            return False
        self.games.append(Game(transaction.game_name, transaction.seller, transaction.price))
        return True

    def buyGame(self, transaction):
        """
        Move a game from the for-sale list into the buyer's collection.
        Returns False (and logs) if the listing does not exist or the buyer owns the game.
        """
        listing = self.findGame(transaction.game_name, transaction.seller)
        if listing is None:
            ErrorLogger.logTransactionError("Buy", "game is not for sale", transaction)
            return False
        if self.ownsGame(transaction.buyer, transaction.game_name):
            ErrorLogger.logTransactionError("Buy", "buyer already owns this game", transaction)
            return False

        if self.users:
            buyer = self._findUser(transaction.buyer)
            seller = self._findUser(transaction.seller)
            if buyer is None:
                ErrorLogger.logTransactionError("Buy", "buyer does not exist", transaction)
                return False
            if seller is None:
                ErrorLogger.logTransactionError("Buy", "seller does not exist", transaction)
                return False
            if buyer.user_type not in ("AA", "FS", "BS"):
                ErrorLogger.logTransactionError(
                    "Buy", "buyer account type cannot buy", transaction)
                return False
            if buyer.credit < listing.price:
                ErrorLogger.logTransactionError("Buy", "insufficient buyer credit", transaction)
                return False
            if seller.credit + listing.price > Decimal("999999.99"):
                ErrorLogger.logTransactionError("Buy", "seller credit limit exceeded", transaction)
                return False

        self.games.remove(listing)
        self.collections.append(GameOwnership(transaction.game_name, transaction.buyer))
        if self.users:
            buyer.credit -= listing.price
            seller.credit += listing.price
        return True

    def refund(self, transaction):
        """Transfer a refund amount from the seller to the buyer."""
        amount = transaction.amount
        if amount <= 0:
            ErrorLogger.logTransactionError(
                "Refund", "invalid refund amount", transaction)
            return False
        if not self.users:
            return True

        buyer = self._findUser(transaction.buyer)
        seller = self._findUser(transaction.seller)
        if buyer is None:
            ErrorLogger.logTransactionError("Refund", "buyer does not exist", transaction)
            return False
        if seller is None:
            ErrorLogger.logTransactionError("Refund", "seller does not exist", transaction)
            return False
        if seller.credit < amount:
            ErrorLogger.logTransactionError("Refund", "insufficient seller credit", transaction)
            return False
        if buyer.credit + amount > Decimal("999999.99"):
            ErrorLogger.logTransactionError("Refund", "buyer credit limit exceeded", transaction)
            return False

        seller.credit -= amount
        buyer.credit += amount
        return True

    def _findUser(self, username):
        if username is None:
            return None
        return next((user for user in self.users if user.username == username), None)

    def removeUserGames(self, username):
        """Cancel a deleted user's games for sale and drop the games they owned (deleteUser calls this)."""
        self.games = [game for game in self.games if game.seller != username]
        self.collections = [o for o in self.collections if o.owner != username]