import unittest
from unittest.mock import AsyncMock, patch

from aiogram import Bot
from sqlalchemy.ext.asyncio import AsyncSession

# The function to test
from autofilter_bot.bot.handlers.search import get_file_handler


class TestVerificationFlow(unittest.IsolatedAsyncioTestCase):
    @patch("autofilter_bot.bot.handlers.search.send_file", new_callable=AsyncMock)
    @patch("autofilter_bot.bot.handlers.search.start_verification", new_callable=AsyncMock)
    @patch("autofilter_bot.bot.handlers.search.is_premium_user", new_callable=AsyncMock)
    @patch("autofilter_bot.bot.handlers.search.is_verified_b", new_callable=AsyncMock)
    @patch("autofilter_bot.bot.handlers.search.is_verified_a", new_callable=AsyncMock)
    async def test_unverified_user_gets_prompted_for_A(
        self,
        mock_is_verified_a,
        mock_is_verified_b,
        mock_is_premium_user,
        mock_start_verification,
        mock_send_file,
    ):
        """Test that a user who is not premium and not verified at all is prompted for Shortener A."""
        # Arrange
        mock_is_premium_user.return_value = False
        mock_is_verified_a.return_value = False
        mock_is_verified_b.return_value = False

        bot_mock = AsyncMock(spec=Bot)
        session_mock = AsyncMock(spec=AsyncSession)
        callback_mock = AsyncMock()
        callback_mock.from_user.id = 123
        callback_mock.data = "get_file:1"

        # Act
        await get_file_handler(callback_mock, bot_mock, session_mock)

        # Assert
        mock_is_premium_user.assert_called_once_with(session_mock, 123)
        mock_is_verified_b.assert_called_once_with(123)
        mock_is_verified_a.assert_called_once_with(123)
        mock_start_verification.assert_called_once_with(bot_mock, 123, 1, "A")
        mock_send_file.assert_not_called()
        callback_mock.answer.assert_called_once_with(
            "Please complete the verification step.", show_alert=True
        )

    @patch("autofilter_bot.bot.handlers.search.send_file", new_callable=AsyncMock)
    @patch("autofilter_bot.bot.handlers.search.start_verification", new_callable=AsyncMock)
    @patch("autofilter_bot.bot.handlers.search.is_premium_user", new_callable=AsyncMock)
    @patch("autofilter_bot.bot.handlers.search.is_verified_b", new_callable=AsyncMock)
    @patch("autofilter_bot.bot.handlers.search.is_verified_a", new_callable=AsyncMock)
    async def test_verified_a_user_gets_prompted_for_B(
        self,
        mock_is_verified_a,
        mock_is_verified_b,
        mock_is_premium_user,
        mock_start_verification,
        mock_send_file,
    ):
        """Test that a user verified with A is prompted for Shortener B."""
        # Arrange
        mock_is_premium_user.return_value = False
        mock_is_verified_a.return_value = True
        mock_is_verified_b.return_value = False

        bot_mock = AsyncMock(spec=Bot)
        session_mock = AsyncMock(spec=AsyncSession)
        callback_mock = AsyncMock()
        callback_mock.from_user.id = 123
        callback_mock.data = "get_file:1"

        # Act
        await get_file_handler(callback_mock, bot_mock, session_mock)

        # Assert
        mock_start_verification.assert_called_once_with(bot_mock, 123, 1, "B")
        mock_send_file.assert_not_called()
        callback_mock.answer.assert_called_once_with(
            "Please complete the second verification step.", show_alert=True
        )

    @patch("autofilter_bot.bot.handlers.search.send_file", new_callable=AsyncMock)
    @patch("autofilter_bot.bot.handlers.search.start_verification", new_callable=AsyncMock)
    @patch("autofilter_bot.bot.handlers.search.is_premium_user", new_callable=AsyncMock)
    @patch("autofilter_bot.bot.handlers.search.is_verified_b", new_callable=AsyncMock)
    @patch("autofilter_bot.bot.handlers.search.is_verified_a", new_callable=AsyncMock)
    async def test_verified_b_user_gets_file(
        self,
        mock_is_verified_a,
        mock_is_verified_b,
        mock_is_premium_user,
        mock_start_verification,
        mock_send_file,
    ):
        """Test that a user fully verified with B gets the file directly."""
        # Arrange
        mock_is_premium_user.return_value = False
        mock_is_verified_b.return_value = True
        # is_verified_a should not even be called if is_verified_b is true

        bot_mock = AsyncMock(spec=Bot)
        session_mock = AsyncMock(spec=AsyncSession)
        callback_mock = AsyncMock()
        callback_mock.from_user.id = 123
        callback_mock.data = "get_file:1"

        # Act
        await get_file_handler(callback_mock, bot_mock, session_mock)

        # Assert
        mock_is_verified_a.assert_not_called()
        mock_start_verification.assert_not_called()
        mock_send_file.assert_called_once_with(bot_mock, 123, session_mock, 1)
        callback_mock.answer.assert_called_once()


if __name__ == "__main__":
    unittest.main()
