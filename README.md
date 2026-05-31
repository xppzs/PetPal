# PetPal - AI 桌面宠物 Agent 系统

一个具有动物外形和人类性格的桌面宠物系统。宠物可以与你交互、彼此对话，并拥有长期记忆。

## 特色功能

- 🐱 **多种宠物选择** - 猫、狗等不同动物，每种都有独特性格
- 🧠 **AI 驱动对话** - 基于千问大模型的性格化对话
- 💭 **长期记忆** - 宠物会记住你们的对话和重要信息
- 🐾 **宠物社交** - 宠物之间可以自发对话，发展关系
- 🎭 **情绪系统** - 5维情绪模型，宠物情感丰富
- 🎨 **精美动画** - CSS 动画驱动的流畅宠物动画

## 技术栈

### 前端
- Electron 33+
- React 19 + TypeScript 5.7
- Vite 6
- Zustand (状态管理)
- CSS Animations

### 后端
- Python 3.10+
- FastAPI
- SQLite (结构化存储)
- DashScope Qwen API (阿里云千问)

## 快速开始

### 环境要求

- Node.js 18+
- Python 3.10+
- 阿里云 DashScope API Key ([获取地址](https://dashscope.console.aliyun.com/))

### 安装步骤

1. **克隆项目**
```bash
git clone <repository-url>
cd desktop-agent
```

2. **安装前端依赖**
```bash
npm install
```

3. **安装后端依赖**
```bash
cd backend
pip install -r requirements.txt
```

4. **配置 API Key**

创建 `.env` 文件：
```env
DASHSCOPE_API_KEY=your_api_key_here
DASHSCOPE_MODEL=qwen-max
```

5. **启动开发环境**
```bash
npm run dev
```

这会同时启动 Electron 前端和 Python 后端。

### 运行测试

```bash
# 后端 API 测试
npm run test:backend

# 或者单独运行
cd backend
python test_memory_api.py
```

### 构建生产版本

```bash
# Windows
npm run build:win

# macOS
npm run build:mac

# Linux
npm run build:linux
```

构建产物在 `dist/` 目录。

## 项目结构

```
desktop-agent/
├── electron/              # Electron 主进程
│   ├── main.ts           # 入口文件
│   ├── preload.ts        # 预加载脚本
│   └── ...
├── src/                   # React 渲染进程
│   ├── components/
│   │   ├── desktop/      # 桌面宠物渲染
│   │   ├── chat/         # 聊天界面
│   │   ├── settings/     # 设置面板
│   │   └── pet-mgmt/     # 宠物管理
│   ├── stores/           # Zustand 状态管理
│   └── types/            # TypeScript 类型定义
├── backend/               # Python 后端
│   ├── main.py           # FastAPI 服务
│   ├── agents/           # AI Agent 系统
│   ├── memory/           # 记忆系统
│   ├── llm/              # LLM 客户端
│   └── models/           # 数据模型
└── assets/               # 静态资源
```

## 核心功能说明

### 宠物性格系统

每个宠物基于大五人格模型：
- **开放性 (Openness)** - 好奇心、创造力
- **尽责性 (Conscientiousness)** - 自律、有序
- **外向性 (Extraversion)** - 社交、活力
- **宜人性 (Agreeableness)** - 合作、同情
- **神经质 (Neuroticism)** - 情绪稳定性

### 情绪系统

5维情绪模型：
- **Valence** - 愉悦度 (-1 到 +1)
- **Arousal** - 唤醒度 (0 到 1)
- **Dominance** - 支配度 (0 到 1)
- **Trust** - 信任度 (0 到 1)
- **Energy** - 精力值 (0 到 1)

### 记忆系统

- **情节记忆** - 对话片段总结
- **原子事实** - 关于用户的客观信息
- **用户画像** - 综合用户偏好和习惯
- **关系记忆** - 宠物间的互动历史
- **前瞻预测** - 对未来的预测

## 开发计划

### Phase 1 (当前) - MVP
- ✅ 项目脚手架
- ✅ 后端核心 + 性格引擎 + 情绪系统
- ✅ 前端核心 + 宠物管理 + 记忆UI
- ⏳ 集成测试 + 打包

### Phase 2 - 多宠物 + 社交
- 多宠物渲染
- 宠物间对话编排
- 关系动态系统

### Phase 3 - 高级记忆
- 向量存储 + 混合检索
- 原子事实自动提取
- 用户画像增量更新

### Phase 4 - 完善
- TTS/STT 语音支持
- 完整动画系统
- 性格进化机制

## 许可证

MIT License

## Ambient Expression Overlays

The existing line-dog GIFs remain each pet's primary visual identity. PetPal
adds small, pointer-transparent CSS/SVG accents for five moods: excited sparkles,
sleepy `Zzz`, an anxious sweat drop, a compact angry mark, and a bored ellipsis.
The accents stay subtle, disappear during direct manipulation and pet-to-pet
interactions, and stop animating when the operating system requests reduced
motion.

## Privacy-Safe Active Window Visits

While resting, each line dog may occasionally visit the bottom edge of the
current external window before returning to the normal screen perimeter. This
ambient behavior is intentionally low-frequency and Windows-only.

PetPal reads only the active window rectangle:

```text
{ x, y, width, height }
```

PetPal does not read, transmit, log, or persist window titles, process names,
document names, URLs, page text, or window history. The foreground PID is used
inside the Electron main process only to ignore PetPal's own window and never
crosses the renderer IPC boundary.

## Persistent Pet Growth

PetPal keeps a local SQLite growth profile for each line dog. Growth is visible
only from the on-demand Settings panel, so the desktop remains uncluttered.

| Interaction | XP |
| --- | ---: |
| Pet click | 1 |
| Chat message | 3 |
| Feed | 5 |
| Play | 6 |

The current profile is available from:

```text
GET /api/agents/growth/{pet_id}
```

## 致谢

- 参考 [EverOS](https://github.com/evermind-ai/EverOS) 的记忆架构
- 参考 [OpenHer](https://github.com/nousresearch/openher) 的桌面伴侣设计
- 使用 [阿里云 DashScope](https://dashscope.console.aliyun.com/) 的千问大模型
