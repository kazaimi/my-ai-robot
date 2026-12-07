# 14 天零成本全流程验证手册（Day 1–14）

> 目标：在正式采购硬件前，花 **¥0 元** 用现有电脑与手机完整验证软件架构、1:1 机械堆叠与打样成本。

## 1. 基础免费软件清单
* **Python 3.11 / 3.12**：[python.org](https://www.python.org/downloads/)（Windows 安装务必勾选 `Add python.exe to PATH`）
* **VS Code**：[code.visualstudio.com](https://code.visualstudio.com/)
* **3D CAD（二选一）**：SolidWorks 或免费网页端参数化 CAD [Onshape](https://www.onshape.com/)
* **PCB 设计**：免费网页端 [立创 EDA 专业版](https://lceda.cn/)

## 2. Day 1–3：跑通零成本 V0 原型
```bash
pip install -r requirements.txt
python src/robot_v0.py
```
* 电脑打开 `http://127.0.0.1:8000`
* 手机连同一 Wi-Fi 打开 `http://<电脑局域网IP>:8000`（Windows 终端执行 `ipconfig` 查看 IPv4 地址）
* 验收：画面流畅、人脸追踪虚拟舵机角度平滑变化、手机按键可切手动控制云台、对话框可连通自有大模型 API。

## 3. Day 4–10：免费下载 1:1 电子件 3D STEP 模型做结构堆叠
前往 [GrabCAD Library](https://grabcad.com/library) 搜索下载 `.STEP` 模型导入 SolidWorks / Onshape：
* `Raspberry Pi 5 STEP` & `Raspberry Pi 5 Active Cooler`
* `Raspberry Pi Camera Module 3 STEP`
* `Feetech STS3215 STEP`
* `1.54 inch IPS ST7789 STEP`

结构预演检查项：
* 外观包络尽量控制在 `110mm × 110mm × 130mm` 以内；
* 云台摇头 ±60°、抬头 ±30° 全行程无干涉、不拉扯摄像头排线；
* 外壳壁厚 ≥ 2.0mm，3D 打印装配配合间隙预留 0.25mm，预留 M2/M3 螺丝与热熔螺母拆装空间。

## 4. Day 11–14：嘉立创免费 DFM 体检与成本核对
* 导出外壳 `.STL` / `.STEP`，上传至 [嘉立创 3D 打印](https://www.jlc-3dp.cn/) / [嘉立创 CNC](https://www.jlc-cnc.com/) 仅做免费可制造性检查与实时报价（不下单）。
* **Go / No-Go 四盏绿灯**：
  - [ ] 手机浏览器流畅监控 + 自研 AI 助手跑通
  - [ ] 1:1 电子件 3D 堆叠无干涉
  - [ ] 嘉立创 DFM 体检通过且总预算可控
  - [ ] 跑完 14 天依然有强烈动手热情 → 启动 V1 硬件下单！
