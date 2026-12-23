# -*- coding: utf-8 -*-
"""tools/make_icon.py —— 生成程序图标 assets/icon.png（纯代码绘制，便于随时重新生成）。"""

import os
import sys

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QImage, QLinearGradient, QPainter, QPainterPath, QPen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def build(size=256):
    img = QImage(size, size, QImage.Format_ARGB32)
    img.fill(Qt.transparent)

    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing, True)

    # 圆角底
    grad = QLinearGradient(0, 0, size, size)
    grad.setColorAt(0.0, QColor(56, 142, 60))
    grad.setColorAt(1.0, QColor(27, 94, 32))
    p.setPen(Qt.NoPen)
    p.setBrush(grad)
    p.drawRoundedRect(QRectF(6, 6, size - 12, size - 12), size * 0.22, size * 0.22)

    # 温室拱顶
    p.setBrush(QColor(226, 244, 255, 235))
    p.setPen(QPen(QColor(255, 255, 255, 230), size * 0.028))
    roof = QPainterPath()
    roof.moveTo(size * 0.20, size * 0.74)
    roof.lineTo(size * 0.20, size * 0.52)
    roof.arcTo(QRectF(size * 0.20, size * 0.24, size * 0.60, size * 0.56), 180, -180)
    roof.lineTo(size * 0.80, size * 0.74)
    roof.closeSubpath()
    p.drawPath(roof)

    # 棚内两片叶子
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(46, 125, 50))
    p.drawEllipse(QPointF(size * 0.38, size * 0.60), size * 0.075, size * 0.045)
    p.drawEllipse(QPointF(size * 0.55, size * 0.63), size * 0.085, size * 0.05)
    p.setBrush(QColor(102, 187, 106))
    p.drawEllipse(QPointF(size * 0.44, size * 0.55), size * 0.07, size * 0.04)

    # 温度计（右侧）
    body = QRectF(size * 0.66, size * 0.22, size * 0.075, size * 0.34)
    p.setBrush(QColor(255, 255, 255))
    p.setPen(QPen(QColor(200, 60, 40), size * 0.014))
    p.drawRoundedRect(body, size * 0.04, size * 0.04)
    p.setBrush(QColor(226, 84, 46))
    p.setPen(Qt.NoPen)
    p.drawEllipse(QPointF(body.center().x(), body.bottom() + size * 0.035), size * 0.045, size * 0.045)
    p.drawRoundedRect(QRectF(body.center().x() - size * 0.012, size * 0.36,
                             size * 0.024, size * 0.20), size * 0.012, size * 0.012)

    # 字母 u
    p.setPen(QColor(255, 255, 255))
    f = QFont('Georgia', int(size * 0.20))
    f.setItalic(True)
    p.setFont(f)
    p.drawText(QRectF(0, size * 0.60, size * 0.55, size * 0.30), Qt.AlignCenter, 'u')

    p.end()
    return img


def main():
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    from PySide6.QtGui import QGuiApplication
    app = QGuiApplication(sys.argv[:1])   # 离屏绘制文字需要 GUI 应用实例
    out_dir = os.path.join(ROOT, 'assets')
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, 'icon.png')
    if not build(256).save(path, 'PNG'):
        print('保存失败：%s' % path)
        sys.exit(1)
    print('已生成：%s' % path)


if __name__ == '__main__':
    main()
