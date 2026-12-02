"""
title: yin_yang
description: yin_yang provides an easy way to toggle between light and dark
mode for your kde desktop. It also themes your vscode and
all other qt application with it.
author: oskarsh
date: 21.12.2018
license: MIT
"""
from datetime import datetime
import logging
import time
from threading import Thread

from .plugins.notify import Notification
from .daemon_handler import update_times
from .meta import PluginKey
from .config import config, plugins

logger = logging.getLogger(__name__)


def should_be_dark(time_current: time, time_light: time, time_dark: time) -> bool:
    """Compares two times with current time"""

    if time_light < time_dark:
        return not (time_light <= time_current < time_dark)
    else:
        return time_dark <= time_current < time_light


def set_mode(dark: bool, force=False):
    """Activates light or dark theme"""

    update_times()
    if not force and dark == config.dark_mode:
        return

    logger.info(f'Switching to {"dark" if dark else "light"} mode.')
    for p in plugins:
        if config.get_plugin_key(p.name, PluginKey.ENABLED):
            if force and isinstance(p, Notification):
                # skip sound and notify on apply settings
                continue
            logger.info(f'Changing theme in plugin {p.name}')
            p_thread = Thread(target=_set_plugin_mode, args=[p, dark], name=p.name)
            p_thread.start()

    config.dark_mode = dark


def _set_plugin_mode(plugin, dark: bool):
    """Runs in the plugin's thread, so errors reach the log instead of only stderr"""

    try:
        plugin.set_mode(dark)
    except Exception:
        logger.exception(f'Error while changing theme in {plugin.name}')


def set_desired_theme(force: bool = False):
    time_light, time_dark = config.times
    set_mode(should_be_dark(
        datetime.now().time(),
        time_light,
        time_dark
    ), force)
