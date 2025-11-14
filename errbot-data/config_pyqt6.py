import logging

# PyQt6 后端配置
# 使用 PyQt6 后端连接到桌面 GUI
BACKEND = "PyQt6"

# Bot 数据存储目录
BOT_DATA_DIR = "errbot-data"

# Bot 日志文件路径
BOT_LOG_FILE = "errbot-data\errbot.log"

# Bot 日志级别
BOT_LOG_LEVEL = logging.INFO

# Bot 身份配置
BOT_IDENTITY = {
    # Bot 用户名
    'username': '@errbot',
}

# 设置管理员
# 将 @CHANGE_ME 替换为你的用户名
BOT_ADMINS = (
    "@admin",
)

# 启用 Webserver 插件用于 Web UI
# 访问 http://localhost:3141 查看 Web 界面
WEBSERVER = {
    'HOST': '0.0.0.0',
    'PORT': 3141,
    'SSL': False,
}

# 自动安装插件依赖
AUTOINSTALL_DEPS = True

# 异步模式，提高性能
BOT_ASYNC = True
BOT_ASYNC_POOLSIZE = 10

# 插件回调顺序
PLUGINS_CALLBACK_ORDER = (None,)

# 核心插件配置
CORE_PLUGINS = ("ACLs", "Backup", "Help", "Health", "Utils")

# 插件索引
BOT_PLUGIN_INDEXES = ("https://errbot.io/repos.json",)

# 额外插件目录
BOT_EXTRA_PLUGIN_DIR = None

# 存储类型
STORAGE = "Shelf"

# 文本模式设置
TEXT_DEMO_MODE = False