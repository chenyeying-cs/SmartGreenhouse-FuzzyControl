# -*- coding: utf-8 -*-
"""
tools/capture.py —— 批量跑一遍程序，产出运行截图与运行指标。

用法（在项目目录下）：
    set QT_QPA_PLATFORM=offscreen
    python tools/capture.py

产出：
    screenshots/*.png     6 张界面截图 + 1 张场景特写
    data/auto_run_demo.csv 自动调节 240 s 的逐秒数据（可直接用 Excel 打开）
    tools/run_summary.txt  关键指标摘要
"""

import csv
import os
import sys

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PySide6.QtWidgets import QApplication

import main as app_module
from fuzzy_engine import FuzzyGreenhouse, METHOD_CENTROID, METHOD_MAX

SHOT_DIR = os.path.join(ROOT, 'screenshots')
DATA_DIR = os.path.join(ROOT, 'data')


def shot(win, name):
    QApplication.processEvents()
    path = os.path.join(SHOT_DIR, name)
    win.grab().save(path, 'PNG')
    print('截图：%s' % name)


def main():
    os.makedirs(SHOT_DIR, exist_ok=True)
    os.makedirs(DATA_DIR, exist_ok=True)

    app = QApplication(sys.argv[:1])
    win = app_module.MainWindow()
    win.resize(1200, 720)
    win.show()
    QApplication.processEvents()

    lines = []

    # ---------- 图 1：初始界面（31 ℃ / 86 %，重心法） ----------
    shot(win, '01_initial.png')
    lines.append('[初始] T=31 H=86 开度=%.1f%%' % win.lcdOut.value())

    # ---------- 图 2：低负荷工况 20 ℃ / 45 % ----------
    win.dialTemp.setValue(20)
    win.dialHum.setValue(45)
    win.calculate_once()
    shot(win, '02_low_load.png')
    lines.append('[单点] T=20 H=45 开度=%.1f%%' % win.lcdOut.value())

    # ---------- 图 3：高温高湿 35 ℃ / 88 % ----------
    win.dialTemp.setValue(35)
    win.dialHum.setValue(88)
    win.calculate_once()
    shot(win, '03_high_load.png')
    lines.append('[单点] T=35 H=88 开度=%.1f%%' % win.lcdOut.value())

    # ---------- 图 4：同一工况切换到最大隶属度法 ----------
    win.dialTemp.setValue(31)
    win.dialHum.setValue(86)
    win.cbMethod.setCurrentIndex(1)
    win.calculate_once()
    shot(win, '04_method_max.png')
    lines.append('[对照] T=31 H=86 最大隶属度法 开度=%.1f%%' % win.lcdOut.value())

    # ---------- 图 5/6：自动闭环调节（31 ℃ / 86 % → 稳定） ----------
    win.cbMethod.setCurrentIndex(0)
    win.dialTemp.setValue(31)
    win.dialHum.setValue(86)
    win.start_auto()
    win.timer.stop()            # 手动推进，避免真的等待 240 秒

    rows = [(0, win.model.T, win.model.H, win.samples[0][3])]
    for k in range(1, 241):
        win._tick()
        rows.append((k, win.samples[-1][1], win.samples[-1][2], win.samples[-1][3]))
        if k == 60:
            shot(win, '05_auto_mid.png')
    shot(win, '06_auto_settled.png')
    win.stop_auto()
    QApplication.processEvents()

    # 场景特写（单张大图）
    win.scene.resize(700, 400)
    QApplication.processEvents()
    win.scene.grab().save(os.path.join(SHOT_DIR, '07_scene_closeup.png'), 'PNG')
    win.scene.resize(470, 278)
    print('截图：07_scene_closeup.png')

    # ---------- 导出 CSV ----------
    csv_path = os.path.join(DATA_DIR, 'auto_run_demo.csv')
    with open(csv_path, 'w', newline='', encoding='utf-8-sig') as fp:
        writer = csv.writer(fp)
        writer.writerow(['时间(s)', '温度(℃)', '湿度(%)', '通风开度(%)'])
        for k, t, h, u in rows:
            writer.writerow([k, '%.2f' % t, '%.2f' % h, '%.1f' % u])
    print('数据：%s（%d 行）' % (csv_path, len(rows)))

    # ---------- 关键指标 ----------
    tail = rows[-20:]
    t_ss = sum(r[1] for r in tail) / len(tail)
    h_ss = sum(r[2] for r in tail) / len(tail)
    u_ss = sum(r[3] for r in tail) / len(tail)
    settle_T = next(k for k, t, h, u in rows if abs(t - t_ss) < 0.5)
    settle_H = next(k for k, t, h, u in rows if abs(h - h_ss) < 0.5)
    lines.append('[闭环] 初始 31.00 ℃ / 86.00 %')
    lines.append('[闭环] 稳态 T=%.2f ℃  H=%.2f %%  u=%.1f %%' % (t_ss, h_ss, u_ss))
    lines.append('[闭环] 温度进入 ±0.5 ℃ 用时 %d s' % settle_T)
    lines.append('[闭环] 湿度进入 ±0.5 %% 用时 %d s' % settle_H)
    lines.append('[闭环] 温度累计下降 %.2f ℃' % (31.0 - t_ss))
    lines.append('[闭环] 60 s 时 T=%.2f H=%.2f u=%.1f' % (rows[60][1], rows[60][2], rows[60][3]))
    lines.append('[闭环] 120 s 时 T=%.2f H=%.2f u=%.1f' % (rows[120][1], rows[120][2], rows[120][3]))
    lines.append('[闭环] 180 s 时 T=%.2f H=%.2f u=%.1f' % (rows[180][1], rows[180][2], rows[180][3]))
    lines.append('[闭环] 240 s 时 T=%.2f H=%.2f u=%.1f' % (rows[240][1], rows[240][2], rows[240][3]))

    # ---------- 9 组单点：两种去模糊方法对照 ----------
    ctrl = FuzzyGreenhouse()
    lines.append('')
    lines.append('输入T  输入H   重心法u   最大隶属度法u')
    for (t, h) in [(15, 30), (20, 45), (22, 70), (25, 50), (26, 65),
                   (28, 75), (31, 86), (33, 80), (38, 92)]:
        rm = ctrl.infer(t, h, METHOD_MAX)
        rc = ctrl.infer(t, h, METHOD_CENTROID)
        lines.append('%5.0f  %5.0f   %7.1f   %10.1f' % (t, h, rc['output'], rm['output']))

    with open(os.path.join(ROOT, 'tools', 'run_summary.txt'), 'w', encoding='utf-8') as fp:
        fp.write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
