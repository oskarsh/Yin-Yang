import logging
import unittest

from yin_yang import theme_switcher


class _FailingPlugin:
    name = 'Failing'

    def set_mode(self, dark: bool):
        raise RuntimeError('plugin failed')


class ThemeSwitcherTest(unittest.TestCase):
    def test_plugin_error_is_logged(self):
        with self.assertLogs(theme_switcher.logger, level=logging.ERROR) as logs:
            theme_switcher._set_plugin_mode(_FailingPlugin(), True)

        record = logs.records[0]
        self.assertEqual('Error while changing theme in Failing', record.getMessage())
        # the plugin's exception and traceback are attached to the log record
        self.assertIsInstance(record.exc_info[1], RuntimeError)
        self.assertEqual('plugin failed', str(record.exc_info[1]))


if __name__ == '__main__':
    unittest.main()
