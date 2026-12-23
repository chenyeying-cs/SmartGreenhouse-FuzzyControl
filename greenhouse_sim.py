# -*- coding: utf-8 -*-
"""
greenhouse_sim.py —— 温室大棚温湿度一阶简化模型

作用：为模糊控制器提供“被控对象”，使界面上的调节过程是真实算出来的动态过程，
而不是人为规定的动画。模型只保留两条主链路：

    温度：棚内升温来自太阳辐射（通风会削弱它的效果），散热来自与外界空气的换气换热
    湿度：作物蒸腾不断加湿，通风则把湿空气换成外界较干的空气

参数经过整定，使系统在“初夏晴天、外界 22 ℃ / 45 %”的工况下能在几十秒内稳定，
既便于课堂上演示，也符合真实温室“越通风越凉、越干”的定性规律。
"""


class GreenhouseModel(object):
    """一阶（无惯性）温室模型，dt 单位为“仿真步”，界面里 1 步 = 1 s。"""

    # 工况参数
    T_OUT = 22.0        # 外界气温 ℃
    H_OUT = 45.0        # 外界相对湿度 %
    SUN = 1.0           # 太阳辐射强度系数（1 = 初夏正午晴天）

    # 整定后的系数
    K_HEAT = 0.050      # 太阳辐射带来的升温速率 ℃/s
    K_EXCH = 0.020      # 换气换热系数
    K_TRANS = 0.060     # 作物蒸腾增湿速率 %/s
    K_DEHUM = 0.004     # 换气排湿系数

    def __init__(self, t=31.0, h=86.0, t_out=22.0, h_out=45.0, sun=1.0):
        self.T = float(t)
        self.H = float(h)
        self.T_OUT = float(t_out)
        self.H_OUT = float(h_out)
        self.SUN = float(sun)
        self.time = 0.0

    def reset(self, t=None, h=None):
        if t is not None:
            self.T = float(t)
        if h is not None:
            self.H = float(h)
        self.time = 0.0

    def step(self, u, dt=1.0):
        """给定通风开度 u(%) 推进一步，返回推进后的 (温度, 湿度)。"""
        f = max(0.0, min(1.0, u / 100.0))

        # 温度：辐射升温（通风削弱其累积）+ 换气与外界换热
        d_t = self.K_HEAT * self.SUN * (1.0 - 0.5 * f) + self.K_EXCH * f * (self.T_OUT - self.T)
        # 湿度：蒸腾增湿（通风时作物失水略减）+ 换气排湿
        d_h = self.K_TRANS * (1.0 - 0.6 * f) + self.K_DEHUM * f * (self.H_OUT - self.H)

        self.T = max(5.0, min(45.0, self.T + d_t * dt))
        self.H = max(20.0, min(95.0, self.H + d_h * dt))
        self.time += dt
        return self.T, self.H


if __name__ == '__main__':
    from fuzzy_engine import FuzzyGreenhouse, METHOD_CENTROID

    ctrl = FuzzyGreenhouse()
    model = GreenhouseModel(31.0, 86.0)
    print("步   时间   温度    湿度    开度")
    for k in range(0, 241):
        res = ctrl.infer(model.T, model.H, METHOD_CENTROID)
        u = res['output']
        if k % 20 == 0:
            print("%4d %5.0fs %6.2f %6.2f %6.1f%%" % (k, model.time, model.T, model.H, u))
        model.step(u, 1.0)
