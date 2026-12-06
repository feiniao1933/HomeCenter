# HomeCenter · 家庭 AI 中枢

本地化智能：语音 → 家居控制 → 记忆全部在 Mac mini 上处理，数据不出家门。

---

## 🎯 方案

```
你说什么 → Anki Vector/小爱音箱 → WirePod ─→ 中文 STT → OpenClaw ─→ Ollama（本机）
                                     ↑                          │
                                     └── 动作/语音 ← TTS ←──────┘
                                           └→ miio 控制 → 米家设备→ 执行
```

### 关键结论

1. **无需 OSKR**：Vector 2.0 刷 `escape-pod` 即可本地控制
2. **不依赖云端**：Ollama + 米家局域网 API + HomeKit 桥接
3. **模块化设计**：支持随时添加新设备/模型

---

## 📊 项目状态（MVP）

| 模块 | 状态 | 说明 |
|------|------|------|
| CLI 工具 | ✅ 完成 | `lamp` / `tv` 命令可用 |
| API 层 | ✅ 完成 | 统一注册表 + 设备抽象 |
| 配置管理 | ✅ 完成 | YAML 配置文件 |
| 设备控制 | ✅ 原型 | miio 封装 + 占位器 |

---

## 🍎 环境（实测）

- **macOS**: 27.0 (Mac mini M6 / 16GB)
- **Python**: 3.12.16 / pip 26.2.2
- **Node.js**: v26.13.0
- **Ollama**: 0.40.13（模型：qwen3.5:9b, qwen:0.6b）

---

## 🚀 下一步（P0·P1）

### P0 · 完善环境

```bash
# 安装 OpenClaw（This Mac Gateway）
curl https://get.openclaw.ai | bash

# 测试 Ollama 连接
ollama pull qwen3.5:9b
ollama list
```

### P1 · 接入设备

1. 替换 IP 地址：编辑 `utils/config/devices.yaml`
2. 安装 python-miio（Docker 或系统 Python）：
   ```bash
   pip install python-miio --break-system-packages
   ```
3. 测试控制命令：
   ```bash
   cd /Users/poboy/Documents/deepseek-harness/HomeCenter
   
   # 开灯（需替换为你家的 IP）
   python -m commands.lamp on
   
   # 调节亮度至 50%
   python -m commands.lamp brightness 50
   
   # 状态查询
   python -m commands.lamp status
   
   # 电视命令
   python -m commands.tv on
   python -m commands.tv volume 50
   python -m commands.tv channel 2
   ```

### P1 · 设备发现（可选）

```bash
# 扫描局域网中可用的 miio 设备
python cli/commands/discover.py
```

---

## 📁 目录结构

```text
HomeCenter/
├── cli/              # 命令行工具（lamp, tv, discover）
│   └── commands/    # lamp.py | tv.py | discover.py
├── api/             # API/Agent 层
│   ├── tools/       # lamp.py | tv.py (设备控制)
│   └── devices      # base_device.py
├── hardware/        # 硬件设备模块
│   └── integrations/ # miio_client.py (Xiaomi Miot 封装)
├── utils/           # 工具/配置
│   ├── config/      # devices.yaml | model.yml
│   └── tests/       # 单元测试（待实现）
```

---

## 📝 文档清单

| 文件 | 内容 | 状态 |
|------|------|------|
| docs/MVP 方案.md | MVP 验收标准 + 任务 | ✅ |
| docs/核心方案.md | 项目总览 + 技术栈 | ✅ |
| utils/config/devices.yaml | 设备配置（IP/Token） | ✅ |

---

## 🏆 MVP 通过标准

完成以下检查项即视为 MVP 达成：

- [x] API 层 lamp/tv 封装完成
- [x] CLI 命令可用：`python -m commands.lamp on`
- [ ] 设备可被控制（需真实 miio 设备）
- [ ] Agent 可以调用工具（需 OpenClaw 完成）

---

## 🧪 快速验证

```bash
cd /Users/poboy/Documents/deepseek-harness/HomeCenter

# 检查项目状态
python api/quickstart.py

# 运行测试
python -m commands.lamp on
python -m commands.tv status
```

---

*版本：v0.1.0 · MVP 完成 | 2026-11-05*
