from __future__ import annotations

import ctypes
import logging
import sys
from functools import lru_cache
from pathlib import Path

from PySide6 import QtCore, QtGui, QtWidgets

logger = logging.getLogger(__name__)
_APP_NAME = "TwitterDownloader"  # 跨入口统一的应用和组织名称。
WINDOWS_APP_ID = "TwitterDownloader.Desktop"  # 与安装器快捷方式一致的稳定任务栏标识。
_ASSET_DIR = Path(__file__).resolve().parent / "assets"  # 源码和冻结包共用的只读资源位置。


@lru_cache(maxsize=1)
def configure_platform_identity() -> None:
    """在创建 Qt 应用前设置一次 Windows 任务栏标识和高分屏策略。"""
    if sys.platform == "win32":
        try:
            # 显式声明 Windows ABI，避免标识被截断或按错误类型传递。
            set_app_id = ctypes.WinDLL("shell32").SetCurrentProcessExplicitAppUserModelID
            set_app_id.argtypes = [ctypes.c_wchar_p]
            set_app_id.restype = ctypes.c_long
            result = set_app_id(WINDOWS_APP_ID)
            if result < 0:
                logger.warning("Windows 任务栏标识设置失败：HRESULT=%s", result)
            else:
                logger.info("Windows 任务栏标识已设置：%s", WINDOWS_APP_ID)
        except (AttributeError, OSError) as exc:
            logger.warning("Windows 任务栏标识不可用：%s", exc)
        try:
            QtWidgets.QApplication.setHighDpiScaleFactorRoundingPolicy(
                QtCore.Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
            )
        except AttributeError:  # pragma: no cover - older PySide6 versions
            pass


def ensure_app_metadata(app: QtWidgets.QApplication) -> None:
    """设置跨入口一致的名称和全局图标，让新窗口与对话框继承品牌。"""
    app.setApplicationName(_APP_NAME)
    app.setOrganizationName(_APP_NAME)
    app.setWindowIcon(app_icon())


@lru_cache(maxsize=1)
def app_icon() -> QtGui.QIcon:
    """优先加载可缩放 SVG，缺失或无法渲染时退回同源 PNG。"""
    # 从模块定位资源，不受当前目录或用户选择的数据目录影响。
    for filename in ("app-icon.svg", "app-icon.png"):
        source = _ASSET_DIR / filename
        if not source.is_file():
            continue
        icon = QtGui.QIcon(str(source))
        if not icon.pixmap(32, 32).isNull():
            logger.info("应用图标已加载：%s", source)
            return icon
        logger.warning("应用图标无法渲染，尝试备用资源：%s", source)
    logger.error("应用图标资源缺失或无效，请检查构建资源目录：%s", _ASSET_DIR)
    return QtGui.QIcon()


def navigation_icon(name: str) -> QtGui.QIcon:
    """绘制深色背景上清晰一致的导航线条图标。"""
    pixmap = QtGui.QPixmap(96, 96)
    pixmap.fill(QtCore.Qt.transparent)
    painter = QtGui.QPainter(pixmap)
    painter.setRenderHint(QtGui.QPainter.Antialiasing)
    painter.scale(4, 4)
    pen = QtGui.QPen(QtGui.QColor("#c8ddeb"), 1.8)
    pen.setCapStyle(QtCore.Qt.RoundCap)
    pen.setJoinStyle(QtCore.Qt.RoundJoin)
    painter.setPen(pen)
    if name == "library":
        roof = QtGui.QPainterPath()
        roof.moveTo(3, 10)
        roof.lineTo(12, 3)
        roof.lineTo(21, 10)
        painter.drawPath(roof)
        outline = QtGui.QPainterPath()
        outline.moveTo(5, 9)
        outline.lineTo(5, 21)
        outline.lineTo(10, 21)
        outline.lineTo(10, 15)
        outline.lineTo(14, 15)
        outline.lineTo(14, 21)
        outline.lineTo(19, 21)
        outline.lineTo(19, 9)
        painter.drawPath(outline)
    elif name == "like":
        heart = QtGui.QPainterPath()
        heart.moveTo(12, 21)
        heart.cubicTo(8, 17, 2, 13, 2, 8)
        heart.cubicTo(2, 2, 9, 1, 12, 6)
        heart.cubicTo(15, 1, 22, 2, 22, 8)
        heart.cubicTo(22, 13, 16, 17, 12, 21)
        painter.drawPath(heart)
    elif name == "bookmark":
        bookmark = QtGui.QPainterPath()
        bookmark.moveTo(6, 3)
        bookmark.lineTo(18, 3)
        bookmark.lineTo(18, 22)
        bookmark.lineTo(12, 17)
        bookmark.lineTo(6, 22)
        bookmark.closeSubpath()
        painter.drawPath(bookmark)
    elif name == "download":
        painter.drawLine(12, 3, 12, 15)
        painter.drawLine(7, 10, 12, 15)
        painter.drawLine(17, 10, 12, 15)
        tray = QtGui.QPainterPath()
        tray.moveTo(4, 16)
        tray.lineTo(4, 21)
        tray.lineTo(20, 21)
        tray.lineTo(20, 16)
        painter.drawPath(tray)
    else:
        for y, x in ((6, 9), (12, 16), (18, 7)):
            painter.drawLine(3, y, 21, y)
            painter.setBrush(QtGui.QColor("#0d1117"))
            painter.drawEllipse(QtCore.QPointF(x, y), 2.3, 2.3)
    painter.end()
    return QtGui.QIcon(pixmap)


def themed_stylesheet() -> str:
    """返回与深色推文列表一致的控件及键盘焦点样式。"""
    return """
    QMainWindow {
        background-color: #0f1115;
    }
    QWidget {
        color: #e5e7eb;
        font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
        font-size: 14px;
    }
    QLineEdit, QTextEdit, QPlainTextEdit {
        background: #1f2937;
        border: 1px solid #374151;
        border-radius: 8px;
        padding: 8px 10px;
        selection-background-color: #2563eb;
    }
    QPushButton {
        background: #2563eb;
        border: none;
        border-radius: 8px;
        padding: 10px 16px;
        font-weight: 600;
    }
    QPushButton:hover {
        background: #1d4ed8;
    }
    QPushButton:disabled {
        background: #374151;
        color: #9ca3af;
    }
    QProgressBar {
        border: 1px solid #374151;
        border-radius: 6px;
        text-align: center;
        background: #1f2937;
        height: 14px;
    }
    QProgressBar::chunk {
        background: #2563eb;
        border-radius: 6px;
    }
    QListWidget {
        background: #1f2937;
        border: 1px solid #374151;
        border-radius: 8px;
    }
    QListWidget::item {
        padding: 8px;
        border-radius: 6px;
    }
    QListWidget::item:selected {
        background: #2563eb;
    }
    QFrame#card {
        background: #161b22;
        border: 1px solid #27272a;
        border-radius: 12px;
    }
    QLabel#caption {
        color: #9ca3af;
        font-size: 12px;
    }
    QLabel#status {
        color: #9ca3af;
        font-size: 12px;
    }
    QDialog, QMenu { background: #10151c; }
    QWidget { font-size: 14px; }
    QMainWindow { background: #0f1115; }
    QPushButton { background: #1d9bf0; color: #ffffff; padding: 10px 15px; border-radius: 18px; }
    QPushButton:hover { background: #1689d6; }
    QPushButton:focus, QToolButton:focus, QComboBox:focus, QDateEdit:focus, QLineEdit:focus, QTextEdit:focus, QListView:focus {
        border: 1px solid #70c3ff;
    }
    QLineEdit, QTextEdit, QPlainTextEdit {
        background: #17212b; border: 1px solid #2c3a47; selection-background-color: #17679a;
    }
    QFrame#navigation { background: #0d1117; border-right: 1px solid #29313b; }
    QLabel#brand { font-size: 21px; font-weight: 700; padding: 0; }
    QLabel#brandIcon { background: transparent; padding: 0; }
    QPushButton#navItem { background: transparent; color: #c8d0db; text-align: left; padding: 13px 10px; border-radius: 22px; font-size: 16px; }
    QPushButton#navItem:hover { background: #19212b; }
    QPushButton#navItem:checked { color: #eff5fc; background: #172b3e; font-weight: 700; }
    QPushButton#secondary { background: #19232e; color: #d9e3ef; padding: 8px 13px; border: 1px solid #304151; border-radius: 16px; }
    QPushButton#secondary:hover { background: #26384a; }
    QFrame#timelineColumn { border-right: 1px solid #29313b; }
    QListView#tweetTimeline { background: #0f1115; }
    QWidget#timelineHeader, QWidget#timelineTabs { background: #0f1115; }
    QWidget#timelineTabs { border-bottom: 1px solid #29313b; }
    QLabel#pageTitle { font-size: 24px; font-weight: 700; }
    QLabel#sectionTitle { font-size: 17px; font-weight: 650; }
    QLabel#emptyTitle { font-size: 26px; font-weight: 700; }
    QLabel#caption, QLabel#status { color: #95a5b6; font-size: 12px; }
    QLabel#warning { color: #e9b46e; padding: 8px; }
    QLabel#libraryFeedback { color: #9db1c5; font-size: 12px; padding: 9px 18px; background: #14202b; }
    QPushButton#feedTab { color: #98a8b9; background: transparent; border-radius: 0; border-bottom: 3px solid transparent; padding: 13px 6px; }
    QPushButton#feedTab:hover { background: #18212b; }
    QPushButton#feedTab:checked { color: #edf5fd; border-bottom: 3px solid #1d9bf0; }
    QPushButton#newWorks { color: #78c8ff; background: #112b3e; border-radius: 0; padding: 11px; }
    QFrame#filterRail { background: #101720; border-left: 1px solid #29313b; }
    QComboBox, QDateEdit { background: #17212b; border: 1px solid #304151; border-radius: 7px; padding: 8px; min-height: 19px; }
    QComboBox QAbstractItemView { background: #17212b; color: #e5e7eb; selection-background-color: #234864; }
    QCheckBox { spacing: 8px; }
    QFrame#videoPlayer { background: #000000; border: 1px solid #304151; }
    QWidget#playerControls { background: #101b26; }
    QWidget#playerControls QToolButton { background: transparent; color: #e5e7eb; padding: 5px; border-radius: 5px; }
    QWidget#playerControls QToolButton:hover { background: #304151; }
    QWidget#playerControls QComboBox { padding: 2px; min-height: 20px; border: none; }
    QLabel#playerMessage { background: #132333; color: #e6edf5; padding: 9px; }
    QSlider::groove:horizontal { background: #344556; height: 4px; border-radius: 2px; }
    QSlider::sub-page:horizontal { background: #1d9bf0; border-radius: 2px; }
    QSlider::handle:horizontal { width: 12px; margin: -4px 0; background: #e8f4ff; border-radius: 6px; }
    QScrollBar:vertical { width: 9px; background: #0f1115; margin: 0; }
    QScrollBar::handle:vertical { background: #344556; border-radius: 4px; min-height: 30px; }
    QScrollBar::handle:vertical:hover { background: #52708d; }
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
    QMenu { border: 1px solid #304151; padding: 5px; }
    QMenu::item { padding: 9px 24px; }
    QMenu::item:selected { background: #213548; }
    QStatusBar { background: #0d1117; border-top: 1px solid #29313b; padding: 3px 10px; }
    """
