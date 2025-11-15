import logging
import os

# This is a minimal configuration to get you started with the Text mode.
# If you want to connect Errbot to chat services, checkout
# the options in the more complete config-template.py from here:
# https://raw.githubusercontent.com/errbotio/errbot/master/errbot/config-template.py

BACKEND = "Text"  # Errbot will start in text mode (console only mode) and will answer commands from there.

# 修复路径设置，使用当前目录的绝对路径
current_dir = os.path.dirname(os.path.abspath(__file__))
BOT_DATA_DIR = os.path.join(current_dir, "data")
BOT_EXTRA_PLUGIN_DIR = os.path.join(current_dir, "plugins")
BOT_EXTRA_BACKEND_DIR = os.path.join(current_dir, "backend-plugins")

BOT_LOG_FILE = os.path.join(current_dir, "errbot.log")
BOT_LOG_LEVEL = logging.INFO

BOT_ADMINS = (
    "@CHANGE_ME",
)  # Don't leave this as "@CHANGE_ME" if you connect your errbot to a chat system!!

# Enable Webserver plugin for Web UI
# Access the web interface at http://localhost:3141
WEBSERVER = {
    "HOST": "0.0.0.0",
    "PORT": 3141,
    "SSL": {
        "enabled": False,
        "host": "0.0.0.0",
        "port": 3142,
        "certificate": "",
        "key": "",
    },
}
