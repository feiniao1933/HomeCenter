# HomeCenter · 家庭 AI 中枢 MVP 实施方案

## 📋 需求总览

| 维度 | 决策值 |
|------|--------|
| 项目定位 | 本地 AI 中枢（语音→AI 家居控制），模块化/热插拔架构 |
| 当前硬件 | Mac mini M6 (16GB / 256GB)、Ollama 0.40.13、qwen3.5:9b + qwen3:0.6b |
| 语音入口 | OH2P（~330 元）+自定义唤醒词，**语音对话延后** |
| 家居设备 | 米家台灯 + 小米电视（WiFi 直连），后续可扩展 |
| 工具链 | python-miio（米家）+自研 tool registry |
| 模块设计 | C.函数式组合模式、热插拔、高内聚低耦合 |
| 模型策略 | 按需补全，不预拉退化/视觉/嵌入模型 |
| 安全策略 | demo 期间不加密，会话仅本地存储 |
| 部署形式 | C：原生 Python/Node + 远程 API |

---

## 🏗️ 项目架构（调整版）

```
┌─────────────┐     ┌─────────────────┐
│   OH2P      │→    │ 自研 tool       │
│  (延后)     │     │  registry       │←→ python-miio
└─────────────┘     └────────┬────────┘
                             ↓
                   ┌─────────────────┐
                   │   qwen3.5:9b    │
                   │   + 工具调度     │
                   └────────┬────────┘
                            ↓
                   ┌─────────────────┐
                   │  HomeKit/米家    │
                   │  设备控制层      │
                   └─────────────────┘
```

---

## 📦 MVP 实施计划（1-2 周）

### Week 1 · 环境补全 +家居控制（P1）

#### Day 1-2：本地模型矩阵（按需策略）
```bash
# 已有
ollama list | grep "qwen3.5:9b"  # ✅ 主力模型

# 待用（不预拉，到用时再 pull）
ollama pull qwen3.5:4b   # 复杂度降级
ollama pull llava-qwen:3b  # 视觉支持
ollama pull nomic-embed-text:1.1b  # RAG 嵌入
```

#### Day 3-4：家居设备接入（核心 P1）
```bash
# 安装依赖
pip install python-miio miio
pip install homekit-accessory
pip install httpx

# 米家设备（台灯）初始化
miiocli light --ip localhost discover  # 发现设备
miiocli light --ip <IP> on  # 开灯
miiocli light --ip <IP> brightness 50  # 调亮度

# 小米电视
pip install xiaomi-miot
# 或 ADB 控制（如果支持）
```

#### Day 5-7：tool registry 自研框架
- 设计统一 API 接口规范
- 实现工具加载器（工厂模式）
- 注册米家/电视调用函数
- 测试链路：命令→Agent→设备动作

#### Day 8-14（可选，可延后到语音模块）：简单任务调度
- 实现基础 Task Scheduler
- 支持：`set_schedule(command, trigger)`
- 例：`set_schedule("turn_on_lamp", "everyday 20:00")`

### Week 2 · OH2P 配置 +简单语音测试（可选 P2）

如果决定先不碰语音，可直接跳过此阶段：
1. 购买 OH2P，Type-C刷机（329 元）
2. 配 OpenClaw + SenseVoice/Edge-TTS
3. 验证基础闭环（延后到语音模块）

---

## 📋 采购清单

| 物品 | 预算 | 目的 |
|------|------|------|
| OH2P音箱 | ~330 元 | 待语音模块启动后再购入，当前暂缓 |
| python-miio | 免费 | 米家设备控制 |
| HomeKit SDK | 免费/已集成 | 对接 Apple生态（如需） |

**当前硬件预算：0 元**（仅用现有 Mac mini+Ollama）

---

## 🔍 实现细节规范

### python-miio 使用要点（米家设备）
```python
from miio import AirFresh
from miio.discover import Discover

# 发现设备
devices = Discover(multicast=True).start()

# 台灯示例
lamp = Discover(multicast=True).start()["台灯"]
lamp.set_power_on(True)

# 电视（需确认品牌）
# Xiaomi 电视可能需 ADB 或 xiaomi-miot
```

### 自研 tool registry 规范
- 使用 `@tool` 装饰器标记各功能模块
- 定义统一的 `ToolConfig` 接口（描述、参数、权限等）
- 支持加载器热插拔（新增模块只需实现规范即可注册）

### Agent 任务调度层（简化版）
```python
class TaskScheduler:
    # 基础调度器
    def register(self, name, func, trigger):
        """注册任务"""
        pass
```

---

## ✅ MVP 验收标准

按以下条目逐一验收：

- [ ] **本地环境就绪**：Mac mini+Ollama+Node+Python 全正常
- [ ] **台灯可控**：语音指令或命令行能开关、调亮度
- [ ] **电视可控**：语音/命令行能开关、调声道/音量
- [ ] **tool registry 注册成功**：所有设备动作可通过统一接口调用
- [ ] **Agent 简单推理**：能解析"打开台灯"、"关灯"等简单指令并执行
- [ ] **任务调度器**：支持基本定时任务（如"晚上 7 点开灯"）

**完成以上 6 项即视为 MVP 成功**。语音对话模块延后，暂不加入验收清单。

---

## 🔒 安全与合规配置

### Demo 期间
- API/密钥：明文存储或 Keychain
- 会话数据：仅本地保存，可定期清理
- 网络访问：代理规则需配置局域网直连（如 Clash Verge）

### 公网部署前（P3 阶段）
- 增加 Keychain 加密存储密钥
- 添加会话过期/自动清理机制
- 限制远程 API 调用权限（仅本地可调用）

---

## 🎯 后续扩展路线图

| 阶段 | 目标 | 预计时间 |
|------|------|---------|
| **P1（当前）** | 家居控制闭环 + 简单任务调度 | Week 1-2 |
| **P2** | OH2P 语音闭环 | Week 3+（可选） |
| **P3** | HomeKit 生态整合 | 硬件到位后 |
| **进阶** | GPT-SoVITS 音色克隆 +巡逻原型 | 按需启动 |

---

## 🚀 立即行动清单

按顺序执行：

1. 检查已有环境（Mac+Ollama+Node+Python）— ✅已就绪
2. 安装 python-miio，发现并控制台灯 — ⏳今日任务
3. 确认电视型号，选择合适控制方案 — ⏳今日任务
4. 搭建简单 tool registry 框架 — ⏳Day 3-5
5. 测试：语音/CLI→Agent→设备动作 — ⏳Day 7

---

## 📊 项目进度基线

| 里程碑 | 时间 | 状态 |
|--------|------|------|
| Mac mini+Ollama 环境就绪 | T-30 天 | ✅已就绪 |
| 米家台灯控制测试 | T+0～T+2 天 | ⏳进行中 |
| 小米电视控制 | T+2～T+4 天 | ⏳规划中 |
| Tool registry 框架 | T+5～T+7 天 | ⏳待开始 |
| MVP 验收检查 | T+14 天 | ⏳预期完成 |

---

## 📞 支持资源

- python-miio：https://pypi.org/project/python-miio/
- Ollama：https://ollama.ai/
- HomeKit 开发：https://github.com/synthetixio/homebridge-config-ui-x

---

*文档生成时间：2026-11-04 | 状态：P0+P1 进行中*
