import pytest

from error_logger import ErrorLogger


class TestErrorLogger:
    def test_el_01_transaction_error(self, capsys):
        result = ErrorLogger.logTransactionError('Buy', 'Game unavailable', 'TX01')
        assert result is None
        assert capsys.readouterr().out == 'ERROR: Buy: Game unavailable: TX01\n'

    def test_el_02_fatal_error(self, capsys):
        with pytest.raises(SystemExit) as error:
            ErrorLogger.logFatalError('File', 'Missing file', 'users.txt')
        assert error.value.code == 1
        assert capsys.readouterr().out == 'ERROR: File: Missing file: users.txt\n'
