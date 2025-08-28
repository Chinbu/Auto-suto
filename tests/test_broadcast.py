import unittest
from unittest.mock import AsyncMock, patch

from aiogram import Bot
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.storage.base import StorageKey  # Import StorageKey
from sqlalchemy.ext.asyncio import AsyncSession

from autofilter_bot.bot.handlers.premium_admin import broadcast_confirm
from autofilter_bot.bot.states import Broadcast


class TestBroadcastFlow(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.bot = AsyncMock(spec=Bot)
        self.bot.id = 42  # Mock bot needs an ID for the key
        # A key is required for FSMContext, and it must be a StorageKey object
        self.fsm_key = StorageKey(bot_id=self.bot.id, chat_id=999, user_id=999)
        self.storage = MemoryStorage()
        self.state = FSMContext(storage=self.storage, key=self.fsm_key)

    @patch("autofilter_bot.bot.handlers.premium_admin.get_all_user_ids", new_callable=AsyncMock)
    async def test_broadcast_logic(self, mock_get_all_user_ids):
        """Test that the broadcast confirmation handler iterates and sends messages."""
        # Arrange
        user_ids = [123, 456, 789]
        mock_get_all_user_ids.return_value = user_ids

        await self.state.set_state(Broadcast.waiting_for_confirmation)
        # The chat_id here is the admin's chat where the original message is
        await self.state.update_data(message_id=100, chat_id=999)

        session_mock = AsyncMock(spec=AsyncSession)
        callback_mock = AsyncMock()
        callback_mock.message.edit_text = AsyncMock()
        callback_mock.message.answer = AsyncMock()

        # Act
        await broadcast_confirm(callback_mock, self.bot, self.state, session_mock)

        # Assert
        mock_get_all_user_ids.assert_called_once_with(session_mock)
        self.assertEqual(self.bot.copy_message.call_count, len(user_ids))
        self.bot.copy_message.assert_any_call(
            chat_id=123, from_chat_id=999, message_id=100
        )
        self.bot.copy_message.assert_any_call(
            chat_id=456, from_chat_id=999, message_id=100
        )
        self.bot.copy_message.assert_any_call(
            chat_id=789, from_chat_id=999, message_id=100
        )

        # Check that a summary message was sent at the end
        callback_mock.message.answer.assert_called_once()
        final_message = callback_mock.message.answer.call_args[0][0]
        self.assertIn("Broadcast Complete", final_message)
        self.assertIn(f"Sent to {len(user_ids)}/{len(user_ids)} users.", final_message)


if __name__ == "__main__":
    unittest.main()
