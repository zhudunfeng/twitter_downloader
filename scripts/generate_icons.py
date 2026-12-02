"""从唯一 SVG 源文件生成桌面预览和 Windows 多尺寸图标。"""

from __future__ import annotations

import io
import logging
import os
from pathlib import Path

from PIL import Image
from PySide6 import QtCore, QtGui, QtSvg

logger = logging.getLogger(__name__)
PROJECT_ROOT = Path(__file__).resolve().parents[1]  # 从脚本定位项目，避免依赖工作目录。
ASSET_DIR = PROJECT_ROOT / "twitter_downloader" / "gui" / "assets"  # 应用图标统一资源目录。
ICON_SIZES = (16, 20, 24, 32, 40, 48, 64, 128, 256)  # Windows 常用缩放与任务栏尺寸。
PREVIEW_SIZE = 512  # PNG 原图边长，用于预览和生成所有 ICO 帧。


def render_icon(source: Path) -> Image.Image:
    """以透明背景高分辨率渲染 SVG，返回可供 Pillow 缩放的 RGBA 图像。"""
    renderer = QtSvg.QSvgRenderer(str(source))
    if not renderer.isValid():
        raise RuntimeError(f"应用图标 SVG 无效：{source}")
    image = QtGui.QImage(
        PREVIEW_SIZE, PREVIEW_SIZE, QtGui.QImage.Format.Format_ARGB32
    )
    image.fill(QtCore.Qt.GlobalColor.transparent)
    painter = QtGui.QPainter(image)
    try:
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        renderer.render(painter)
    finally:
        painter.end()
    buffer = QtCore.QBuffer()
    buffer.open(QtCore.QIODevice.OpenModeFlag.WriteOnly)
    if not image.save(buffer, "PNG"):
        raise RuntimeError("应用图标 PNG 渲染失败")
    return Image.open(io.BytesIO(bytes(buffer.data()))).convert("RGBA")


def main() -> int:
    """从同一 SVG 生成 PNG 与多帧 ICO，失败时中断构建并输出中文原因。"""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    # 构建机无需桌面会话，也不弹出空白窗口。
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    application = QtGui.QGuiApplication.instance() or QtGui.QGuiApplication([])
    try:
        image = render_icon(ASSET_DIR / "app-icon.svg")
        image.save(ASSET_DIR / "app-icon.png", format="PNG")
        # 同一透明原图统一缩放，保证窗口、任务栏和安装程序图形一致。
        image.save(
            ASSET_DIR / "app-icon.ico",
            format="ICO",
            sizes=[(size, size) for size in ICON_SIZES],
        )
        logger.info("应用图标已生成：%s；ICO 共 %s 个尺寸", ASSET_DIR, len(ICON_SIZES))
    except (OSError, RuntimeError) as exc:
        logger.error("应用图标生成失败：%s", exc)
        return 1
    application.processEvents()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
