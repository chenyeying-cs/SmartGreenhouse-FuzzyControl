# -*- coding: utf-8 -*-
"""
main.py —— 智能温室大棚模糊控制系统（程序入口）

运行方式：
    conda activate AI
    cd /d D:\\myAnacondaProjects\\SmartGreenhouse
    python main.py

依赖：PySide6；算法部分只用 Python 标准库，界面由 Qt Designer 设计后经 pyside6-uic 生成。
"""

import csv
import datetime
import os
import sys

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QFont, QIcon
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QFileDialog, QHeaderView,
                               QMainWindow, QMessageBox, QTableWidgetItem, QVBoxLayout)

from fuzzy_engine import (FuzzyGreenhouse, H_LABELS, H_NAMES, METHOD_CENTROID,
                          METHOD_MAX, RULE_TABLE, T_LABELS, T_NAMES, U_LABELS, U_NAMES)
from greenhouse_sim import GreenhouseModel
from greenhouse_ui import Ui_MainWindow
from widgets import GreenhouseScene, TrendChart


def app_dir():
    """返回程序所在目录，保证从任意工作目录启动都能定位资源文件。"""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def ensure_chinese_font():
    """确保中文字体可用。

    正常情况下 Qt 会自动读取系统字体；在离屏渲染等精简环境里 Qt 可能读不到
    字体库，界面上的中文会变成方框，这里显式从系统字体目录加载一次。
    """
    from PySide6.QtGui import QFont, QFontDatabase

    if 'Microsoft YaHei' in QFontDatabase.families():
        QApplication.setFont(QFont('Microsoft YaHei', 9))
        return
    for path in ('C:/Windows/Fonts/msyh.ttc', 'C:/Windows/Fonts/msyhbd.ttc',
                 'C:/Windows/Fonts/simhei.ttf'):
        if os.path.exists(path):
            QFontDatabase.addApplicationFont(path)
    if 'Microsoft YaHei' in QFontDatabase.families():
        QApplication.setFont(QFont('Microsoft YaHei', 9))


class MainWindow(QMainWindow, Ui_MainWindow):
    TABLE_HEADERS = ('序号', '温度前提', '湿度前提', '输出档位', '触发强度')

    def __init__(self):
        super().__init__()
        ensure_chinese_font()
        self.setupUi(self)
        self.setWindowTitle('智能温室大棚模糊控制系统')

        icon_path = os.path.join(app_dir(), 'assets', 'icon.png')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        # 算法对象
        self.controller = FuzzyGreenhouse()
        self.model = GreenhouseModel(float(self.dialTemp.value()), float(self.dialHum.value()))
        self.samples = []          # [(步号, 温度, 湿度, 开度), ...]
        self.step_no = 0

        # 把自己绘制的两个控件放进 Designer 里预留的 host
        self.scene = GreenhouseScene(self)
        layout_scene = QVBoxLayout(self.sceneHost)
        layout_scene.setContentsMargins(0, 0, 0, 0)
        layout_scene.addWidget(self.scene)

        self.chart = TrendChart(self)
        layout_chart = QVBoxLayout(self.chartHost)
        layout_chart.setContentsMargins(0, 0, 0, 0)
        layout_chart.addWidget(self.chart)

        # 开度要显示一位小数，最多 "100.0" 五个字符
        self.lcdOut.setDigitCount(5)
        self.lblStatus.setFont(QFont('Microsoft YaHei', 8))
        self._init_table()

        # 自动调节定时器：1 s 一步
        self.auto_running = False
        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self._tick)

        # 信号与槽
        self.dialTemp.valueChanged.connect(self._on_manual_input)
        self.dialHum.valueChanged.connect(self._on_manual_input)
        self.cbMethod.currentIndexChanged.connect(self._on_method_changed)
        self.btnCalc.clicked.connect(self.calculate_once)
        self.btnAuto.clicked.connect(self.start_auto)
        self.btnStop.clicked.connect(self.stop_auto)
        self.btnSave.clicked.connect(self.save_csv)

        self.calculate_once()

    # ------------------------------------------------------------ 初始化
    def _init_table(self):
        table = self.tableWidget
        table.setColumnCount(len(self.TABLE_HEADERS))
        table.setHorizontalHeaderLabels(list(self.TABLE_HEADERS))
        table.setRowCount(9)
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.setSelectionMode(QAbstractItemView.NoSelection)
        table.setWordWrap(False)
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(23)
        table.setColumnWidth(0, 44)
        table.setColumnWidth(1, 76)
        table.setColumnWidth(2, 76)
        table.setColumnWidth(3, 96)
        table.setColumnWidth(4, 84)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        no = 0
        for i, tname in enumerate(T_NAMES):
            for j, hname in enumerate(H_NAMES):
                level = RULE_TABLE[i][j]
                for col, text in enumerate((
                        str(no + 1), '%s(%s)' % (tname, T_LABELS[tname]),
                        '%s(%s)' % (hname, H_LABELS[hname]), '%s(%s)' % (level, U_LABELS[level]))):
                    item = QTableWidgetItem(text)
                    item.setTextAlignment(Qt.AlignCenter)
                    table.setItem(no, col, item)
                table.setItem(no, 4, QTableWidgetItem('-'))
                table.item(no, 4).setTextAlignment(Qt.AlignCenter)
                no += 1

    # ------------------------------------------------------------ 工具
    def current_method(self):
        return METHOD_CENTROID if self.cbMethod.currentIndex() == 0 else METHOD_MAX

    def method_label(self):
        return '重心法' if self.current_method() == METHOD_CENTROID else '最大隶属度法'

    def _show_result(self, res):
        """把一次推理结果画到界面：LCD、场景、推理过程、规则强度表。"""
        self.lcdOut.display(round(res['output'], 1))
        self.lcdTemp.display(int(round(res['t'])))
        self.lcdHum.display(int(round(res['h'])))
        self.scene.set_state(res['t'], res['h'], res['output'])
        self.textBrowser.setPlainText(self.controller.explain(res))
        self.textBrowser.verticalScrollBar().setValue(0)

        table = self.tableWidget
        best = max(res['agg'].values()) if res['agg'] else 0.0
        for row, rule in enumerate(res['rules']):
            s = rule['strength']
            item = table.item(row, 4)
            item.setText('%.2f' % s)
            if best > 0 and abs(s - best) < 1e-9:
                item.setBackground(QColor(198, 232, 200))
            elif s > 0:
                item.setBackground(QColor(235, 246, 236))
            else:
                item.setBackground(QColor(252, 252, 252))

    # ------------------------------------------------------------ 单点计算
    def calculate_once(self):
        t = float(self.dialTemp.value())
        h = float(self.dialHum.value())
        res = self.controller.infer(t, h, self.current_method())

        self.model.reset(t, h)
        self.step_no = 0
        self.samples = [(0, t, h, res['output'])]
        self.chart.clear()
        self.chart.add_point(0, t, h, res['output'])

        self._show_result(res)
        self.lblStatus.setText('单点：%s，u=%.1f %%' % (self.method_label(), res['output']))

    def _on_manual_input(self, _value=None):
        self.lcdTemp.display(self.dialTemp.value())
        self.lcdHum.display(self.dialHum.value())
        if not self.auto_running:
            self.calculate_once()

    def _on_method_changed(self, _index=None):
        if self.auto_running:
            res = self.controller.infer(self.model.T, self.model.H, self.current_method())
            self._show_result(res)
            self.lblStatus.setText('已切换为%s' % self.method_label())
        else:
            self.calculate_once()

    # ------------------------------------------------------------ 自动调节
    def start_auto(self):
        if self.auto_running:
            return
        t0 = float(self.dialTemp.value())
        h0 = float(self.dialHum.value())
        self.model.reset(t0, h0)
        self.step_no = 0
        self.samples = []
        self.chart.clear()

        res = self.controller.infer(t0, h0, self.current_method())
        self.samples.append((0, t0, h0, res['output']))
        self.chart.add_point(0, t0, h0, res['output'])
        self._show_result(res)

        self.auto_running = True
        self.btnAuto.setEnabled(False)
        self.btnStop.setEnabled(True)
        self.dialTemp.setEnabled(False)
        self.dialHum.setEnabled(False)
        self.cbMethod.setEnabled(False)
        self.timer.start()
        self.lblStatus.setText('自动调节中：起点 %.1f ℃ / %.1f %%' % (t0, h0))

    def _tick(self):
        if not self.auto_running:
            return
        t, h = self.model.T, self.model.H
        res = self.controller.infer(t, h, self.current_method())
        u = res['output']

        self.step_no += 1
        self.samples.append((self.step_no, t, h, u))
        self.chart.add_point(self.step_no, t, h, u)
        self._show_result(res)

        # 旋钮跟随仿真状态（屏蔽信号，避免触发手动计算）
        for dial, value in ((self.dialTemp, t), (self.dialHum, h)):
            dial.blockSignals(True)
            dial.setValue(int(round(value)))
            dial.blockSignals(False)

        self.model.step(u, 1.0)
        self.lblStatus.setText('t=%d s   T=%.2f ℃   H=%.2f %%   u=%.1f %%'
                               % (self.step_no, t, h, u))

    def stop_auto(self):
        if not self.auto_running:
            return
        self.timer.stop()
        self.auto_running = False
        self.btnAuto.setEnabled(True)
        self.btnStop.setEnabled(False)
        self.dialTemp.setEnabled(True)
        self.dialHum.setEnabled(True)
        self.cbMethod.setEnabled(True)
        self.lblStatus.setText('已停止：共 %d 点，可导出 CSV' % len(self.samples))

    # ------------------------------------------------------------ 导出数据
    def save_csv(self):
        if not self.samples:
            QMessageBox.information(self, '提示', '当前还没有运行数据，请先单点计算或启动自动调节。')
            return
        data_dir = os.path.join(app_dir(), 'data')
        if not os.path.isdir(data_dir):
            os.makedirs(data_dir, exist_ok=True)
        default = os.path.join(
            data_dir, 'run_%s.csv' % datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
        path, _filter = QFileDialog.getSaveFileName(self, '保存运行数据', default, 'CSV 文件 (*.csv)')
        if not path:
            return
        try:
            with open(path, 'w', newline='', encoding='utf-8-sig') as fp:
                writer = csv.writer(fp)
                writer.writerow(['序号', '时间(s)', '温度(℃)', '湿度(%)', '通风开度(%)', '去模糊方法'])
                for row in self.samples:
                    writer.writerow([row[0], '%d' % row[0], '%.2f' % row[1],
                                     '%.2f' % row[2], '%.1f' % row[3], self.method_label()])
        except OSError as exc:
            QMessageBox.warning(self, '保存失败', '写入文件时出错：%s' % exc)
            return
        self.lblStatus.setText('已导出 %d 行数据 → %s' % (len(self.samples), path))
        QMessageBox.information(self, '导出成功', '运行数据已保存到：\n%s' % path)


def selftest():
    """无界面自检：验证程序能在当前环境中独立启动并完成一次闭环控制。

    用法：python main.py --selftest
    """
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    app = QApplication(sys.argv[:1])
    win = MainWindow()
    win.show()
    win.start_auto()
    win.timer.stop()
    for _ in range(5):
        win._tick()
    win.stop_auto()
    print('SELFTEST OK  PySide6=%s  u=%.1f%%  T=%.2f℃  H=%.2f%%'
          % (__import__('PySide6').__version__, win.lcdOut.value(), win.model.T, win.model.H))
    return 0


def main():
    if '--selftest' in sys.argv:
        sys.exit(selftest())
    app = QApplication(sys.argv)
    app.setApplicationName('智能温室大棚模糊控制系统')
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
