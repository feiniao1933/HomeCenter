# 家庭 AI 中枢 × Vector 方案

> **同步来源**：DeepSeek 网页版会话 [chat.deepseek.com/share/jlkyjnja9d5d5pzpw3](https://chat.deepseek.com/share/jlkyjnja9d5d5pzpw3)（90 条消息，约 7 万字）
> **同步时间**：2026-11-02
> **原文全文**：[`网页版会话原文-2026-11-02.md`](./网页版会话原文-2026-11-02.md)
> **本文性质**：把会话里散落的结论、修正和待办**收敛成一份可执行的方案**。凡是会话中出现过自我修正的地方，都在第 4 节「结论修正」里显式标出，避免你按早期错误结论去采购。

---

## 1. 目标与范围

**一句话目标**：在家里跑一个**数据不出门、可离线**的 AI 中枢，用 **Anki Vector** 当它在物理世界的身体，用**小爱音箱**当固定语音入口，用 **HomeKit/Siri + 米家 + Home Assistant** 当手脚。

| 维度 | 设定 |
|---|---|
| 主机 | Mac mini M6 / 16GB 统一内存 / 256GB SSD（**已在役，就是当前这台**） |
| 身体 | Anki Vector 2.0 普通量产版（**尚未购买**） |
| 语音入口 | 小爱音箱 Pro OH2P 刷机（**尚未购买**，可选） |
| 预算敏感点 | Vector 是唯一的大额支出；OSKR **不是必需项** |
| 隐私底线 | 语音、对话、记忆默认走本地；云端只作为过渡或质量兜底 |

**明确不做**：不追求 Vector 自主导航/巡检（硬件天花板决定，见 §8.2）。

---

## 2. 系统架构

### 2.1 目标架构（Mac mini 本地版）

![架构图](../assets/architecture.png)

> 渲染源文件在 [`assets/architecture.mmd`](../assets/architecture.mmd)，改结构后重新出图即可。下面的 Mermaid 是同一张图的文本版，便于 diff。

```mermaid
flowchart LR
    U[你] -->|语音| V[Vector<br/>麦克风/摄像头/轮子/表情]
    U -->|语音| SP[小爱音箱 OH2P<br/>刷机后]
    U -->|手机聊天<br/>Telegram/微信| CH[Chat Channel]

    subgraph HOST[Mac mini M6 · 16GB]
        WP[WirePod<br/>原生 .dmg，禁用 Docker]
        STT[中文 STT<br/>SenseVoice / Whisper.cpp]
        TTS[中文 TTS<br/>Edge-TTS / GPT-SoVITS]
        OC[OpenClaw Gateway<br/>Agent 决策 · 工具调度 · 记忆]
        VC[VectorClaw MCP<br/>say/move/look/face]
        OL[(Ollama<br/>原生 /api/chat)]
        MEM[(本地记忆 / RAG)]
    end

    CH --> OC
    SP --> STT
    V <-->|WiFi 2.4G<br/>音频/传感器/动作| WP
    WP --> STT
    STT -->|复杂请求| OC
    STT -->|简单指令| WP
    OC --> VC
    VC -->|Vector SDK| WP
    OC --> OL
    OC <--> MEM
    OC --> TTS
    TTS --> WP
    WP -->|动作 / 中文语音| V

    OC -->|ha-mcp / MCP| HA[Home Assistant]
    HA --> XD[非米家设备]
    OC -->|homebridge-miot 本地模式| HB[HomeBridge]
    HB -->|HomeKit| HK[家庭 App / Siri]
    HB --> MJ[米家 Wi-Fi 设备<br/>IP + Token]
```

### 2.2 ASCII 速览（给不看图的时候）

```text
你 ──语音──▶ Vector / 小爱音箱 ──▶ WirePod ──▶ 中文 STT
你 ──手机聊天──▶ OpenClaw Gateway
                    ├─ 简单指令 ──▶ WirePod 意图引擎 ──▶ Vector
                    ├─ 复杂请求 ──▶ Ollama(本地) / 外部 API(过渡)
                    ├─ MCP ──▶ VectorClaw ──SDK──▶ WirePod ──▶ Vector
                    ├─ MCP ──▶ ha-mcp ──▶ Home Assistant ──▶ 非米家设备
                    └─ 回复文本 ──▶ 中文 TTS ──▶ WirePod ──▶ Vector 说话
```

### 2.3 组件职责

| 组件 | 角色 | 关键约束 |
|---|---|---|
| **Vector 2.0** | 物理身体：拾音、拍照、移动、表情 | 仅 2.4GHz WiFi；需刷 escape-pod 才能脱离官方云 |
| **WirePod** | 接管 Vector 云服务，本地桥接 | **macOS 必须原生 .dmg**；Docker 无 host 网络，mDNS 发现与 SDK 的 gRPC/TLS 长连接会失败 |
| **OpenClaw** | Agent 网关：渠道接入、模型路由、工具调度、记忆 | 需 Node ≥22；对硬件要求不高，常驻进程 |
| **VectorClaw** | 把 Vector 能力封装成 MCP 工具 | `pip install vectorclaw-mcp vectorclaw-setup`；需 Python 3.11+ |
| **Ollama** | 本地推理 | OpenClaw 必须用**原生 API `/api/chat`**，**不要带 `/v1`**，否则工具调用可靠性下降 |
| **HomeBridge + homebridge-miot** | 米家 → HomeKit 桥接 | 本地模式（IP+Token）可完全离线；小米云只在配置期用 |
| **Home Assistant + ha-mcp** | 非米家设备的能力池 | 前提是已有 HA 实例并接入设备 |
| **小爱音箱 OH2P + open-xiaoai-bridge** | 固定语音入口 | 仅支持 LX06 / OH2P 两款机型；主项目已停维护，bridge 分支活跃 |

---

## 3. 关键链路怎么走

### 3.1 一条语音指令的完整生命周期

1. Vector 检测唤醒词（本地）→ 采集音频
2. `vic-cloud` 补丁把原本发往 Anki 云的音频流**重定向**到局域网内的 WirePod
3. WirePod 调本地 STT 转文字
4. **分流**：简单指令（前进、拍照、预设动画）由 WirePod 意图引擎本地闭环；复杂请求进 OpenClaw
5. OpenClaw 决策：调本地 Ollama（或过渡期外部 API）→ 需要动手时调 VectorClaw 的 MCP 工具
6. VectorClaw → Vector SDK → WirePod → Vector 执行动作
7. 回复文本 → 中文 TTS → WirePod → Vector 播放

> 决策权在 WirePod 侧，**不在 Vector 板载芯片上**。Vector 只负责"听"和"做"，"想"全在主机。

### 3.2 中文语音：换两个件，不动架构

不需要新增架构层级，只替换 STT 和 TTS 两个模块：

| 环节 | 过渡首选 | 进阶 / 备选 | 取舍 |
|---|---|---|---|
| **STT** | SenseVoice-Small（本地、241MB） | Whisper.cpp / Qwen3-ASR-0.6B / Vosk | 本地 CER ≈7.8–10.1%，小爱原生约 2–3%（宣称 97–98%）；本地胜在**延迟恒定**且不出网 |
| **TTS** | Edge-TTS（免费、无需 Key） | 火山引擎豆包 / GPT-SoVITS 克隆 Vector 音色 / Piper | Edge-TTS 不是 Vector 原声；GPT-SoVITS 保留"人格感"但要多跑一个 Docker |

社区分支 `wire-pod-chinese` 已经把「中文 STT + Edge-TTS」打包好了，是 Vector 说中文的最短路径。

### 3.3 智能家居

- **米家本地化前提**：设备详情页 → 右上角 `…` → 打开「局域网通信」；否则不响应局域网 UDP（42000 / 5353）。
- **Wi-Fi 直连设备**（插座、空调伴侣）最稳，直接 IP + 32 位 Token。
- **网关子设备**（Zigbee/蓝牙 Mesh）依赖网关本地能力：小米中枢网关 / 多模网关 / Aqara M2·M3 可以；**小爱音箱自带的蓝牙 Mesh 网关是云依赖型，不能替代**。
- **Siri 控制**：局域网内可用，**不需要家庭中枢**；MacBook/Mac **不能**当中枢。要远程控制或离家自动化，才需要 HomePod / HomePod mini / Apple TV。
- **非米家设备**：先入 Home Assistant，再由 `ha-mcp` 暴露给 OpenClaw，架构上最统一。

---

## 4. 结论修正（重要，别按旧结论采购）

会话过程中有几次方向性翻转，这里按**最终有效结论**列出：

| # | 早期说法 | 最终结论 | 影响 |
|---|---|---|---|
| C1 | 必须买 **OSKR 授权**（$199.99 或 +$100 改造）才能本地接管 | **不需要**。`wire-prod-pod` 专为普通量产版设计，刷 escape-pod 固件即可，免 OSKR、免订阅 | 省 $100–200，也绕开海淘 OSKR 版的稀缺 |
| C2 | Vector 2.0 可能不支持社区固件 | **确认支持**。WirePod 官方 FAQ 明确 "Yes"；刷成功版本带 `ep` 后缀（如 `2.0.1.6076ep`） | 可直接买 2.0，不必追 1.0 |
| C3 | 中文 TTS 用火山引擎（音质最好） | 你要求开源免费 → **Edge-TTS 优先**，火山留作"质量优先"可选项 | 零成本、无需 AppID/Token |
| C4 | — | 会话里助手把你说的 **Mac mini M6** 写成了 **M4**；**以实机为准：Apple M6 / 16GB / macOS 27.0** | 模型选型仍按 16GB 内存预算，不按 M4 特定数据 |
| C5 | 早期"还没有 Mac mini，先用 MacBook 过渡" | Mac mini 已到位，**就是当前这台主机**；MacBook 过渡方案作废 | 直接进入本地 Ollama 阶段，不用再折腾 API 免费额度 |

**仍未定论、需要你拍板的**：

- **是否买 Vector 2.0**：官方 `anki.bot` $199.99 开箱 OSKR 版仍是"最省事"路径，但既然免 OSKR，**普通版 + escape-pod 更划算**；二手约 $160–250，国内闲鱼约 1299 元（需自行鉴别）。
- **是否买小爱音箱 OH2P**：约 329 元（促销 227–260），Type-C 免拆刷机。它是"现在就能用的语音入口"，Vector 反而是"有身体的加分项"。

---

## 5. 本地模型矩阵（16GB / 256GB 约束）

核心原则：**不要指望一个全能模型**，而是"主力 + 降级 + 专用"分工；Ollama 按需加载，不会同时常驻。

| 角色 | 模型 | 量化 | 权重 | 速度 | 说明 |
|---|---|---|---|---|---|
| **Agent 主力** | `qwen3.5:9b` | Q4_K_M | ~5.2 GB | ~12.5 t/s | 工具调用第一梯队（BFCL 61–64%），中英均衡 |
| **快速降级** | `qwen3.5:4b` | 4-bit | ~2.4 GB | ~147 t/s | 简单意图、内存吃紧时；function calling 实测 97.5%（40 案例） |
| **视觉（Vector 的眼睛）** | `qwen2.5-vl:3b`（MLX 4-bit） | 4-bit | ~3 GB | 取决于分辨率 | 拍照 → VLM 理解 → 交主力模型决策 |
| **记忆 / RAG** | `qwen3-embedding:0.6b` | Q8_0 | ~0.6 GB | ~100 emb/s | 家庭文档、设备手册、历史对话 |
| **编码（按需）** | `qwen2.5-coder:7b` | Q4 | ~4.7 GB | 可实时补全 | HumanEval 80–88%，优于所有通用 9B |
| **英文兜底** | `llama3.1:8b` | Q4_K_M | ~4.7 GB | ~21 t/s | 仅英文/降级用；工具调用 BFCL 仅 51%，**不要当主力** |

**不要碰的**：Llama 4（Scout 1090 亿参数）、GLM-4.7-Flash（30B MoE，Q4 约 18GB）、DeepSeek-Coder-V2 16B（16GB 上要降到 Q3，代码质量掉档）。

**两个容易踩的坑**：

1. **Ollama 不会自动更新模型**——标签在首次 pull 时锁定。想要新版本要手动 `ollama pull <tag>`，且只下载变更层。
2. **不要用 `/v1` 兼容端点接 OpenClaw**——工具调用会不稳，Agent 调度 Vector 时"不听话"。

> ⚠️ 上表中的模型标签（Qwen3.5 / Qwen2.5-VL 等）沿用会话记录。落地前请用 `ollama list` / `ollama pull` 实测标签是否存在——开源模型标签迭代很快，名称漂移是常态。

---

## 6. 分阶段路线

### 阶段 0 · 环境就绪（无新硬件，现在就能做）

- [ ] 装 **Xcode Command Line Tools**（当前 `python3` 不可用，这是硬阻塞）
- [ ] 装 **Homebrew**
- [ ] 装 **Python 3.11+**（VectorClaw 硬性要求）
- [ ] 装 **pnpm**（Node ≥22 已满足，v26 已装）
- [ ] `ollama pull qwen3.5:9b` + `qwen3.5:4b` + `qwen3-embedding:0.6b`
- [ ] 装 **OpenClaw**，模型端点指向本机 Ollama（**原生 API，不带 `/v1`**）
- [ ] 跑通"文字对话 + 工具调用"闭环（还不涉及 Vector）

### 阶段 1 · Vector 到手（硬件初始化）

- [ ] 确认初始固件在 **1.8**；过老先升级
- [ ] Chrome 蓝牙进恢复模式，刷 **escape-pod** 固件（`wire-prod-pod`，免 OSKR）
- [ ] 确认版本带 `ep` 后缀
- [ ] 配网 **2.4GHz**（Vector 不支持 5GHz）
- [ ] 原生 `.dmg` 启动 WirePod 并配对（**不要 Docker**）
- [ ] `vectorclaw-setup` 向导：SDK 配置、连通性检查、冒烟测试
- [ ] 冒烟：说话 / 移动 / 拍照 / 表情

### 阶段 2 · 中文语音闭环

- [ ] STT 接入（SenseVoice 或 Whisper.cpp）
- [ ] TTS 接入（Edge-TTS 起步）
- [ ] 端到端：中文说 → 转写 → OpenClaw → TTS → Vector 说中文
- [ ] 记录延迟基线（参考：Whisper ~0.63s、Piper ~0.47s、1.5B 模型 ~2.82s）

### 阶段 3 · 智能家居

- [ ] 米家设备开「局域网通信」
- [ ] `miiocli` 直连验证（最短链路，1 小时内可确认）
- [ ] HomeBridge + `homebridge-miot` 本地模式（IP + Token）
- [ ] 家庭 App 配对（51826 / mDNS 5353 冲突排查）
- [ ] Siri 局域网控制
- [ ] 需要时再接 HA + `ha-mcp` 覆盖非米家设备

### 阶段 4 · 固定语音入口（可选但强烈建议）

- [ ] 入手 **OH2P**（免拆机，Type-C 刷机）
- [ ] `open-xiaoai-bridge` 接入 OpenClaw
- [ ] 双通道：日常指令走小爱原生保稳定，深度对话走本地 ASR 保隐私
- [ ] 自定义唤醒词路由到不同 Agent（如"贾维斯"→ 主脑）

### 阶段 5 · 进阶（按需）

- [ ] GPT-SoVITS 克隆 Vector 音色
- [ ] `patrol` + `look→reason→act` 做"开环巡逻 + 主机侧 VLM"原型
- [ ] 隔离评估 **Anima**（米家本地控制 + Agent + 记忆的一体化运行时）
- [ ] OSKR（**仅**在需要 root shell / 改底层时才考虑）

---

## 7. 采购一览

| 物品 | 建议 | 价格参考 | 状态 |
|---|---|---|---|
| Vector 2.0 普通版 | 官方 `anki.bot` 海淘 / 国内二手（**必须验货**） | $199.99 起 / 二手 $160–250 / 闲鱼约 1299 元 | 未购 |
| 小爱音箱 OH2P | 京东/天猫促销 | 329 元（227–260 可入） | 未购 |
| HomePod mini | **仅**在需要远程/离家自动化时 | — | 暂不需要 |
| 转运 | 优先"包税 + 收电子产品"专线 | 运费另计 | 未定 |

**海淘注意**：官方不发中国大陆，需美国仓转运；带锂电池必须走电子产品专线并确认赔偿按**商品价值**而非运费；DE/OR 免税州仓可免美国消费税；个人包裹限值 1000 元，电器行邮税约 20%。

---

## 8. 风险与边界

### 8.1 技术与供应链风险

| 风险 | 说明 | 缓解 |
|---|---|---|
| **Docker 跑 WirePod** | macOS 无真 host 网络 → mDNS 发现失败、SDK 的 gRPC/TLS 连不上 | 只用原生 `.dmg` |
| **Vector SDK 控制被抢占** | 无 OSKR 时，机器人底层行为（唤醒词、低电回充）可能打断你的指令 | 接受偶发打断；OSKR 才根治 |
| **代理软件干扰局域网** | 本机跑着 Clash Verge，TUN/全局模式可能劫持 mDNS、UDP 42000/5353 | 给局域网网段加直连规则；调试时先切规则模式 |
| **256GB 存储** | 模型 + 录音 + 日志会累积 | 只常驻 1 个主力模型；定期清理 |
| **16GB 内存** | 主力 9B + 视觉 3B 同时加载会紧张 | 依赖 Ollama 按需加载；不要并行跑 14B |
| **open-xiaoai 停维护** | 主项目已停止更新，bridge 分支活跃 | 接受"能用但不保更新"；刷机前确认机型 |
| **二手 Vector 硬件** | 电池健康、麦克风状态不可控 | 优先全新；二手要验机 |

### 8.2 明确的能力边界

- **Vector 不是巡检机器人**：单目 + IMU + 轮速计的轻量 SLAM，摄像头画质帧率低，板载算力跑不动实时 CV；`patrol` 是**开环定时运动**，不是闭环导航。
- **可行替代思路**：把 Vector 当**移动感知端**，"走到某点 → 拍照 → 传回主机 → VLM 判断"，智能全部放主机。这一条是通的。
- **替代硬件**（如果哪天想要导航能力）：Reachy Mini（$299/$449，中国发货）、StackChan（699 元）、Petoi Bittle（$236）、Cubie（$199，无摄像头）。

---

## 9. 还有哪些没聊透（建议下一步）

1. **Vector 到底买不买、买哪版**——这决定阶段 1 是否启动。
2. **语音入口优先级**：先上 OH2P（立刻可用）还是等 Vector（体验更酷但周期长）。
3. **米家设备清单**：现有哪些型号？决定走 Wi-Fi 直连还是网关路线。
4. **记忆/RAG 的边界**：哪些家庭数据可以进向量库，隐私红线在哪。
5. **备份策略**：OpenClaw 配置、WirePod 配对信息、模型清单的版本化方式。

---

## 10. 参考项目

| 项目 | 用途 | 优先级 |
|---|---|---|
| `wire-pod` / `wire-prod-pod` | Vector 本地化基石 | ★★★ 直接用 |
| `vectorclaw-mcp` | Vector 能力 MCP 封装 | ★★★ 直接用 |
| `wire-pod-chinese` | 中文 STT/TTS 分支 | ★★★ 直接用 |
| `open-xiaoai-bridge` | 小爱音箱 → OpenClaw | ★★☆ 阶段 4 |
| `homebridge-miot` | 米家 → HomeKit 本地桥 | ★★★ 阶段 3 |
| `ha-mcp` | OpenClaw → Home Assistant | ★★☆ 非米家扩展 |
| `Anima` | 米家 + Agent + 记忆一体化运行时 | ★☆☆ 隔离评估 |
| `xiaozhi-esp32` | MCP 作为"Agent ↔ 设备"解耦范式 | ★☆☆ 架构参照 |
