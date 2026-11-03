# HomeCenter · 家庭 AI 中枢

把 **Anki Vector** 当成家庭 AI 中枢的"身体"，让语音、家居控制、记忆全部跑在家里这台 Mac mini 上，数据不出门。

> 本仓库内容由 **DeepSeek 网页版会话**同步而来（[原会话](https://chat.deepseek.com/share/jlkyjnja9d5d5pzpw3)，2026-11-02），并已按本机实测状态校正。

---

## 30 秒看懂

```text
你说话 → Vector / 小爱音箱 → WirePod ─→ 中文 STT → OpenClaw ─→ Ollama（本机）
                                    ↑                          │
                                    └── 动作/语音 ← TTS ←──────┘
                                          └→ VectorClaw → Vector 执行
                                          └→ HomeBridge / ha-mcp → 米家 / HA
```

![架构图](./assets/architecture.png)

> 图渲染失败时直接看 Markdown 里的 Mermaid 源码：[`docs/家庭AI中枢方案.md`](./docs/家庭AI中枢方案.md) §2

---

## 关键结论（省你重读 7 万字）

1. **不需要 OSKR 授权**。普通量产版 Vector 刷 `escape-pod` 固件即可被 WirePod 本地接管，免订阅。
2. **Vector 2.0 支持社区固件**，刷完版本带 `ep` 后缀。
3. **WirePod 在 macOS 上只能用原生 `.dmg`**，Docker 没有真 host 网络，SDK 会连不上。
4. **Mac 不能当 Apple 家庭中枢**；但局域网内用 Siri 不需要中枢。
5. **本地模型矩阵**：9B 主力 + 4B 降级 + 3B 视觉 + 0.6B 嵌入，别指望一个全能模型。
6. **OpenClaw 接 Ollama 不要带 `/v1`**，否则工具调用不稳。

---

## 文档

| 文件 | 内容 |
|---|---|
| [`docs/家庭AI中枢方案.md`](./docs/家庭AI中枢方案.md) | 主方案：架构、组件、链路、结论修正、模型矩阵、风险 |
| [`docs/待办清单.md`](./docs/待办清单.md) | 可勾选待办 + **本机实测现状** + 采购决策待定项 |
| [`docs/网页版会话原文-2026-11-02.md`](./docs/网页版会话原文-2026-11-02.md) | 同步来源全文（90 条消息），作为事实底本 |

---

## 本机环境（实测）

| 项目 | 状态 | 版本/详情 |
|------|------|-----------|
| 主机 | ✅ | Mac mini M6 / 16GB / 256GB |
| macOS | ✅ | 27.0 (Mac18,5) |
|-   Node.js|✅|v26.13.0/npm 11.20.0|
| Ollama|✅|0.40.13|
| Python|✅|3.12.16/ pip 26.2.2|
| 磁盘 | ✅ | 133GB 可用（约 62% 已用）|
| Homebrew/ pnpm| ❌ | 未安装 |
| Vector | ❌ | 未购买 / 等待 |
| 小爱 OH2P| ❌ | 未购买 / 可选 |

---

## 现有模型库

| 模型 | ID | 大小 | 用途 |
|------|---|------|------|
| qwen3.5:9b-q4_K_M | qwen3.5:9b-q4_K_M | 6.6GB | **主力对话模型** |
| qwen3:0.6b | qwen3:0.6b | 522MB | 轻量级辅助（嵌入/简单推理） |
| rafw007/qwen35-claude-coder:9b | rafw007/... | 6.6GB | Claude 风格对话优化版 |

> **可选补全模型**：`qwen3.5:4b`(降级)、`llava-qwen:3b`(视觉)、`nomic-embed-text:1.1b`(嵌入)

---

## 下一步（不花钱、不等硬件）

```bash
# P0 · 环境补全（选装工具）
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"  # Homebrew
brew install pnpm                                                                          # Optional
ollama list                                                                                # 验证模型存在：qwen3.5:9b-q4_K_M
```

然后：
1. **装 OpenClaw**（This Mac Gateway）
2. **配置 Ollama 端点**：`http://localhost:11434`（**不要带 `/v1`**）
3. **跑通文字闭环**：OpenClaw → Ollama → 工具调用

详见 [`docs/待办清单.md`](./docs/待办清单.md) P0 段。
