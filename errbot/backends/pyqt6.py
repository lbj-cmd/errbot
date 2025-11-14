import logging
import sys
from typing import List, Optional, Union

from errbot.backends.base import (
    OFFLINE,
    ONLINE,
    Identifier,
    Message,
    Person,
    Presence,
    Room,
    RoomOccupant,
)
from errbot.core import ErrBot
from errbot.rendering import ansi

# 导入 PyQt6 相关模块
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTextEdit,
    QLineEdit,
    QPushButton,
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QObject
from PyQt6.QtGui import QTextCursor
from PyQt6.QtGui import QFont, QTextCharFormat, QColor

log = logging.getLogger(__name__)

class PyQt6Person(Person):
    """
    Simple Person implementation for PyQt6 backend.
    """
    def __init__(self, person):
        self._person = person
        self._client = "pyqt6"
        self._nick = person
        self._fullname = person
        self._email = ""

    @property
    def person(self) -> str:
        return self._person

    @property
    def client(self) -> str:
        return self._client

    @property
    def nick(self) -> str:
        return self._nick

    @property
    def fullname(self) -> str:
        return self._fullname

    @property
    def email(self) -> str:
        return self._email

    @property
    def aclattr(self) -> str:
        return str(self)

    def __str__(self):
        return "@" + self._person

    def __eq__(self, other):
        if not isinstance(other, Person):
            return False
        return self.person == other.person

    def __hash__(self):
        return self.person.__hash__()

class PyQt6Room(Room):
    """
    Room implementation for PyQt6 backend.
    """
    def __init__(self, name: str, bot: ErrBot):
        self._topic = ""
        self._joined = False
        self.name = name
        self._bot = bot
        self._occupants = []

    def join(self, username: Optional[str] = None, password: Optional[str] = None) -> None:
        self._joined = True

    def leave(self, reason: Optional[str] = None) -> None:
        self._joined = False

    def create(self) -> None:
        self._joined = True

    def destroy(self) -> None:
        self._joined = False

    @property
    def exists(self) -> bool:
        return True

    @property
    def joined(self) -> bool:
        return self._joined

    @property
    def topic(self) -> str:
        return self._topic

    @topic.setter
    def topic(self, topic: str) -> None:
        self._topic = topic

    @property
    def occupants(self) -> List:
        return self._occupants

    def invite(self, *args):
        pass

    def __str__(self):
        return "#" + self.name

    def __eq__(self, other):
        return self.name == other.name

    def __hash__(self):
        return self.name.__hash__()

class PyQt6RoomOccupant(PyQt6Person, RoomOccupant):
    """
    RoomOccupant implementation for PyQt6 backend.
    """
    def __init__(self, person, room):
        super().__init__(person)
        self._room = room

    @property
    def room(self) -> PyQt6Room:
        return self._room

    def __str__(self):
        return f"#{self._room.name}/{self._person}"

    def __eq__(self, other):
        return self.person == other.person and self.room == other.room

    def __hash__(self):
        return self.person.__hash__() + self.room.__hash__()



class QtEventLoop(QThread):
    """
    Qt 事件循环线程
    """
    def __init__(self, app):
        super().__init__()
        self.app = app

    def run(self):
        self.app.exec()

class PyQt6Backend(ErrBot):
    """
    Errbot PyQt6 后端
    """
    def __init__(self, config):
        super().__init__(config)
        log.debug("PyQt6 Backend Init.")

        # 保存实例以便主线程调用
        self.__class__._instance = self

        # 初始化 bot 标识
        if hasattr(self.bot_config, "BOT_IDENTITY") and "username" in self.bot_config.BOT_IDENTITY:
            self.bot_identifier = self.build_identifier(self.bot_config.BOT_IDENTITY["username"])
        else:
            self.bot_identifier = self.build_identifier("@errbot")

        log.debug("Bot username set at %s.", self.bot_identifier)

        # 初始化用户标识
        self.user = self.build_identifier(self.bot_config.BOT_ADMINS[0])

    def serve_forever(self) -> None:
        log.debug("PyQt6 Backend serving forever.")

        # 调用连接回调
        self.connect_callback()
        self.callback_presence(Presence(identifier=self.user, status=ONLINE))

        # 发送欢迎消息
        welcome_msg = """欢迎使用 Errbot PyQt6 后端！
使用 !help 查看可用命令。
"""
        self.send_message(Message(welcome_msg))

        # 进入无限循环等待消息
        import time
        while True:
            time.sleep(0.1)

    def handle_user_message(self, text: str):
        """
        处理用户发送的消息
        """
        # 创建消息对象
        msg = Message(text)
        msg.frm = self.user
        msg.to = self.bot_identifier

        # 调用回调处理消息
        self.callback_message(msg)

    def send_message(self, msg: Message) -> None:
        """
        发送消息到聊天窗口
        """
        super().send_message(msg)

        # 渲染消息为 ANSI 格式
        md_ansi = ansi()
        rendered_msg = md_ansi.convert(msg.body)

        # 移除 ANSI 颜色代码
        import re
        ansi_escape = re.compile(r'\x1B[@-_][0-?]*[ -/]*[@-~]')
        plain_msg = ansi_escape.sub('', rendered_msg)

        # 发送信号到主线程（由 start_pyqt6.py 中的自定义函数处理）

    def build_identifier(self, text_representation: str) -> Union[PyQt6Person, PyQt6Room, PyQt6RoomOccupant]:
        """
        构建标识
        """
        if text_representation.startswith("#"):
            rem = text_representation[1:]
            if "/" in rem:
                room_name, person_name = rem.split("/")
                room = PyQt6Room(room_name, self)
                return PyQt6RoomOccupant(person_name, room)
            return PyQt6Room(rem, self)
        if text_representation.startswith("@"):
            return PyQt6Person(text_representation[1:])
        raise ValueError("标识符必须以 # 或 @ 开头。")

    def build_reply(
        self, msg: Message, text: str = None, private: bool = False, threaded: bool = False
    ) -> Message:
        """
        构建回复消息
        """
        response = self.build_message(text)
        response.frm = self.bot_identifier
        if private:
            response.to = msg.frm
        else:
            response.to = msg.frm.room if isinstance(msg.frm, RoomOccupant) else msg.frm
        return response

    @property
    def mode(self):
        return "pyqt6"

    def query_room(self, room: str) -> PyQt6Room:
        """
        查询房间
        """
        if not room.startswith("#"):
            raise ValueError("房间名称必须以 # 开头。")
        return PyQt6Room(room[1:], self)

    def rooms(self) -> List[PyQt6Room]:
        """
        获取所有房间
        """
        return []

    def change_presence(self, status: str = ONLINE, message: str = "") -> None:
        """
        更改在线状态
        """
        pass

    def disconnect_callback(self) -> None:
        """
        断开连接回调
        """
        super().disconnect_callback()
        self.app.quit()