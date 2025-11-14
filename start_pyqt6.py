#!/usr/bin/env python3
# 启动 Errbot PyQt6 后端

import sys
import os
import traceback
from threading import Thread
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QLineEdit, QPushButton
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt, pyqtSignal, QObject, QThread
from PyQt6.QtGui import QTextCursor

# 添加当前目录到系统路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# 导入 Errbot 核心
from errbot.cli import main

# 定义聊天窗口类
class ChatWindow(QMainWindow):
    message_sent = pyqtSignal(str)  # 信号：用户发送消息
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        # 设置窗口属性
        self.setWindowTitle("Errbot PyQt6 Backend")
        self.setGeometry(100, 100, 800, 600)
        
        # 创建中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建布局
        main_layout = QVBoxLayout(central_widget)
        
        # 聊天显示区域
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setFont(QFont("Consolas", 12))
        main_layout.addWidget(self.chat_display)
        
        # 输入区域
        input_layout = QHBoxLayout()
        self.input_field = QLineEdit()
        self.input_field.setFont(QFont("Consolas", 12))
        self.input_field.returnPressed.connect(self.send_message)
        input_layout.addWidget(self.input_field)
        
        self.send_button = QPushButton("发送")
        self.send_button.setFont(QFont("Consolas", 12))
        self.send_button.clicked.connect(self.send_message)
        input_layout.addWidget(self.send_button)
        
        main_layout.addLayout(input_layout)
        
        # 设置自动滚动
        self.chat_display.textChanged.connect(self.auto_scroll)
        
    def auto_scroll(self):
        """
        自动滚动到聊天窗口底部
        """
        self.chat_display.moveCursor(QTextCursor.MoveOperation.End)
        
    def add_message(self, text: str, is_user: bool = False):
        """
        添加消息到聊天窗口
        :param text: 消息内容
        :param is_user: 是否是用户发送的消息
        """
        if is_user:
            self.chat_display.append(f"<b>你:</b> {text}")
        else:
            self.chat_display.append(f"<b>Errbot:</b> {text}")
        
    def send_message(self):
        """
        发送消息
        """
        text = self.input_field.text().strip()
        if text:
            self.add_message(text, is_user=True)  # 立即在GUI本地回显
            self.message_sent.emit(text)  # 将消息发送给后端
            self.input_field.clear()

# 定义信号类
class ErrbotSignals(QObject):
    message_received = pyqtSignal(str)  # 信号：收到消息

# 定义 Errbot 线程类
class ErrbotThread(QThread):
    def __init__(self, chat_window):
        super().__init__()
        self.chat_window = chat_window
        self.signals = ErrbotSignals()
        
    def run(self):
        """
        运行 Errbot 核心
        """
        try:
            # 设置 Errbot 配置
            sys.argv = [sys.argv[0], "--config", "errbot-data/config_pyqt6.py"]
            
            # 导入 PyQt6Backend 并替换其消息处理
            from errbot.backends.pyqt6 import PyQt6Backend
            original_send_message = PyQt6Backend.send_message
            
            def custom_send_message(self, msg):
                """
                自定义消息发送函数，将消息传递到主线程
                """
                original_send_message(self, msg)
                
                # 渲染消息
                from errbot.rendering import ansi
                md_ansi = ansi()
                rendered_msg = md_ansi.convert(msg.body)
                
                # 移除 ANSI 颜色代码
                import re
                ansi_escape = re.compile(r'\x1B[@-_][0-?]*[ -/]*[@-~]')
                plain_msg = ansi_escape.sub('', rendered_msg)
                
                # 发送信号到主线程
                self.signals.message_received.emit(plain_msg)
            
            PyQt6Backend.send_message = custom_send_message
            
            # 运行 Errbot
            main()
            
        except Exception as e:
            print(f"Errbot 运行失败: {e}")
            traceback.print_exc()

# 定义消息接收事件
class QMessageReceivedEvent(QObject):
    def __init__(self, message):
        super().__init__()
        self.message = message

# 定义事件过滤器
class MessageEventFilter(QObject):
    def __init__(self, chat_window):
        super().__init__()
        self.chat_window = chat_window
    
    def eventFilter(self, obj, event):
        if isinstance(event, QMessageReceivedEvent):
            self.chat_window.add_message(event.message)
            return True
        return super().eventFilter(obj, event)

if __name__ == "__main__":
    try:
        # 1. 创建 QApplication 实例（必须在主线程）
        app = QApplication(sys.argv)
        
        # 2. 创建 ChatWindow
        chat_window = ChatWindow()
        
        # 3. 创建 ErrbotThread
        errbot_thread = ErrbotThread(chat_window)
        
        # 4. 连接信号和槽
        errbot_thread.signals.message_received.connect(chat_window.add_message)
        
        def on_user_message(text):
            chat_window.add_message(text, is_user=True)
            # 发送消息到 Errbot
            from errbot.backends.pyqt6 import PyQt6Backend
            if hasattr(PyQt6Backend, '_instance'):
                PyQt6Backend._instance.handle_user_message(text)
        
        chat_window.message_sent.connect(on_user_message)
        
        # 5. 启动 Errbot 线程
        errbot_thread.start()
        
        # 6. 显示聊天窗口
        chat_window.show()
        
        # 7. 启动 GUI 事件循环
        sys.exit(app.exec())
        
    except Exception as e:
        print(f"启动失败: {e}")
        traceback.print_exc()
        input("按回车键退出...")