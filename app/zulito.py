import sys, os, json, math, random, time, shutil, ctypes, winreg
from ctypes import wintypes
from PySide6.QtCore import Qt, QTimer, QUrl, QPointF, QRectF, QSize
from PySide6.QtGui import *
from PySide6.QtWidgets import *
from PySide6.QtMultimedia import QMediaPlayer, QVideoSink

u = ctypes.windll.user32
u.FindWindowW.restype = u.FindWindowExW.restype = wintypes.HWND
u.FindWindowExW.argtypes = [wintypes.HWND, wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR]
u.SetParent.argtypes = [wintypes.HWND, wintypes.HWND]
u.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND] + [ctypes.c_int]*4 + [wintypes.UINT]

DATA = os.path.join(os.environ["APPDATA"], "ZulitoStore")
LIB = os.path.join(DATA, "biblioteca"); os.makedirs(LIB, exist_ok=True)
CFG = os.path.join(DATA, "config.json")
BUILTIN = {"Neve": "#12213f", "Nuvens": "#3b78b8", "Aurora": "#06151c"}
IMG, VID = (".png", ".jpg", ".jpeg", ".bmp", ".webp"), (".mp4", ".webm", ".mov", ".mkv", ".avi")

def load():
    d = {"wall": "Neve", "clock": True}
    try: d.update(json.load(open(CFG, encoding="utf8")))
    except Exception: pass
    return d

def workerw():
    """Janela do Windows que fica atrás dos ícones (Win10, Win11 e 24H2)."""
    progman = u.FindWindowW("Progman", None)
    u.SendMessageTimeoutW(progman, 0x052C, 0xD, 1, 0, 1000, None)
    found = []
    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def each(h, _):
        if u.FindWindowExW(h, None, "SHELLDLL_DefView", None):
            w = u.FindWindowExW(None, h, "WorkerW", None)
            if w: found.append(w)
        return True
    u.EnumWindows(each, 0)
    return found[0] if found else (u.FindWindowExW(progman, None, "WorkerW", None) or progman)

class Wall(QWidget):
    def __init__(s, cfg):
        super().__init__(None, Qt.FramelessWindowHint | Qt.Tool)
        s.cfg, s.frame, s.movie = cfg, None, None
        s.sink = QVideoSink(); s.player = QMediaPlayer()
        s.player.setVideoSink(s.sink); s.player.setLoops(QMediaPlayer.Infinite)
        s.sink.videoFrameChanged.connect(s.on_frame)
        s.dots = [(random.random(), random.random(), random.uniform(.3, 1)) for _ in range(160)]
        t = QTimer(s); t.timeout.connect(s.update); t.start(33)

    def attach(s):
        s.winId(); s.show()
        hwnd = int(s.winId())
        u.SetParent(hwnd, workerw())
        m = u.GetSystemMetrics
        u.SetWindowPos(hwnd, None, -m(76), -m(77), m(0), m(1), 0x0050)

    def on_frame(s, f): s.frame = f.toImage()

    def set_wall(s, w):
        s.player.stop(); s.frame = s.movie = None
        low = w.lower()
        if low.endswith(VID): s.player.setSource(QUrl.fromLocalFile(w)); s.player.play()
        elif low.endswith(".gif"): s.movie = QMovie(w); s.movie.start()
        elif low.endswith(IMG): s.frame = QImage(w)

    def paintEvent(s, _):
        p = QPainter(s); p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.SmoothPixmapTransform)
        W, H, t, name = s.width(), s.height(), time.time(), s.cfg["wall"]
        p.fillRect(s.rect(), QColor(BUILTIN.get(name, "#000")))
        img = s.movie.currentImage() if s.movie else s.frame
        if img is not None and not img.isNull():
            k = max(W/img.width(), H/img.height())
            w, h = img.width()*k, img.height()*k
            p.drawImage(QRectF((W-w)/2, (H-h)/2, w, h), img)
        p.setPen(Qt.NoPen)
        if name == "Neve":
            for x, y, z in s.dots:
                p.setBrush(QColor(255, 255, 255, int(220*z)))
                p.drawEllipse(QPointF(x*W + math.sin(t+y*9)*20, (y*H + t*40*z) % H), 3*z, 3*z)
        elif name == "Nuvens":
            for x, y, z in s.dots[:14]:
                cx, cy = (x*W + t*18*z) % (W+500) - 250, y*H*.8
                p.setBrush(QColor(255, 255, 255, 45))
                for i in range(6):
                    p.drawEllipse(QPointF(cx+i*45*z, cy-math.sin(i*.6)*50*z), 70*z, 50*z)
        elif name == "Aurora":
            for i, c in enumerate(("#3de8a0", "#35b7e8", "#8b5cf6")):
                path = QPainterPath(QPointF(0, H))
                for x in range(0, W+41, 40):
                    path.lineTo(x, H*(.35+i*.12) + math.sin(x/230+t*.5+i*2)*H*.09)
                path.lineTo(W, H)
                col = QColor(c); col.setAlpha(55); p.setBrush(col); p.drawPath(path)
        if s.cfg["clock"]:
            p.setPen(QColor("white"))
            p.setFont(QFont("Segoe UI", max(30, H//18), QFont.Light))
            p.drawText(QRectF(0, H*.08, W-60, H*.12), Qt.AlignRight, time.strftime("%H:%M"))
            dias = "Segunda Terça Quarta Quinta Sexta Sábado Domingo".split()
            p.setFont(QFont("Segoe UI", max(12, H//70)))
            d = time.localtime()
            p.drawText(QRectF(0, H*.2, W-66, H*.05), Qt.AlignRight, f"{dias[d.tm_wday]}, {time.strftime('%d/%m/%Y')}")

STYLE = """
QWidget{background:#1b1430;color:#f4efff;font:10.5pt 'Segoe UI'}
QPushButton{background:#2d2250;border:0;border-radius:8px;padding:10px 18px}
QPushButton:hover{background:#453478} QPushButton#main{background:#ffb000;color:#1b1430;font-weight:600}
QListWidget{background:#140f25;border:0;border-radius:12px;padding:10px}
QListWidget::item:selected{background:#453478;border-radius:8px}
QLabel#title{font:600 24pt 'Segoe UI'}
"""

class App(QWidget):
    def __init__(s):
        super().__init__()
        s.cfg = load(); s.wall = Wall(s.cfg)
        s.setWindowTitle("Zulito Store"); s.resize(900, 600); s.setAcceptDrops(True)
        v = QVBoxLayout(s); v.setContentsMargins(24, 20, 24, 20); v.setSpacing(14)
        title = QLabel("Zulito Store"); title.setObjectName("title"); v.addWidget(title)
        v.addWidget(QLabel("Escolhe um wallpaper. Podes arrastar imagens, GIFs ou vídeos para aqui."))
        s.list = QListWidget(); s.list.setViewMode(QListWidget.IconMode); s.list.setIconSize(QSize(190, 108))
        s.list.setResizeMode(QListWidget.Adjust); s.list.setMovement(QListWidget.Static); s.list.setSpacing(8)
        s.list.itemDoubleClicked.connect(s.apply); v.addWidget(s.list)
        row = QHBoxLayout(); v.addLayout(row)
        for text, fn in (("Adicionar ficheiros", s.pick), ("Remover", s.remove)):
            b = QPushButton(text); b.clicked.connect(fn); row.addWidget(b)
        clock = QCheckBox("Relógio e data"); clock.setChecked(s.cfg["clock"])
        clock.toggled.connect(lambda on: s.save(clock=on)); row.addWidget(clock)
        boot = QCheckBox("Abrir com o Windows"); boot.setChecked(s.startup())
        boot.toggled.connect(s.startup); row.addWidget(boot); row.addStretch()
        ok = QPushButton("Aplicar wallpaper"); ok.setObjectName("main")
        ok.clicked.connect(lambda: s.apply(s.list.currentItem())); row.addWidget(ok)
        s.refresh()
        s.tray = QSystemTrayIcon(s.style().standardIcon(QStyle.SP_ComputerIcon), s)
        menu = QMenu(); menu.addAction("Abrir", s.showNormal); menu.addAction("Sair", s.quit)
        s.tray.setContextMenu(menu); s.tray.activated.connect(lambda r: r == QSystemTrayIcon.Trigger and s.showNormal())
        s.tray.show()
        s.wall.attach(); s.wall.set_wall(s.cfg["wall"])

    def save(s, **kw):
        s.cfg.update(kw); json.dump(s.cfg, open(CFG, "w", encoding="utf8"))

    def startup(s, on=None):
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_ALL_ACCESS)
        if on is None:
            try: winreg.QueryValueEx(key, "ZulitoStore"); return True
            except OSError: return False
        if on:
            cmd = f'"{sys.executable}"' if getattr(sys, "frozen", False) else f'"{sys.executable}" "{os.path.abspath(__file__)}"'
            winreg.SetValueEx(key, "ZulitoStore", 0, winreg.REG_SZ, cmd + " --oculto")
        else:
            try: winreg.DeleteValue(key, "ZulitoStore")
            except OSError: pass

    def refresh(s):
        s.list.clear()
        for name in list(BUILTIN) + [os.path.join(LIB, f) for f in os.listdir(LIB)]:
            pm = QPixmap(name) if name.lower().endswith(IMG + (".gif",)) else QPixmap()
            if pm.isNull():
                pm = QPixmap(190, 108); pm.fill(QColor(BUILTIN.get(name, "#2d2250")))
            it = QListWidgetItem(QIcon(pm.scaled(190, 108, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)), os.path.basename(name)[:26])
            it.setData(Qt.UserRole, name); s.list.addItem(it)

    def add(s, files):
        for f in files:
            if f.lower().endswith(IMG + VID + (".gif",)): shutil.copy(f, LIB)
        s.refresh()

    def pick(s): s.add(QFileDialog.getOpenFileNames(s, "Escolher wallpapers", "", "Imagens e vídeos (*.png *.jpg *.jpeg *.bmp *.webp *.gif *.mp4 *.webm *.mov *.mkv *.avi)")[0])
    def dragEnterEvent(s, e): e.acceptProposedAction()
    def dropEvent(s, e): s.add([x.toLocalFile() for x in e.mimeData().urls()])

    def apply(s, item):
        if item:
            w = item.data(Qt.UserRole); s.save(wall=w); s.wall.set_wall(w)

    def remove(s):
        it = s.list.currentItem()
        if not it or it.data(Qt.UserRole) in BUILTIN: return
        path = it.data(Qt.UserRole)
        if path == s.cfg["wall"]: s.save(wall="Neve"); s.wall.set_wall("Neve")
        os.remove(path); s.refresh()

    def closeEvent(s, e): e.ignore(); s.hide()

    def quit(s):
        s.wall.player.stop(); s.wall.close()
        old = ctypes.create_unicode_buffer(520)
        u.SystemParametersInfoW(0x73, 520, old, 0); u.SystemParametersInfoW(0x14, 0, old, 0)
        QApplication.quit()

if __name__ == "__main__":
    a = QApplication(sys.argv); a.setQuitOnLastWindowClosed(False); a.setStyleSheet(STYLE)
    w = App()
    if "--oculto" not in sys.argv: w.show()
    sys.exit(a.exec())
