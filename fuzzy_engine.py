# -*- coding: utf-8 -*-
"""
fuzzy_engine.py —— 智能温室大棚模糊控制核心

只依赖 Python 标准库，不含任何第三方包，便于在任意环境中单独运行/测试。

通用 Mamdani 型模糊控制器的实现思路：
    输入 1：棚内温度 T ，论域 [10, 40] ℃ ，模糊子集 LT(凉) / MT(适宜) / HT(热)
    输入 2：棚内湿度 H ，论域 [20, 95] %  ，模糊子集 LD(干燥) / MD(适中) / HD(潮湿)
    输出  ：通风开度 u ，论域 [0, 100] % ，模糊子集 OFF(关闭) / L(一档) / M(二档) / H(三档) / VH(四档)
    规则  ：3 × 3 = 9 条，取小(min)求触发强度、取大(max)聚合，最后去模糊得到精确开度。
"""

# ---------------------------------------------------------------- 论域与标签
T_MIN, T_MAX = 10.0, 40.0
H_MIN, H_MAX = 20.0, 95.0
U_MIN, U_MAX = 0.0, 100.0

T_NAMES = ('LT', 'MT', 'HT')
H_NAMES = ('LD', 'MD', 'HD')
U_NAMES = ('OFF', 'L', 'M', 'H', 'VH')

T_LABELS = {'LT': '凉', 'MT': '适宜', 'HT': '热'}
H_LABELS = {'LD': '干燥', 'MD': '适中', 'HD': '潮湿'}
U_LABELS = {'OFF': '关闭', 'L': '一档', 'M': '二档', 'H': '三档', 'VH': '四档'}

# 输出模糊子集的峰位（最大隶属度法取它，重心法把它当作三角形/梯形模糊集）
U_PEAK = {'OFF': 0.0, 'L': 25.0, 'M': 50.0, 'H': 75.0, 'VH': 100.0}

# 规则表：行 = 温度子集，列 = 湿度子集，表内 = 通风档位
RULE_TABLE = (
    ('OFF', 'OFF', 'L'),    # LT 凉
    ('L',   'M',   'H'),    # MT 适宜
    ('M',   'H',   'VH'),   # HT 热
)

# 去模糊方法标识
METHOD_MAX = 'max'
METHOD_CENTROID = 'centroid'


# ---------------------------------------------------------------- 隶属度函数
def _left_shoulder(x, p, q):
    """左肩形：x ≤ p 时为 1，x ≥ q 时为 0，中间线性下降。"""
    if x <= p:
        return 1.0
    if x >= q:
        return 0.0
    return (q - x) / (q - p)


def _right_shoulder(x, p, q):
    """右肩形：x ≤ p 时为 0，x ≥ q 时为 1，中间线性上升。"""
    if x <= p:
        return 0.0
    if x >= q:
        return 1.0
    return (x - p) / (q - p)


def _triangle(x, a, b, c):
    """三角形：在 a、c 处为 0，在 b 处为 1。"""
    if x <= a or x >= c:
        return 0.0
    if x < b:
        return (x - a) / (b - a)
    return (c - x) / (c - b)


def temp_membership(t):
    """棚内温度对各模糊子集的隶属度。分段点：18 / 26 / 34 ℃。"""
    return {
        'LT': _left_shoulder(t, 18.0, 26.0),
        'MT': _triangle(t, 18.0, 26.0, 34.0),
        'HT': _right_shoulder(t, 26.0, 34.0),
    }


def hum_membership(h):
    """棚内湿度对各模糊子集的隶属度。分段点：40 / 60 / 80 %。"""
    return {
        'LD': _left_shoulder(h, 40.0, 60.0),
        'MD': _triangle(h, 40.0, 60.0, 80.0),
        'HD': _right_shoulder(h, 60.0, 80.0),
    }


def out_membership(level, u):
    """输出论域上某一档位的隶属度（用于重心法积分）。"""
    if level == 'OFF':
        return _left_shoulder(u, 0.0, 25.0)
    if level == 'L':
        return _triangle(u, 0.0, 25.0, 50.0)
    if level == 'M':
        return _triangle(u, 25.0, 50.0, 75.0)
    if level == 'H':
        return _triangle(u, 50.0, 75.0, 100.0)
    if level == 'VH':
        return _right_shoulder(u, 75.0, 100.0)
    return 0.0


# ---------------------------------------------------------------- 控制器
class FuzzyGreenhouse(object):
    """温室通风模糊控制器：infer() 一次完成“隶属度 → 规则 → 聚合 → 去模糊”。"""

    def __init__(self):
        self.last = None

    # -------------------------------------------------- 推理主流程
    def infer(self, t, h, method=METHOD_CENTROID):
        t = float(max(T_MIN, min(T_MAX, t)))
        h = float(max(H_MIN, min(H_MAX, h)))

        mt = temp_membership(t)
        mh = hum_membership(h)

        # 一、逐条规则取小求触发强度
        rules = []
        for i, tname in enumerate(T_NAMES):
            for j, hname in enumerate(H_NAMES):
                level = RULE_TABLE[i][j]
                strength = min(mt[tname], mh[hname])
                rules.append({
                    'no': i * 3 + j + 1,
                    't': tname,
                    'h': hname,
                    'out': level,
                    'strength': strength,
                })

        # 二、按输出档位取大聚合
        agg = dict((lv, 0.0) for lv in U_NAMES)
        for r in rules:
            if r['strength'] > agg[r['out']]:
                agg[r['out']] = r['strength']

        # 三、去模糊
        if method == METHOD_MAX:
            output = self._defuzz_max(agg)
        else:
            output = self._defuzz_centroid(agg)

        self.last = {
            't': t, 'h': h,
            'mt': mt, 'mh': mh,
            'rules': rules, 'agg': agg,
            'output': output, 'method': method,
        }
        return self.last

    # -------------------------------------------------- 两种去模糊
    @staticmethod
    def _defuzz_max(agg):
        """最大隶属度法：取触发强度最大的档位，用该档位峰位作为开度。
        若多个档位并列最大，取这些档位峰位的平均值（避免输出在并列点跳变）。"""
        best = max(agg.values())
        if best <= 1e-12:
            return 0.0
        tied = [lv for lv in U_NAMES if abs(agg[lv] - best) < 1e-9]
        return sum(U_PEAK[lv] for lv in tied) / float(len(tied))

    @staticmethod
    def _defuzz_centroid(agg, step=0.5):
        """重心法：把聚合后的输出模糊集按 0.5% 离散化，求面积重心。"""
        num = 0.0
        den = 0.0
        u = U_MIN
        while u <= U_MAX + 1e-9:
            mu = 0.0
            for lv in U_NAMES:
                s = agg[lv]
                if s > 0.0:
                    m = min(s, out_membership(lv, u))
                    if m > mu:
                        mu = m
            num += u * mu
            den += mu
            u += step
        return 0.0 if den <= 1e-12 else num / den

    # -------------------------------------------------- 生成推理过程文字
    def explain(self, res):
        mt, mh = res['mt'], res['mh']
        ranked = sorted(res['rules'], key=lambda r: -r['strength'])
        top1, top2 = ranked[0], ranked[1]

        lines = []
        lines.append("【输入】T = %.1f ℃ ，H = %.1f %%" % (res['t'], res['h']))
        lines.append("一、隶属度（分段线性隶属度函数）")
        lines.append("  LT=%.2f MT=%.2f HT=%.2f  （凉/适宜/热）" % (mt['LT'], mt['MT'], mt['HT']))
        lines.append("  LD=%.2f MD=%.2f HD=%.2f  （干/适中/湿）" % (mh['LD'], mh['MD'], mh['HD']))
        lines.append("二、规则触发强度（取小 min，9 条见下表）")
        lines.append("  最强：规则%d %s+%s→%s  %.2f"
                     % (top1['no'], top1['t'], top1['h'], top1['out'], top1['strength']))
        lines.append("  次强：规则%d %s+%s→%s  %.2f"
                     % (top2['no'], top2['t'], top2['h'], top2['out'], top2['strength']))
        lines.append("三、按输出档位聚合（取大 max）")
        lines.append("  " + " ".join("%s=%.2f" % (lv, res['agg'][lv]) for lv in U_NAMES))
        lines.append("  （OFF关闭 L一档 M二档 H三档 VH四档）")
        if res['method'] == METHOD_MAX:
            lines.append("四、去模糊：最大隶属度法")
            lines.append("  取强度最大档位的峰位 → u = %.1f %%" % res['output'])
        else:
            lines.append("四、去模糊：重心法")
            lines.append("  输出模糊集面积重心 → u = %.1f %%" % res['output'])
        return "\n".join(lines)


# ---------------------------------------------------------------- 自测
if __name__ == '__main__':
    ctrl = FuzzyGreenhouse()
    for (t, h) in [(20, 40), (25, 65), (31, 86), (35, 88), (18, 30)]:
        r1 = ctrl.infer(t, h, METHOD_MAX)
        r2 = ctrl.infer(t, h, METHOD_CENTROID)
        print("T=%5.1f H=%5.1f | 最大隶属度法 u=%5.1f%% | 重心法 u=%5.1f%%" %
              (t, h, r1['output'], r2['output']))
