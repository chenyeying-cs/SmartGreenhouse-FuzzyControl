# -*- coding: utf-8 -*-
"""
widgets.py —— 两个自绘控件（不依赖任何图片文件与第三方绘图库）

GreenhouseScene：温室大棚示意图。通风开度直接决定窗扇的开启角度与风扇转速，
                 天空颜色随棚内温度变化，右侧两根立柱分别显示温度、湿度。
TrendChart    ：温度 / 湿度 / 通风开度三条实时曲线，用于观察控制过程是否收敛。
"""

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import (QBrush, QColor, QFont, QLinearGradient, QPainter,
                           QPainterPath, QPen, QPolygonF, QRadialGradient)
from PySide6.QtWidgets import QWidget

CH_FONT = 'Microsoft YaHei'


def _lerp(c1, c2, k):
    """颜色线性插值，k ∈ [0,1]。"""
    k = max(0.0, min(1.0, k))
    return QColor(
        int(c1.red() + (c2.red() - c1.red()) * k),
        int(c1.green() + (c2.green() - c1.green()) * k),
        int(c1.blue() + (c2.blue() - c1.blue()) * k),
    )


class GreenhouseScene(QWidget):
    """温室场景：棚体 + 作物 + 通风天窗 + 排风扇 + 温湿度立柱。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.t = 31.0
        self.h = 86.0
        self.u = 0.0
        self.fan_angle = 0.0
        self.setMinimumSize(320, 200)
        self._timer = QTimer(self)
        self._timer.setInterval(50)
        self._timer.timeout.connect(self._spin)
        self._timer.start()

    # -------------------------------------------------- 数据接口
    def set_state(self, t, h, u):
        self.t = float(t)
        self.h = float(h)
        self.u = float(u)
        self.update()

    def _spin(self):
        self.fan_angle = (self.fan_angle + 3.0 + self.u * 0.35) % 360.0
        if self.u > 1.0:
            self.update()

    # -------------------------------------------------- 绘制
    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        w = float(self.width())
        h = float(self.height())

        k_temp = (self.t - 10.0) / 30.0
        sky_top = _lerp(QColor(150, 205, 235), QColor(250, 190, 120), k_temp)
        sky_bot = _lerp(QColor(215, 240, 250), QColor(255, 225, 190), k_temp)

        # 天空
        grad = QLinearGradient(0, 0, 0, h * 0.58)
        grad.setColorAt(0.0, sky_top)
        grad.setColorAt(1.0, sky_bot)
        p.fillRect(QRectF(0, 0, w, h * 0.58), QBrush(grad))

        # 太阳
        sun = QPointF(w * 0.80, h * 0.15)
        r = 15.0 + k_temp * 8.0
        glow = QRadialGradient(sun, r * 2.4)
        glow.setColorAt(0.0, QColor(255, 240, 170, 230))
        glow.setColorAt(0.55, QColor(255, 220, 130, 90))
        glow.setColorAt(1.0, QColor(255, 220, 130, 0))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(glow))
        p.drawEllipse(sun, r * 2.4, r * 2.4)
        p.setBrush(QColor(255, 214, 102))
        p.drawEllipse(sun, r, r)

        # 地面
        ground = QLinearGradient(0, h * 0.58, 0, h)
        ground.setColorAt(0.0, QColor(140, 185, 105))
        ground.setColorAt(1.0, QColor(88, 132, 70))
        p.fillRect(QRectF(0, h * 0.58, w, h * 0.42), QBrush(ground))

        # ---------------- 温室棚体 ----------------
        x0, x1 = 18.0, w * 0.68
        y_top, y_bot = h * 0.40, h * 0.86
        arch = (x1 - x0) * 0.26

        body = QPainterPath()
        body.moveTo(x0, y_bot)
        body.lineTo(x0, y_top)
        roof = QRectF(x0, y_top - arch, x1 - x0, arch * 2.0)
        body.arcTo(roof, 180.0, -180.0)
        body.lineTo(x1, y_bot)
        body.lineTo(x0, y_bot)

        p.setPen(QPen(QColor(47, 107, 63), 2.6))
        p.setBrush(QColor(226, 244, 255, 205))
        p.drawPath(body)

        # 棚内地面
        floor = QRectF(x0 + 4, y_bot - h * 0.10, (x1 - x0) - 8, h * 0.10)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(150, 112, 70, 190))
        p.drawRect(floor)

        # 骨架竖线
        p.setPen(QPen(QColor(47, 107, 63, 150), 1.2))
        for i in range(1, 6):
            xx = x0 + (x1 - x0) * i / 6.0
            p.drawLine(QPointF(xx, y_top), QPointF(xx, y_bot))
        p.drawLine(QPointF(x0, y_top), QPointF(x1, y_top))

        # 作物
        p.setPen(Qt.NoPen)
        for i in range(6):
            cx = x0 + 26 + i * ((x1 - x0 - 52) / 5.0)
            base = y_bot - h * 0.10
            stem_h = 20 + k_temp * 10
            p.setBrush(QColor(46, 125, 50))
            p.drawRect(QRectF(cx - 1.5, base - stem_h, 3.0, stem_h))
            p.setBrush(QColor(102, 187, 106))
            p.drawEllipse(QPointF(cx - 7, base - stem_h * 0.65), 8.0, 4.5)
            p.drawEllipse(QPointF(cx + 7, base - stem_h * 0.82), 8.0, 4.5)
            p.setBrush(QColor(255, 167, 38))
            p.drawEllipse(QPointF(cx, base - stem_h - 2), 3.2, 3.2)

        # ---------------- 通风天窗（随开度旋转打开） ----------------
        angle = self.u / 100.0 * 55.0
        mid = (x0 + x1) / 2.0
        half = (x1 - x0) / 2.0
        for i in range(4):
            frac = (i + 0.8) / 4.6
            hx = x0 + (x1 - x0) * frac
            # 让窗扇的铰链落在拱顶曲线上
            k = max(0.0, 1.0 - ((hx - mid) / half) ** 2)
            hy = y_top - arch * (k ** 0.5)
            p.save()
            p.translate(hx, hy)
            p.rotate(-angle)
            p.setPen(QPen(QColor(47, 107, 63), 1.6))
            p.setBrush(QColor(178, 226, 252, 235))
            p.drawRect(QRectF(-13, -11, 26, 11))
            p.restore()

        # ---------------- 排风扇 ----------------
        fc = QPointF(x1 - 34, y_bot - h * 0.24)
        fr = 17.0
        p.setPen(QPen(QColor(70, 90, 80), 2.0))
        p.setBrush(QColor(235, 245, 240))
        p.drawEllipse(fc, fr, fr)
        p.save()
        p.translate(fc)
        p.rotate(self.fan_angle)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(96, 160, 130, 230))
        for k in range(4):
            p.save()
            p.rotate(k * 90.0)
            p.drawPolygon(QPolygonF([
                QPointF(0, 0), QPointF(fr * 0.78, -fr * 0.30), QPointF(fr * 0.78, fr * 0.30)
            ]))
            p.restore()
        p.restore()

        # ---------------- 温湿度立柱 ----------------
        for idx, (val, vmin, vmax, color, title) in enumerate((
                (self.t, 10.0, 40.0, QColor(226, 84, 46), 'T'),
                (self.h, 20.0, 95.0, QColor(38, 120, 190), 'H'))):
            bx = w - 44 + idx * 22
            top, bot = h * 0.22, h * 0.82
            p.setPen(QPen(QColor(120, 120, 120), 1.0))
            p.setBrush(QColor(250, 250, 250, 220))
            p.drawRoundedRect(QRectF(bx, top, 14, bot - top), 5, 5)
            kk = (val - vmin) / (vmax - vmin)
            kk = max(0.0, min(1.0, kk))
            bar_h = (bot - top - 4) * kk
            p.setPen(Qt.NoPen)
            p.setBrush(color)
            p.drawRoundedRect(QRectF(bx + 2, bot - 2 - bar_h, 10, bar_h), 4, 4)
            p.setPen(QColor(60, 60, 60))
            p.setFont(QFont(CH_FONT, 7))
            p.drawText(QRectF(bx - 6, bot + 2, 26, 14), Qt.AlignCenter, title)

        # ---------------- 左上角读数 ----------------
        box = QRectF(10, 10, 190, 26)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 255, 255, 215))
        p.drawRoundedRect(box, 6, 6)
        p.setPen(QColor(35, 35, 35))
        p.setFont(QFont(CH_FONT, 9))
        p.drawText(box.adjusted(8, 0, -4, 0), Qt.AlignVCenter | Qt.AlignLeft,
                   'T %.1f ℃    H %.1f %%    u %.0f %%' % (self.t, self.h, self.u))

        p.end()


class TrendChart(QWidget):
    """三条实时曲线：温度（红）、湿度（蓝）、通风开度（绿）。"""

    MAX_POINTS = 300

    def __init__(self, parent=None):
        super().__init__(parent)
        self.data = []          # [(t, T, H, u), ...]
        self.setMinimumSize(320, 180)

    def clear(self):
        self.data = []
        self.update()

    def add_point(self, t, temp, hum, u):
        self.data.append((float(t), float(temp), float(hum), float(u)))
        if len(self.data) > self.MAX_POINTS:
            self.data = self.data[-self.MAX_POINTS:]
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        w, h = float(self.width()), float(self.height())

        p.fillRect(QRectF(0, 0, w, h), QColor(252, 253, 255))

        left, right, top, bottom = 42.0, 12.0, 16.0, 24.0
        pw = w - left - right
        ph = h - top - bottom

        # 网格与纵轴
        p.setFont(QFont(CH_FONT, 7))
        for i in range(5):
            v = i * 25.0
            y = top + ph - ph * (v / 100.0)
            p.setPen(QPen(QColor(228, 230, 235), 1.0))
            p.drawLine(QPointF(left, y), QPointF(left + pw, y))
            p.setPen(QColor(110, 110, 110))
            p.drawText(QRectF(2, y - 7, left - 6, 14), Qt.AlignRight | Qt.AlignVCenter, '%d' % v)

        # 目标温度参考线
        p.setPen(QPen(QColor(226, 84, 46, 90), 1.0, Qt.DashLine))
        y25 = top + ph - ph * (25.0 / 100.0)
        p.drawLine(QPointF(left, y25), QPointF(left + pw, y25))

        p.setPen(QPen(QColor(150, 150, 150), 1.0))
        p.drawRect(QRectF(left, top, pw, ph))

        if len(self.data) < 1:
            p.setPen(QColor(140, 140, 140))
            p.setFont(QFont(CH_FONT, 8))
            p.drawText(QRectF(left, top, pw, ph), Qt.AlignCenter, '暂无数据：启动自动调节或点击单点计算')
            p.end()
            return

        n = len(self.data)
        x_at = lambda i: left + pw * (i / float(max(n - 1, 1)))
        y_at = lambda v: top + ph - ph * (max(0.0, min(100.0, v)) / 100.0)

        series = (
            (1, QColor(226, 84, 46), '温度'),
            (2, QColor(38, 120, 190), '湿度'),
            (3, QColor(46, 147, 60), '开度'),
        )
        for idx, color, _name in series:
            path = QPainterPath()
            for i, row in enumerate(self.data):
                pt = QPointF(x_at(i), y_at(row[idx]))
                if i == 0:
                    path.moveTo(pt)
                else:
                    path.lineTo(pt)
            p.setPen(QPen(color, 2.0))
            p.setBrush(Qt.NoBrush)
            p.drawPath(path)

        # 只有一个采样点时画成圆点，避免曲线看不见
        if n == 1:
            for idx, color, _name in series:
                p.setPen(QPen(color, 1.5))
                p.setBrush(color)
                p.drawEllipse(QPointF(x_at(0), y_at(self.data[0][idx])), 3.5, 3.5)

        # 图例
        lx = left + 8
        for _idx, color, name in series:
            p.setPen(Qt.NoPen)
            p.setBrush(color)
            p.drawRect(QRectF(lx, top + 6, 12, 8))
            p.setPen(QColor(70, 70, 70))
            p.setFont(QFont(CH_FONT, 7))
            p.drawText(QRectF(lx + 15, top + 2, 44, 16), Qt.AlignLeft | Qt.AlignVCenter, name)
            lx += 62

        # 横轴说明
        p.setPen(QColor(110, 110, 110))
        p.setFont(QFont(CH_FONT, 7))
        p.drawText(QRectF(left, h - 18, pw, 14), Qt.AlignCenter, 't / s（共 %d 个采样点）' % n)

        p.end()
