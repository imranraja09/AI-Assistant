from PyQt5.QtWidgets import QApplication, QMainWindow, QTextEdit, QStackedWidget, QWidget, QLineEdit, QGridLayout, QVBoxLayout, QHBoxLayout, QPushButton, QFrame, QLabel, QSizePolicy, QGraphicsDropShadowEffect
from PyQt5.QtGui import QIcon, QPainter, QMovie, QColor, QTextCharFormat, QFont, QPixmap, QTextBlockFormat, QPalette, QLinearGradient, QBrush, QPen
from PyQt5.QtCore import Qt, QSize, QTimer, QPropertyAnimation, QEasingCurve, QPoint, pyqtProperty, QRect
from dotenv import dotenv_values
import sys
import os
import psutil
import random

current_dir = os.getcwd()
env_vars = dotenv_values(os.path.join(current_dir, ".env"))
Assistantname = env_vars.get("Assistantname")
Username = env_vars.get("Username")
old_chat_message = ""
TempDirPath = rf"{current_dir}\Frontend\Files"
GraphicsDirPath = rf"{current_dir}\Frontend\Graphics"

def AnswerModifier(Answer):
    lines = Answer.split("\n")
    non_empty_lines = [line for line in lines if line.strip()]
    modified_answer = "\n".join(non_empty_lines)
    return modified_answer

def QueryModifier(Query):
    new_query = Query.lower().strip()
    query_words = new_query.split()
    question_words = ["how", "what", "when", "where", "who", "which", "why", "can you", "whom", "whose", "what's", "where's"]

    if any(word + " " in new_query for word in question_words):
        if query_words[-1][-1] in [".", "?", "!"]:
            new_query = new_query[:-1] + "?"
        else:
            new_query += "?"
    else:
        if query_words[-1][-1] in [".", "?", "!"]:
            new_query = new_query[:-1] + "."
        else:
            new_query += "."
    return new_query.capitalize()

def SetMicrophoneStatus(Command):
    with open(rf"{TempDirPath}\Mic.data", "w", encoding="utf-8") as file:
        file.write(Command)

def GetMicrophoneStatus():
    with open(rf"{TempDirPath}\Mic.data", "r", encoding="utf-8") as file:
        Status = file.read()
    return Status

def SetAssistantStatus(Status):
    with open (rf"{TempDirPath}\Status.data", "w", encoding="utf-8") as file:
        file.write(Status)

def GetAssistantStatus():
    with open (rf"{TempDirPath}\Status.data", "r", encoding="utf-8") as file:
        Status = file.read()
    return Status

def MicButtonInitialed():
    SetMicrophoneStatus("False")

def MicButtonClosed():
    SetMicrophoneStatus("True")

def GraphicsDictonaryPath(Filename):
    if Filename is None:
        return ""
    Path = rf"{GraphicsDirPath}\{Filename}"
    return Path

def TempDirectoryPath(Filename):
    Path = rf"{TempDirPath}\{Filename}"
    return Path

def ShowTextToScreen(Text):
    with open(rf"{TempDirPath}\Responses.data", "w", encoding="utf-8") as file:
        file.write(Text)

class ChatSection(QWidget):
    def __init__(self):
        super(ChatSection, self).__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 40, 20, 100)
        layout.setSpacing(10)
        
        # Chat display area with modern styling
        self.chat_text_edit = QTextEdit()
        self.chat_text_edit.setReadOnly(True)
        self.chat_text_edit.setTextInteractionFlags(Qt.NoTextInteraction)
        self.chat_text_edit.setFrameStyle(QFrame.NoFrame)
        
        # Modern font
        font = QFont("Segoe UI", 12)
        font.setWeight(QFont.Normal)
        self.chat_text_edit.setFont(font)
        
        layout.addWidget(self.chat_text_edit)
        self.setSizePolicy(QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding))
        
        # 🪐 CHAT INPUT MATRIX
        input_container = QHBoxLayout()
        input_container.setContentsMargins(0, 10, 0, 0)
        
        self.chat_input = QLineEdit()
        self.chat_input.setPlaceholderText("Enter system command... (Type here)")
        self.chat_input.setStyleSheet("""
            QLineEdit {
                background: rgba(0, 217, 255, 0.05);
                border: 1px solid rgba(0, 217, 255, 0.2);
                border-radius: 12px;
                padding: 15px;
                color: #FFFFFF;
                font-family: 'Segoe UI';
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 1px solid #00D9FF;
                background: rgba(0, 217, 255, 0.08);
            }
        """)
        self.chat_input.returnPressed.connect(self.send_message)
        
        send_btn = QPushButton("SEND")
        send_btn.setStyleSheet("""
            QPushButton {
                 background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00D9FF, stop:1 #7B2FFF);
                 border: none;
                 border-radius: 12px;
                 color: white;
                 padding: 10px 25px;
                 font-weight: 600;
                 font-family: 'Consolas';
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00F0FF, stop:1 #9B4FFF);
            }
        """)
        send_btn.clicked.connect(self.send_message)
        
        input_container.addWidget(self.chat_input)
        input_container.addWidget(send_btn)
        layout.addLayout(input_container)

        # 🪐 NEURAL-MINI HUD (Replacing Legacy GIF)
        self.hub_frame = QFrame()
        self.hub_frame.setFixedSize(260, 260)
        self.hub_frame.setStyleSheet("background: transparent;")
        
        # Mini Rotating Rings
        self.ring1 = RotatingRing(260, [10, 5], self.hub_frame)
        self.ring2 = RotatingRing(220, [5, 15], self.hub_frame)
        self.ring2.move(20, 20)
        
        # Inner Status Orb
        self.mini_orb = QFrame(self.hub_frame)
        self.mini_orb.setFixedSize(160, 160)
        self.mini_orb.move(50, 50)
        self.mini_orb.setStyleSheet("""
            background: qradialgradient(cx:0.5, cy:0.5, radius:0.5, fx:0.5, fy:0.5, 
            stop:0 rgba(0, 217, 255, 0.1), stop:0.8 transparent);
            border-radius: 80px;
            border: 1px solid rgba(0, 217, 255, 0.05);
        """)
        
        # Status label integrated into Orb
        orb_layout = QVBoxLayout(self.mini_orb)
        self.label = QLabel("")
        self.label.setStyleSheet("""
            color: #00D9FF;
            font-size: 14px;
            font-weight: 600;
            font-family: 'Segoe UI', sans-serif;
            background: transparent;
            border: none;
        """)
        self.label.setAlignment(Qt.AlignCenter)
        orb_layout.addWidget(self.label)
        
        layout.addWidget(self.hub_frame, alignment=Qt.AlignRight | Qt.AlignBottom)
        
        # Timer for updates
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.loadMessages)
        self.timer.timeout.connect(self.SpeechRecogText)
        self.timer.start(5)
        
        # Modern scrollbar and background styling
        self.setStyleSheet("""
            QWidget {
                background: transparent;
            }
            QTextEdit {
                background: rgba(255, 255, 255, 0.03);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 15px;
                padding: 20px;
                color: #FFFFFF;
            }
            QScrollBar:vertical {
                border: none;
                background: rgba(255, 255, 255, 0.05);
                width: 8px;
                margin: 0px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00D9FF,
                    stop:1 #7B2FFF
                );
                min-height: 20px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00F0FF,
                    stop:1 #9B4FFF
                );
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
                background: none;
            }
        """)



    def send_message(self):
        text = self.chat_input.text()
        if text:
            # Save to Mic.data so Main.py can pick it up as a query
            with open(TempDirectoryPath("Mic.data"), "w", encoding="utf-8") as f:
                f.write(text)
            self.addMessage(message=f"{Username} : {text}", color="#00D9FF")
            self.chat_input.clear()

    def loadMessages(self):
        global old_chat_message
        with open(TempDirectoryPath("Responses.data"), "r", encoding="utf-8") as file:
            messages = file.read()
            if None == messages:
                pass
            elif len(messages) <= 1:
                pass
            elif str(old_chat_message)==str(messages):
                pass
            else:
                self.addMessage(message=messages, color="#FFFFFF")
                old_chat_message = messages

    def SpeechRecogText(self):
        with open(TempDirectoryPath("Status.data"), "r", encoding="utf-8") as file:
            messages = file.read()
            self.label.setText(messages)

    def load_icon(self, path, width=60, height=60):
        pixmap = QPixmap(path)
        new_pixmap = pixmap.scaled(width, height)
        self.icon_label.setPixmap(new_pixmap)

    def toggle_icon(self, event=None):
        if self.toggled:
            self.load_icon(GraphicsDictonaryPath("Mic_on.png"), 60, 60)
            MicButtonInitialed()
        else:
            self.load_icon(GraphicsDictonaryPath("Mic_off.png"), 60, 60)
            MicButtonClosed()
        self.toggled = not self.toggled

    def addMessage(self, message, color):
        cursor = self.chat_text_edit.textCursor()
        format = QTextCharFormat()
        formatm = QTextBlockFormat()
        formatm.setTopMargin(10)
        formatm.setLeftMargin(10)
        
        # Enhanced color scheme
        if "USER" in message or env_vars.get("Username", "User") in message:
            format.setForeground(QColor("#00D9FF"))  # Cyan for user
        elif Assistantname in message:
            format.setForeground(QColor("#7B2FFF"))  # Purple for assistant
        else:
            format.setForeground(QColor(color))
        
        cursor.setCharFormat(format)
        cursor.setBlockFormat(formatm)
        cursor.insertText(message + "\n")
        self.chat_text_edit.setTextCursor(cursor)

class ModernStatsWidget(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(300, 200)
        self.setStyleSheet("""
            QFrame {
                background: rgba(0, 20, 40, 0.4);
                border: 2px solid rgba(0, 217, 255, 0.5);
                border-radius: 20px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 10, 15, 10)
        
        # CPU Section
        self.cpu_label = QLabel("SYSTEM CPU")
        self.cpu_bar = QFrame()
        self.cpu_bar.setFixedHeight(8)
        self.cpu_bar.setStyleSheet("background: rgba(0, 217, 255, 0.1); border-radius: 4px;")
        self.cpu_progress = QFrame(self.cpu_bar)
        self.cpu_progress.setFixedHeight(8)
        self.cpu_progress.setStyleSheet("background: #00D9FF; border-radius: 4px;")
        
        # RAM Section
        self.ram_label = QLabel("MEMORY ALLOCATION")
        self.ram_bar = QFrame()
        self.ram_bar.setFixedHeight(8)
        self.ram_bar.setStyleSheet("background: rgba(123, 47, 255, 0.1); border-radius: 4px;")
        self.ram_progress = QFrame(self.ram_bar)
        self.ram_progress.setFixedHeight(8)
        self.ram_progress.setStyleSheet("background: #7B2FFF; border-radius: 4px;")
        
        # DISK Section
        self.disk_label = QLabel("CORE STORAGE")
        self.disk_bar = QFrame()
        self.disk_bar.setFixedHeight(8)
        self.disk_bar.setStyleSheet("background: rgba(0, 255, 150, 0.1); border-radius: 4px;")
        self.disk_progress = QFrame(self.disk_bar)
        self.disk_progress.setFixedHeight(8)
        self.disk_progress.setStyleSheet("background: #00FF96; border-radius: 4px;")

        for label in [self.cpu_label, self.ram_label, self.disk_label]:
            label.setStyleSheet("color: rgba(255, 255, 255, 0.8); font-family: 'Segoe UI Semibold'; font-size: 11px; border: none; background: transparent;")
            layout.addWidget(label)
        
        layout.setSpacing(5)
        layout.addWidget(self.cpu_bar)
        layout.addSpacing(10)
        layout.addWidget(self.ram_bar)
        layout.addSpacing(10)
        layout.addWidget(self.disk_bar)
            
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_stats)
        self.timer.start(1000)

    def update_stats(self):
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent
        disk = psutil.disk_usage('/').percent
        
        self.cpu_progress.setFixedWidth(int(2.7 * cpu))
        self.ram_progress.setFixedWidth(int(2.7 * ram))
        self.disk_progress.setFixedWidth(int(2.7 * disk))
        self.cpu_label.setText(f"SYSTEM CPU: {cpu}%")
        self.ram_label.setText(f"MEMORY ALLOCATION: {ram}%")
        self.disk_label.setText(f"CORE STORAGE: {disk}%")

class DataStreamWidget(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(180)
        pkt_data = [f"DATA_PKT_{random.randint(100,999)} // {hex(random.randint(0,0xFFFF)).upper()}" for _ in range(40)]
        self.setText("\n".join(pkt_data))
        self.setStyleSheet("color: rgba(0, 217, 255, 0.2); font-family: 'Consolas'; font-size: 9px; background: transparent;")
        self.setAlignment(Qt.AlignTop)
        self.offset = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.scroll)
        self.timer.start(50)

    def scroll(self):
        self.offset -= 1
        if self.offset < -150: self.offset = 0
        self.move(self.x(), self.offset + 250)

class TerminalLog(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(280)
        self.setStyleSheet("color: #00D9FF; font-family: 'Consolas'; font-size: 10px; background: rgba(0,0,0,80); border-left: 1px solid rgba(0,217,255, 100); padding: 10px;")
        self.setAlignment(Qt.AlignBottom | Qt.AlignLeft)
        self.logs = []
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.add_log)
        self.timer.start(1000)

    def add_log(self):
        msg_pool = ["> SYNCING_NEURAL_MAP...", "> RECV_PACKET_OK", "> MEM_BUFFER_STABLE", "> CORE_TEMP_42C", "> ENCRYPTING_SESSION..."]
        self.logs.append(random.choice(msg_pool))
        if len(self.logs) > 25: self.logs.pop(0)
        self.setText("\n".join(self.logs))

class BiometricScan(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(2)
        self.setStyleSheet("background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 transparent, stop:0.5 #00D9FF, stop:1 transparent);")
        self.y_pos = 0
        self.direction = 1
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.run_scan)
        self.timer.start(25)

    def run_scan(self):
        self.y_pos += 3 * self.direction
        if self.y_pos > self.window().height() or self.y_pos < 0: self.direction *= -1
        self.move(0, self.y_pos)
        self.setFixedWidth(self.window().width())

class NeuralParticle(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(2, 2)
        self.setStyleSheet("background: rgba(0, 217, 255, 120); border-radius: 1px;")
        self.reset_p()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(random.randint(40, 80))

    def reset_p(self):
        self.px = random.randint(0, 1920)
        self.py = random.randint(0, 1080)
        self.speed = random.random() * 2 + 0.5
        self.move(self.px, self.py)

    def animate(self):
        self.py -= self.speed
        if self.py < 0: self.reset_p()
        else: self.move(int(self.px), int(self.py))

class GridBackground(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.offset = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.scroll)
        self.timer.start(60)

    def scroll(self):
        self.offset = (self.offset + 1) % 60
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QPen(QColor(0, 217, 255, 15), 1))
        for x in range(self.offset, self.width(), 60):
            painter.drawLine(x, 0, x, self.height())
        for y in range(0, self.height(), 60):
            painter.drawLine(0, y, self.width(), y)
        painter.end()

class RotatingRing(QLabel):
    def __init__(self, size, dash_pattern, parent=None):
        super().__init__(parent)
        self.setFixedSize(size, size)
        self.angle = 0
        self.dash = dash_pattern
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.rotate)
        self.timer.start(40)

    def rotate(self):
        self.angle = (self.angle + 1) % 360
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.translate(int(self.width()/2), int(self.height()/2))
        painter.rotate(self.angle)
        pen = QPen(QColor(0, 217, 255, 50))
        pen.setWidth(1)
        pen.setDashPattern(self.dash)
        painter.setPen(pen)
        painter.drawEllipse(int(-self.width()/2+10), int(-self.height()/2+10), int(self.width()-20), int(self.height()-20))
        painter.end()

class WaveBar(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(5)
        self.setFixedHeight(15)
        self.setStyleSheet("background: #00D9FF; border-radius: 2px;")
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(100)

    def animate(self):
        h = random.randint(10, 60)
        self.setFixedHeight(h)

class InfoCard(QFrame):
    def __init__(self, title, val, parent=None):
        super().__init__(parent)
        self.setFixedSize(220, 90)
        self.setStyleSheet("""
            QFrame {
                background: rgba(0, 217, 255, 0.05);
                border: 1px solid rgba(0, 217, 255, 0.1);
                border-radius: 12px;
            }
        """)
        l = QVBoxLayout(self)
        l.setContentsMargins(15, 12, 15, 12)
        t = QLabel(title)
        t.setStyleSheet("color: rgba(0, 217, 255, 0.4); font-size: 10px; font-family: 'Consolas'; letter-spacing: 2px;")
        v = QLabel(val)
        v.setStyleSheet("color: #FFFFFF; font-size: 18px; font-family: 'Segoe UI Light';")
        l.addWidget(t)
        l.addWidget(v)

class InitialScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        desktop = QApplication.desktop()
        self.sw = desktop.screenGeometry().width()
        self.sh = desktop.screenGeometry().height()
        
        self.setStyleSheet("background-color: #010103;")

        # 🪐 0. SCROLLING GRID
        self.grid = GridBackground(self)
        self.grid.setFixedSize(self.sw, self.sh)
        self.grid.lower()

        # 🪐 1. PARTICLES & SCANNERS
        for _ in range(50):
            NeuralParticle(self).lower()
        
        self.scan_line = BiometricScan(self)
        self.scan_line.lower()

        # 🪐 2. MASTER LAYOUT
        self.main_layout = QGridLayout(self)
        self.main_layout.setContentsMargins(80, 20, 80, 110)
        self.main_layout.setSpacing(35)

        # LEFT DECK
        left_deck = QVBoxLayout()
        left_deck.addWidget(InfoCard("USER_IDENTITY", f"UNIFIED_ROOT // {Username.upper()}"))
        sm_box = QFrame()
        sm_box.setStyleSheet("background: rgba(0, 217, 255, 0.05); border-left: 4px solid #00D9FF; border-radius: 4px;")
        sm_lay = QVBoxLayout(sm_box)
        self.stats = ModernStatsWidget(self)
        sm_lay.addWidget(self.stats)
        left_deck.addWidget(sm_box)
        left_deck.addStretch()
        self.terminal = TerminalLog(self)
        left_deck.addWidget(self.terminal)
        self.main_layout.addLayout(left_deck, 0, 0, 3, 1)

        # CENTER DECK
        center_deck = QVBoxLayout()
        compass = QLabel("[ 350 . . . N . . . 010 . . . 020 . . . NE . . . 040 ]")
        compass.setStyleSheet("color: rgba(0, 217, 255, 0.4); font-family: 'Consolas'; font-size: 11px; letter-spacing: 5px;")
        compass.setAlignment(Qt.AlignCenter)
        center_deck.addWidget(compass)

        # Holo Core with Nested Rings
        self.orb_frame = QFrame()
        self.orb_frame.setFixedSize(620, 620)
        
        self.ring1 = RotatingRing(620, [10, 5], self.orb_frame)
        self.ring2 = RotatingRing(560, [5, 20], self.orb_frame)
        self.ring2.move(30, 30)
        
        self.orb = QFrame(self.orb_frame)
        self.orb.setFixedSize(500, 500)
        self.orb.move(60, 60)
        self.orb.setStyleSheet("""
            background: qradialgradient(cx:0.5, cy:0.5, radius:0.5, fx:0.5, fy:0.5, 
            stop:0 rgba(0, 217, 255, 0.08), stop:0.8 transparent);
            border-radius: 250px;
        """)
        
        ol = QVBoxLayout(self.orb)
        self.status_label = QLabel("JARVIS")
        self.status_label.setStyleSheet("color: #FFFFFF; font-size: 54px; font-weight: 100; font-family: 'Segoe UI Light'; letter-spacing: 30px; margin-top: 100px;")
        self.status_label.setAlignment(Qt.AlignCenter)
        ol.addWidget(self.status_label)
        
        vl = QHBoxLayout()
        vl.setSpacing(6)
        vl.addStretch()
        for _ in range(25): vl.addWidget(WaveBar(self))
        vl.addStretch()
        ol.addLayout(vl)
        ol.addStretch()
        
        center_deck.addWidget(self.orb_frame, alignment=Qt.AlignCenter)
        self.main_layout.addLayout(center_deck, 1, 1)

        # RIGHT DECK
        right_deck = QVBoxLayout()
        for _ in range(3):
            ds = DataStreamWidget(self)
            ds.setMinimumHeight(180)
            right_deck.addWidget(ds)
        right_deck.addStretch()
        self.main_layout.addLayout(right_deck, 0, 2, 3, 1)

        # BOTTOM INTERFACE
        self.mic_btn = QLabel()
        self.load_icon(GraphicsDictonaryPath("Mic_on.png"))
        self.mic_btn.setFixedSize(160, 160)
        self.mic_btn.setStyleSheet("background: rgba(0,217,255,0.04); border: 2px solid rgba(0,217,255,0.1); border-radius: 80px;")
        self.mic_btn.setAlignment(Qt.AlignCenter)
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(200)
        shadow.setColor(QColor(0, 217, 255, 70))
        self.mic_btn.setGraphicsEffect(shadow)
        
        self.toggled = True
        self.mic_btn.mousePressEvent = self.toggle_icon
        self.main_layout.addWidget(self.mic_btn, 2, 1, alignment=Qt.AlignCenter)

        # Main Sync Loop
        self.master_timer = QTimer(self)
        self.master_timer.timeout.connect(self.on_master_sync)
        self.master_timer.start(100)

        self.setFixedHeight(self.sh)
        self.setFixedWidth(self.sw)

    def on_master_sync(self):
        try:
            with open(TempDirectoryPath("Status.data"), "r", encoding="utf-8") as f:
                s = f.read().upper()
                if s != self.status_label.text():
                    self.status_label.setText(s)
        except: pass

    def load_icon(self, path):
        try:
            pix = QPixmap(path).scaled(65, 65, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.mic_btn.setPixmap(pix)
        except: pass

    def toggle_icon(self, event=None):
        if self.toggled:
            self.load_icon(GraphicsDictonaryPath("Mic_on.png"))
            MicButtonInitialed()
        else:
            self.load_icon(GraphicsDictonaryPath("Mic_off.png"))
            MicButtonClosed()
        self.toggled = not self.toggled

class MessageScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        desktop = QApplication.desktop()
        sw = desktop.screenGeometry().width()
        sh = desktop.screenGeometry().height()
        
        # 🪐 0. AETHER BACKGROUND (Grid & Particles)
        self.grid = GridBackground(self)
        self.grid.setFixedSize(sw, sh)
        
        for _ in range(40):
            NeuralParticle(self).lower()
        
        self.scan_line = BiometricScan(self)
        self.scan_line.lower()

        # 🪐 1. LAYOUT
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0) # Smooth edge-to-edge
        
        chat_section = ChatSection()
        layout.addWidget(chat_section)
        
        self.setStyleSheet("background-color: #010105;")
        self.setFixedHeight(sh)
        self.setFixedWidth(sw)

class CustomTopBar(QWidget):
    def __init__(self, parent, stack_widget):
        super().__init__(parent)
        self.initUI()
        self.current_screen = None
        self.stack_widget = stack_widget

    def initUI(self):
        self.setFixedHeight(60)
        layout = QHBoxLayout(self)
        layout.setAlignment(Qt.AlignRight)
        layout.setContentsMargins(10, 5, 10, 5)
        
        # Title label with modern styling
        title_label = QLabel(f" {str(Assistantname).capitalize()}  ")
        title_label.setStyleSheet("""
            color: #FFFFFF;
            font-size: 20px;
            font-weight: 600;
            font-family: 'Segoe UI', sans-serif;
            background: transparent;
            padding: 5px 15px;
        """)
        
        # Modern button styling
        button_style = """
            QPushButton {
                height: 40px;
                line-height: 40px;
                background: rgba(255, 255, 255, 0.1);
                color: #FFFFFF;
                border: 1px solid rgba(255, 255, 255, 0.2);
                border-radius: 8px;
                padding: 5px 15px;
                font-size: 14px;
                font-weight: 500;
                font-family: 'Segoe UI', sans-serif;
            }
            QPushButton:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(0, 217, 255, 0.3),
                    stop:1 rgba(123, 47, 255, 0.3)
                );
                border: 1px solid rgba(255, 255, 255, 0.4);
            }
            QPushButton:pressed {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(0, 217, 255, 0.5),
                    stop:1 rgba(123, 47, 255, 0.5)
                );
            }
        """
        
        # Home button
        home_button = QPushButton()
        home_icon = QIcon(GraphicsDictonaryPath("Home.png"))
        home_button.setIcon(home_icon)
        home_button.setText("  Home")
        home_button.setStyleSheet(button_style)
        home_button.clicked.connect(lambda: self.stack_widget.setCurrentIndex(0))
        
        # Message button
        message_button = QPushButton()
        message_icon = QIcon(GraphicsDictonaryPath("Chats.png"))
        message_button.setIcon(message_icon)
        message_button.setText("  Chat")
        message_button.setStyleSheet(button_style)
        message_button.clicked.connect(lambda: self.stack_widget.setCurrentIndex(1))
        
        # Window control buttons
        control_button_style = """
            QPushButton {
                background: rgba(255, 255, 255, 0.1);
                border: 1px solid rgba(255, 255, 255, 0.2);
                border-radius: 6px;
                padding: 5px;
                min-width: 35px;
                min-height: 35px;
            }
            QPushButton:hover {
                background: rgba(255, 255, 255, 0.2);
            }
        """
        
        minimize_button = QPushButton()
        minimize_icon = QIcon(GraphicsDictonaryPath("Minimize2.png"))
        minimize_button.setIcon(minimize_icon)
        minimize_button.setStyleSheet(control_button_style)
        minimize_button.clicked.connect(self.minimizeWindow)
        
        self.maximize_button = QPushButton()
        self.maximize_icon = QIcon(GraphicsDictonaryPath("Maximize.png"))
        self.restore_icon = QIcon(GraphicsDictonaryPath("Minimize.png"))
        self.maximize_button.setIcon(self.maximize_icon)
        self.maximize_button.setFlat(True)
        self.maximize_button.setStyleSheet(control_button_style)
        self.maximize_button.clicked.connect(self.maximizeWindow)
        
        close_button = QPushButton()
        close_icon = QIcon(GraphicsDictonaryPath("Close.png"))
        close_button.setIcon(close_icon)
        close_button.setStyleSheet("""
            QPushButton {
                background: rgba(255, 0, 0, 0.2);
                border: 1px solid rgba(255, 0, 0, 0.3);
                border-radius: 6px;
                padding: 5px;
                min-width: 35px;
                min-height: 35px;
            }
            QPushButton:hover {
                background: rgba(255, 0, 0, 0.5);
            }
        """)
        close_button.clicked.connect(self.close_window)
        
        layout.addWidget(title_label)
        layout.addStretch(1)
        layout.addWidget(home_button)
        layout.addWidget(message_button)
        layout.addStretch(1)
        layout.addWidget(minimize_button)
        layout.addWidget(self.maximize_button)
        layout.addWidget(close_button)
        
        self.draggable = True
        self.offset = None
    
    
    def paintEvent(self, event):
        painter = QPainter(self)
        gradient = QLinearGradient(0, 0, self.width(), 0)
        gradient.setColorAt(0, QColor(15, 15, 35, 230))
        gradient.setColorAt(0.5, QColor(26, 26, 62, 230))
        gradient.setColorAt(1, QColor(15, 15, 35, 230))
        painter.fillRect(self.rect(), gradient)
        super().paintEvent(event)

    def minimizeWindow(self):
        self.parent().showMinimized()

    def maximizeWindow(self):
        if self.parent().isMaximized():
            self.parent().showNormal()
            self.maximize_button.setIcon(self.maximize_icon)
        else:
            self.parent().showMaximized()
            self.maximize_button.setIcon(self.restore_icon)

    def close_window(self):
        self.parent().close()

    def mousePressEvent(self, event):
        if self.draggable:
            self.offset = event.pos()

    def mouseMoveEvent(self, event):
        if self.draggable and self.offset:
            new_pos = event.globalPos() - self.offset
            self.parent().move(new_pos)

    def showMessageScreen(self):
        if self.current_screen is not None:
            self.current_screen.hide()

        message_screen = MessageScreen(self)
        layout = self.parent().layout()
        if layout is not None:
            layout.addWidget(message_screen)
        self.current_screen = message_screen

    def showInitialScreen(self):
        if self.current_screen is not None:
            self.current_screen.hide()

        intial_screen = InitialScreen(self)
        layout = self.parent().layout()
        if layout is not None:
            layout.addWidget(intial_screen)
        self.current_screen = intial_screen
        
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.initUI()

    def initUI(self):
        desktop = QApplication.desktop()
        screeen_width = desktop.screenGeometry().width()
        screen_height = desktop.screenGeometry().height()
        
        stacked_widget = QStackedWidget(self)
        initial_screen = InitialScreen()
        message_screen = MessageScreen()
        stacked_widget.addWidget(initial_screen)
        stacked_widget.addWidget(message_screen)
        
        self.setGeometry(0, 0, screeen_width, screen_height)
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0F0F23,
                    stop:0.5 #1A1A3E,
                    stop:1 #0F0F23
                );
            }
        """)
        
        top_bar = CustomTopBar(self, stacked_widget)
        self.setMenuWidget(top_bar)
        self.setCentralWidget(stacked_widget)

def GraphicalUserInterface():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == '__main__':
    GraphicalUserInterface()

