import logging
import unittest
from unittest.mock import patch

from yin_yang import notification_handler
from yin_yang.notification_handler import NotificationHandler


class NotificationHandlerTest(unittest.TestCase):
    def _record(self, msg, *args):
        return logging.LogRecord('test', logging.ERROR, __file__, 1, msg, args, None)

    @patch.object(notification_handler, 'QDBusConnection')
    @patch.object(notification_handler, 'create_dbus_message')
    def test_sends_formatted_message(self, create_message, _connection):
        NotificationHandler().emit(self._record('Error in %s: %s', 'Custom', 'boom'))

        create_message.assert_called_once_with('ERROR', 'Error in Custom: boom')

    @patch.object(notification_handler, 'QDBusConnection')
    def test_does_not_raise_when_sending_fails(self, connection):
        connection.sessionBus.side_effect = RuntimeError('no session bus')
        handler = NotificationHandler()

        with patch.object(handler, 'handleError') as handle_error:
            handler.emit(self._record('message'))

        handle_error.assert_called_once()


if __name__ == '__main__':
    unittest.main()
