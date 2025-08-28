import unittest
from unittest.mock import AsyncMock, patch

from aiogram import Bot
from sqlalchemy.ext.asyncio import AsyncSession

# Functions to test
from autofilter_bot.bot.handlers.search import get_file_handler
from autofilter_bot.bot.handlers.premium_admin import approve_payment_handler


class TestPremiumFlow(unittest.IsolatedAsyncioTestCase):
    @patch("autofilter_bot.bot.handlers.search.send_file", new_callable=AsyncMock)
    @patch("autofilter_bot.bot.handlers.search.start_verification", new_callable=AsyncMock)
    @patch("autofilter_bot.bot.handlers.search.is_premium_user", new_callable=AsyncMock)
    async def test_premium_user_bypasses_verification(
        self, mock_is_premium_user, mock_start_verification, mock_send_file
    ):
        """Test that a premium user gets the file directly, bypassing all checks."""
        # Arrange
        mock_is_premium_user.return_value = True

        bot_mock = AsyncMock(spec=Bot)
        session_mock = AsyncMock(spec=AsyncSession)
        callback_mock = AsyncMock()
        callback_mock.from_user.id = 123
        callback_mock.data = "get_file:1"

        # Act
        await get_file_handler(callback_mock, bot_mock, session_mock)

        # Assert
        mock_is_premium_user.assert_called_once_with(session_mock, 123)
        mock_start_verification.assert_not_called()
        mock_send_file.assert_called_once_with(bot_mock, 123, session_mock, 1)
        callback_mock.answer.assert_called_once()


    @patch("autofilter_bot.bot.handlers.premium_admin.is_admin", new_callable=AsyncMock)
    @patch("autofilter_bot.bot.handlers.premium_admin.grant_premium", new_callable=AsyncMock)
    async def test_approve_payment_handler(
        self, mock_grant_premium, mock_is_admin
    ):
        """Test that the approval handler calls grant_premium and notifies the user."""
        # Arrange
        mock_is_admin.return_value = True
        mock_grant_premium.return_value = True

        bot_mock = AsyncMock(spec=Bot)
        session_mock = AsyncMock(spec=AsyncSession)
        callback_mock = AsyncMock()
        callback_mock.from_user.id = 999  # Admin ID
        callback_mock.from_user.full_name = "Test Admin"
        callback_mock.data = "approve_payment:123:1"  # user_id: 123, plan_id: 1
        callback_mock.message.caption = "Payment submission"

        # Act
        await approve_payment_handler(callback_mock, bot_mock, session_mock)

        # Assert
        mock_is_admin.assert_called_once_with(session_mock, 999)
        mock_grant_premium.assert_called_once_with(session_mock, 123, 1, 999)
        bot_mock.send_message.assert_called_once_with(
            123, "Congratulations! Your premium plan has been approved and is now active."
        )
        callback_mock.message.edit_caption.assert_called_once()
        callback_mock.answer.assert_called_with("Payment approved!", show_alert=True)


if __name__ == "__main__":
    unittest.main()
