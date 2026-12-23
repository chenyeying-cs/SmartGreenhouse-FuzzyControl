# Smart Greenhouse Fuzzy Control

基于 Mamdani 模糊推理的温室小气候控制器：以棚内温度、湿度为输入，输出通风开度，
驱动一个一阶温室模型完成闭环调节，并用 PySide6 提供实时可视化桌面界面。

![界面预览](screenshots/01_initial.png)

## 特性

- **双输入单输出的模糊推理**：温度、湿度各 3 个模糊子集，9 条规则，min 求强度、max 聚合
- **两种去模糊方法**：重心法（默认，输出连续）与最大隶属度法（阶梯输出），界面可实时切换对照
- **闭环仿真**：一阶温湿度模型同时受太阳辐射与通风换热影响，控制量反过来改变被控量
- **过程透明**：界面同步展示隶属度、每条规则的触发强度、聚合结果与去模糊结论
- **零图片依赖**：温室场景（天窗、风扇、温度立柱）与三曲线图均由 `QPainter` 绘制
- **数据可复核**：逐秒采样可导出 CSV，用于离线分析或回归对比

## 技术栈

| 层 | 实现 |
|---|---|
| 界面 | Qt Designer（`greenhouse.ui`）+ `pyside6-uic` 生成 `Ui_MainWindow` |
| 绘图 | `QPainter` 自绘场景与曲线，无外部图片资源 |
| 算法 | 纯 Python 标准库，无 numpy 依赖 |
| 运行环境 | Python 3.9+，PySide6 6.5+ |

## 控制策略

**输入 / 输出**

| 变量 | 论域 | 模糊子集 |
|---|---|---|
| 棚内温度 T | [10, 40] ℃ | LT 凉 / MT 适宜 / HT 热 |
| 棚内湿度 H | [20, 95] % | LD 干燥 / MD 适中 / HD 潮湿 |
| 通风开度 u | [0, 100] % | OFF / L / M / H / VH |

**规则表**（3 × 3 = 9 条，方向单调：越热越湿，开度越大）

| T ＼ H | LD | MD | HD |
|---|---|---|---|
| LT | OFF | OFF | L |
| MT | L | M | H |
| HT | M | H | VH |

推理流程：隶属度计算 → 每条规则取 `min(μT, μH)` 作为触发强度 → 同一输出档位取 `max` 聚合 →
重心法（0.5 % 步长离散积分）或最大隶属度法（并列时取峰位均值，避免输出在分段点跳变）去模糊。

**被控对象**：`dt = 1 s` 的一阶模型，`f = u / 100`

```
dT/dt = 0.050·SUN·(1 − 0.5f) + 0.020·f·(T_out − T)
dH/dt = 0.060·(1 − 0.6f) + 0.004·f·(H_out − H)
```

外界默认 22 ℃ / 45 %。太阳辐射升温与换气换热、作物蒸腾增湿与换气排湿相互牵制，
所以开度不是单调下降，而是收敛到温湿度折中的工作点。

## 快速开始

```bash
pip install -r requirements.txt
python main.py
```

无界面自检（验证当前环境可独立启动并完成一次闭环）：

```bash
python main.py --selftest
```

## 运行表现

从 31 ℃ / 86 % 的闷热高湿工况启动自动调节，240 s 内收敛：

| 指标 | 数值 |
|---|---|
| 稳态温度 / 湿度 / 开度 | 24.93 ℃ / 73.04 % / 60.1 % |
| 温度进入 ±0.5 ℃ 的时间 | 114 s |
| 湿度进入 ±0.5 % 的时间 | 214 s |
| 温度累计下降 | 6.07 ℃ |
| 超调 | 无 |

过程曲线见 `screenshots/05_auto_mid.png`、`screenshots/06_auto_settled.png`，
逐秒数据见 `data/auto_run_demo.csv`。

## 目录结构

```
.
├── main.py                 入口：界面装配、信号槽、闭环定时器、CSV 导出
├── fuzzy_engine.py         模糊核心：隶属度、规则、推理、两种去模糊
├── greenhouse_sim.py       被控对象：温湿度一阶模型
├── widgets.py              自绘控件：温室场景、实时曲线
├── greenhouse.ui           Qt Designer 界面源文件
├── greenhouse_ui.py        pyside6-uic 生成
├── assets/icon.png         程序图标
├── data/auto_run_demo.csv  240 s 逐秒采样
├── screenshots/            运行截图
└── tools/                  图标生成、批量截图与指标采集
```

修改 `greenhouse.ui` 后需重新生成界面代码：

```bash
pyside6-uic greenhouse.ui -o greenhouse_ui.py
```

## 可扩展方向

- 规则表从 3×3 扩到 5×5，细化分档
- 引入偏差与偏差变化率，做成模糊 PD 控制器
- 接入真实传感器数据（MQTT / Modbus）替换仿真模型

## License

MIT
