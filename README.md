# My AI Robot

> 基于树莓派 5（Raspberry Pi 5）完全自研的 **AI 视觉与移动陪伴机器人**（无第三方封闭平台依赖）。  
> **演进路线**：`V0 电脑零成本软件仿真验证` → `V1 桌面 2 自由度 AI 视觉小机器人` → `V2 模块化移动底盘（家庭监控 + 宠物陪玩）`。

---

## 系统架构

```mermaid
flowchart TB
    subgraph V1["V1: 桌面 AI 视觉小机器人（头部核心）"]
        PI["树莓派 5 (4GB)\n• 自研 Python AI 助手 (直连大模型 API + 本地记忆)\n• 实时视觉追踪 (OpenCV / YOLO)\n• 手机远程监控与遥控面板"]
        CAM["广角摄像头 (120°)"] --> PI
        MIC["麦克风 + 喇叭"] <--> PI
        PI --> LCD["1.54寸 IPS 动态表情屏"]
        PI -->|"串口总线"| SERVO["2 自由度静音总线舵机云台\n(飞特 STS3215: 摇头 + 抬头)"]
    end

    subgraph V2["V2: 模块化移动底盘（家庭监控 + 宠物陪玩）"]
        MCU["下位机: Raspberry Pi Pico\n• 编码器闭环 PID\n• 底部 ToF 防跌落\n• 电池电压监控"]
        BAT["3S 锂电池 + BMS + DC-DC 稳压"]
        MOTOR["低重心防拍翻底盘\n• 迷宫式防毛发缠绕密封\n• FEA 跌落冲击校核外壳"]
        MCU --> MOTOR
        BAT --> PI
        BAT --> SERVO
        BAT --> MCU
    end

    PI <-->|"USB/UART 串口"| MCU
```

---

## 仓库目录结构

```text
my-ai-robot/
├── README.md                 # 项目总览与快速上手
├── requirements.txt          # Python 依赖清单
├── .env.example              # 大模型 API 环境变量模板（勿提交真实 Key）
├── src/
│   └── robot_v0.py           # V0 零成本原型（摄像头人脸追踪 + 虚拟云台 + 手机远程监控 & AI 对话）
├── docs/
│   ├── roadmap.md            # 6 个月详细研发路线与 V1/V2 硬件 BOM 清单
│   └── zero_cost_guide.md    # 14 天零成本全流程验证手册（软件 + 1:1 STEP 堆叠 + 嘉立创 DFM）
├── cad/                      # 1:1 电子件 STEP 模型、SolidWorks/Onshape 结构文件与 FEA 报告
└── hardware/                 # 立创 EDA 原理图、PCB、BOM 与打样记录
```

---

## 快速上手：零成本跑通 V0 原型（无需任何硬件）

直接在普通 Windows / macOS / Linux 电脑上用内置摄像头和手机浏览器体验完整链路：

```bash
# 1. 克隆仓库
git clone https://github.com/kazaimi/my-ai-robot.git
cd my-ai-robot

# 2. 安装最小依赖
pip install -r requirements.txt

# 3. （可选）配置你自己的大模型 API Key；不配也能直接运行离线模拟模式
cp .env.example .env

# 4. 启动 V0 机器人大脑
python src/robot_v0.py
```

启动后：
* 电脑浏览器打开 `http://127.0.0.1:8000`；
* **手机连接同一 Wi-Fi**，浏览器打开 `http://<你的电脑局域网IP>:8000`，即可实时查看摄像头追踪画面、遥控虚拟双轴云台、向你的自研 AI 助手提问（支持让 AI 看一眼当前画面回答）。

---

## 文档导航

* [6 个月完整研发路线与硬件 BOM 清单](docs/roadmap.md)
* [14 天零成本全流程验证手册](docs/zero_cost_guide.md)
