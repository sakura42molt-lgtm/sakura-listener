# Sakura Listener - Product Roadmap 🗺️

**Vision:** 真正的语音对话助手 — 持续监听、理解上下文、并行执行、动态调整

**Created:** 2026-02-23  
**Status:** MVP完成 → 向智能化演进

---

## 当前状态（v0.1 - MVP）

### 已实现
- ✅ 持续语音监听（Web Speech API）
- ✅ 唤醒词检测（简单substring匹配）
- ✅ 命令录制（2秒静音触发）
- ✅ OpenClaw集成（POST endpoint）
- ✅ 每日旋转token认证
- ✅ Modal部署

### 主要局限
- ❌ **无上下文记忆：** 每次命令独立，不知道之前说了什么
- ❌ **固定超时：** 2秒静音就结束，无法判断是否真的说完
- ❌ **串行执行：** 发送命令后停止监听，无法边工作边听
- ❌ **无智能判断：** 不知道何时是"可以开始工作的节点"
- ❌ **浏览器内置STT：** 准确度一般，无法自定义模型

---

## Phase 1: 智能上下文理解 🧠

**目标：** 从"一问一答"到"持续对话"

### P0 - 上下文窗口
**Impact:** ⭐⭐⭐⭐⭐  
**Complexity:** Medium

**实现：**
- [ ] 保留最近N句对话（滑动窗口）
- [ ] 每次指令发送时附带context
- [ ] LocalStorage持久化对话历史
- [ ] UI显示conversation history

**技术方案：**
```javascript
class ConversationContext {
    constructor(maxTurns = 10) {
        this.history = [];  // [{speaker: 'user'|'agent', text: '', timestamp: ''}]
    }
    
    addUserUtterance(text) {
        this.history.push({speaker: 'user', text, timestamp: Date.now()});
        this.trim();
    }
    
    getContext() {
        return this.history.map(h => `${h.speaker}: ${h.text}`).join('\n');
    }
}
```

**OpenClaw集成：**
```json
{
  "command": "turn on the lights",
  "context": "user: hey sakura\nuser: I'm going to bed\nuser: turn on the lights",
  "timestamp": "..."
}
```

---

### P0 - LLM判断完整性
**Impact:** ⭐⭐⭐⭐⭐  
**Complexity:** High

**问题：** 如何知道用户说完了？

**当前方案（差）：**
- 固定2秒静音 = 说完

**智能方案（好）：**
- 实时转录 → 发给LLM判断
- LLM返回：`{complete: true/false, action: 'execute'|'wait'|'clarify'}`

**实现：**
```javascript
async function isCommandComplete(transcript, context) {
    const response = await fetch('/api/analyze', {
        method: 'POST',
        body: JSON.stringify({
            transcript: transcript,
            context: context,
            task: 'judge_completeness'
        })
    });
    
    const result = await response.json();
    // {complete: true, intent: 'turn_on_lights', confidence: 0.95}
    return result;
}
```

**判断逻辑示例：**
```
用户: "hey sakura" → complete: false, wait
用户: "hey sakura turn on" → complete: false, wait
用户: "hey sakura turn on the lights" → complete: true, execute
用户: "hey sakura I need you to..." → complete: false, wait
用户: "hey sakura can you help me with... um..." → complete: false, wait
```

**OpenClaw后端：**
需要一个`/api/analyze`端点：
- 输入：partial transcript + context
- 输出：是否完整 + 意图识别
- 模型：可以用小模型（fast，如Qwen-2.5-3B）

---

### P1 - 更好的语音识别（Whisper）
**Impact:** ⭐⭐⭐⭐  
**Complexity:** Medium

**问题：** Web Speech API准确度一般，尤其中文/混合语言

**方案：**
- **选项A（推荐）：** Streaming Whisper via WebSocket
  - 前端录音 → WebSocket → Whisper服务 → 实时返回文本
  - 准确度高，支持多语言
  - 需要后端服务（可部署在Modal）

- **选项B：** Deepgram/AssemblyAI API
  - 商业API，准确度极高
  - 成本：$0.0043/分钟（Deepgram）
  - 无需自建服务

**技术架构（选项A）：**
```
Browser                  Modal (Whisper Service)         OpenClaw
   |                              |                          |
   |---(1) 录音chunk via WS)---->|                          |
   |                              |                          |
   |<--(2) 实时文本)-------------|                          |
   |                              |                          |
   |---(3) 完整指令+context)----------------------------->|
   |                              |                          |
   |<--(4) 执行结果)--------------------------------------|
```

**实现优先级：**
1. 先用Web Speech API（已完成）
2. 后端准备好后切换Whisper

---

## Phase 2: 并行执行 + 动态任务调整 🚀

**目标：** 边工作边听，可随时修改任务

### P0 - Sub-agent Spawning
**Impact:** ⭐⭐⭐⭐⭐  
**Complexity:** High

**核心概念：**
```
Main Agent (监听) → 检测到完整指令 → Spawn Sub-agent (执行)
     ↓                                           ↓
继续监听新指令                              后台工作中
     ↓                                           ↓
检测到修改指令 → 通知Sub-agent调整任务
```

**实现：**
```javascript
class TaskOrchestrator {
    constructor() {
        this.activeTasks = new Map();  // taskId -> {agent, status, context}
    }
    
    async spawnTask(command, context) {
        const taskId = generateId();
        
        // Spawn sub-agent via OpenClaw sessions_spawn
        const response = await fetch('/api/spawn-agent', {
            method: 'POST',
            body: JSON.stringify({
                task: command,
                context: context,
                mode: 'session',  // Persistent session
                cleanup: 'keep'
            })
        });
        
        const {sessionKey} = await response.json();
        
        this.activeTasks.set(taskId, {
            sessionKey: sessionKey,
            command: command,
            status: 'running',
            startTime: Date.now()
        });
        
        return taskId;
    }
    
    async updateTask(taskId, newCommand) {
        const task = this.activeTasks.get(taskId);
        
        // Send update to sub-agent
        await fetch('/api/steer-agent', {
            method: 'POST',
            body: JSON.stringify({
                sessionKey: task.sessionKey,
                message: `User updated the task: ${newCommand}`
            })
        });
        
        task.command = newCommand;
        task.status = 'updated';
    }
    
    async cancelTask(taskId) {
        const task = this.activeTasks.get(taskId);
        
        // Kill sub-agent
        await fetch('/api/kill-agent', {
            method: 'POST',
            body: JSON.stringify({
                sessionKey: task.sessionKey
            })
        });
        
        this.activeTasks.delete(taskId);
    }
}
```

**用户体验示例：**
```
用户: "hey sakura, research TypeScript best practices"
系统: [Spawn sub-agent] "研究中..."
     [主agent继续监听]

用户: "also include React hooks patterns"
系统: [更新sub-agent任务]
     "已更新任务，现在包含React hooks"

用户: "never mind, cancel that"
系统: [Kill sub-agent]
     "已取消任务"
```

---

### P1 - 任务状态可视化
**Impact:** ⭐⭐⭐⭐  
**Complexity:** Medium

**UI设计：**
```
┌─────────────────────────────────────┐
│ 🎤 Listening...                     │
├─────────────────────────────────────┤
│ Active Tasks:                       │
│                                     │
│ ⚙️ Research TypeScript (running)    │
│    Started 2m ago                   │
│    [View] [Update] [Cancel]         │
│                                     │
│ ✅ Turn on lights (completed)       │
│    Completed 5m ago                 │
│                                     │
└─────────────────────────────────────┘
```

**实现：**
```javascript
// Real-time task status updates via WebSocket or polling
function updateTaskUI(tasks) {
    const container = document.getElementById('activeTasks');
    
    container.innerHTML = tasks.map(task => `
        <div class="task-card status-${task.status}">
            <div class="task-title">${task.command}</div>
            <div class="task-meta">
                ${task.status} • ${formatTime(task.startTime)}
            </div>
            <div class="task-actions">
                <button onclick="viewTask('${task.id}')">View</button>
                <button onclick="updateTask('${task.id}')">Update</button>
                <button onclick="cancelTask('${task.id}')">Cancel</button>
            </div>
        </div>
    `).join('');
}
```

---

### P2 - 智能任务合并/拆分
**Impact:** ⭐⭐⭐  
**Complexity:** High

**场景：**
```
用户: "hey sakura, clean my inbox and schedule a meeting with John"

智能判断：这是两个独立任务
→ Spawn sub-agent 1: clean inbox
→ Spawn sub-agent 2: schedule meeting

用户: "actually, send John an email first"

智能判断：这修改了任务2
→ Update sub-agent 2: 先发邮件，再安排会议
```

**实现：**
LLM分析指令 → 返回任务结构：
```json
{
  "tasks": [
    {
      "id": "task1",
      "description": "clean inbox",
      "priority": "normal",
      "dependencies": []
    },
    {
      "id": "task2",
      "description": "schedule meeting with John",
      "priority": "normal",
      "dependencies": []
    }
  ]
}
```

---

## Phase 3: 高级功能 🌟

### P1 - 主动提问/澄清
**Impact:** ⭐⭐⭐⭐  
**Complexity:** Medium

**场景：**
```
用户: "hey sakura, book a flight"
系统: "好的，请问出发地、目的地和日期？"
      [等待回答，不spawn任务]

用户: "from SF to LA, next Monday"
系统: "收到，正在搜索航班..."
      [Spawn sub-agent]
```

**实现：**
- LLM判断指令是否缺少关键信息
- 如果缺少 → TTS提问 → 等待回答 → 合并context → 执行

---

### P1 - 语音反馈（TTS）
**Impact:** ⭐⭐⭐⭐  
**Complexity:** Low

**当前：** 仅UI文字反馈  
**改进：** 语音+文字双通道

**技术方案：**
- OpenClaw TTS tool
- 或 Web Speech API (SpeechSynthesis)
- 或 ElevenLabs (高质量，付费)

**示例：**
```javascript
async function speakResponse(text) {
    // 选项1: Web Speech API (免费)
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = 'zh-CN';
    speechSynthesis.speak(utterance);
    
    // 选项2: OpenClaw TTS (已有)
    await fetch('/api/tts', {
        method: 'POST',
        body: JSON.stringify({text: text})
    });
}
```

---

### P2 - 多模态输入（图片/屏幕截图）
**Impact:** ⭐⭐⭐  
**Complexity:** High

**场景：**
```
用户: "hey sakura, what's in this image?"
     [上传图片或截图]
系统: [Vision model分析] "这是一张办公桌照片，上面有..."
```

**技术：**
- Camera/screenshot capture
- Upload to OpenClaw
- GPT-4V / Claude analysis

---

### P2 - 唤醒词训练（自定义）
**Impact:** ⭐⭐⭐  
**Complexity:** High

**当前：** 简单substring匹配  
**改进：** ML模型识别自定义唤醒词

**技术方案：**
- Porcupine (Picovoice) - 自定义唤醒词训练
- 或 Snowboy (deprecated但好用)
- 或自训练小模型

**用户体验：**
```
设置 → 自定义唤醒词 → 录制5次"小樱" → 训练模型 → 完成
```

---

### P3 - 离线模式
**Impact:** ⭐⭐  
**Complexity:** Very High

**目标：** 无网络时也能基础功能

**技术：**
- Whisper.cpp (WebAssembly)
- Local LLM (WebGPU, e.g., Phi-3)
- IndexedDB缓存

**权衡：**
- 准确度下降
- 延迟增加
- 浏览器资源消耗大

---

## Phase 4: 企业/高级功能 💼

### P2 - 多用户支持
**Impact:** ⭐⭐⭐  
**Complexity:** High

- 声纹识别（Speaker Diarization）
- 个人化设置/历史
- 权限管理

---

### P2 - 集成外部服务
**Impact:** ⭐⭐⭐⭐  
**Complexity:** Medium

**候选集成：**
- [ ] Slack (发消息、查询)
- [ ] Google Calendar (日程管理)
- [ ] GitHub (创建issue、PR查询)
- [ ] Notion (笔记、文档)
- [ ] Spotify (音乐控制)

---

### P3 - Analytics & Insights
**Impact:** ⭐⭐  
**Complexity:** Medium

- 使用频率统计
- 常用指令分析
- 性能监控（延迟、准确度）

---

## 技术债务 & 基础设施

### P0 - CI/CD Pipeline
**Impact:** ⭐⭐⭐⭐⭐  
**Complexity:** Low

**当前问题：** 手动部署，无自动测试

**改进：**
- GitHub Actions自动部署到Modal
- 每次push自动健康检查
- 失败时Telegram通知

**配置：**
```yaml
# .github/workflows/deploy.yml
name: Deploy to Modal
on: [push]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy
        run: |
          pip install modal
          modal deploy modal_deploy.py
      - name: Health Check
        run: |
          response=$(curl -s -w "%{http_code}" https://hao-ai-lab--sakura-listener-web.modal.run)
          if [ "$response" != "200" ]; then
            exit 1
          fi
```

---

### P1 - 监控 & 日志
**Impact:** ⭐⭐⭐⭐  
**Complexity:** Medium

- Modal logs → 结构化存储
- 错误率监控
- 性能指标（latency, uptime）

---

### P2 - 测试覆盖
**Impact:** ⭐⭐⭐  
**Complexity:** Medium

- Unit tests (JavaScript)
- Integration tests (API endpoints)
- E2E tests (Playwright)

---

## 优先级矩阵（接下来做什么）

### 🔥 立即做（High Impact + Low/Medium Complexity）
1. **CI/CD Pipeline** - 自动部署+健康检查
2. **上下文窗口** - 保留对话历史
3. **语音反馈（TTS）** - Web Speech API快速实现

### 🎯 近期做（High Impact + High Complexity）
4. **LLM判断完整性** - 需要OpenClaw后端支持
5. **Sub-agent Spawning** - 核心功能，值得投入
6. **Whisper集成** - 准确度提升明显

### 💡 中期做（Medium Impact）
7. **任务状态可视化** - UX改进
8. **主动提问/澄清** - 智能化提升
9. **多模态输入** - 扩展能力

### 🌙 长期做（Low Impact or Very High Complexity）
10. **离线模式** - 技术挑战大，收益相对低
11. **声纹识别** - 企业场景
12. **Analytics** - 有用户后再做

---

## 下一步行动（具体任务）

### Sprint 1（本周）
- [ ] **创建GitHub repo** + push代码
- [ ] **配置CI/CD** (GitHub Actions)
- [ ] **添加上下文窗口** (LocalStorage + UI)
- [ ] **集成Web TTS** (语音反馈)

### Sprint 2（下周）
- [ ] **设计LLM判断API** (OpenClaw后端)
- [ ] **实现Sub-agent spawning** (基础版)
- [ ] **任务状态UI** (实时更新)

### Sprint 3（两周后）
- [ ] **Whisper集成** (WebSocket streaming)
- [ ] **智能任务合并/拆分**
- [ ] **主动提问功能**

---

## 成功指标

### 用户体验
- ⏱️ **响应延迟** < 500ms（从说完到执行）
- 🎯 **识别准确度** > 95%（Whisper）
- 🗣️ **对话连贯性** - 能记住最近10轮对话
- 🚀 **并发任务** - 支持3+个同时运行的sub-agent

### 技术健康
- ✅ **Uptime** > 99.5%
- 📊 **部署频率** - 每天多次（CI/CD）
- 🐛 **Bug修复时间** < 2小时（自动检测）
- 📈 **测试覆盖率** > 70%

---

## 开放问题 & 需要决策

### 1. Whisper部署位置
- **选项A:** Modal独立服务（简单，但冷启动延迟）
- **选项B:** 长期运行服务（成本高，延迟低）
- **选项C:** 商业API（Deepgram，最省事）

**建议：** 先用Web Speech API → 后期切换Deepgram（成本可控）

---

### 2. 状态管理架构
- **当前:** LocalStorage（简单，但无同步）
- **选项A:** IndexedDB（离线友好）
- **选项B:** 后端状态存储（需要OpenClaw支持）

**建议：** 短期LocalStorage → 长期后端状态管理

---

### 3. 安全模型
- **当前:** 每日旋转token（基础安全）
- **需要考虑:**
  - 敏感指令确认（"delete all files" → 二次确认）
  - 速率限制（防滥用）
  - 审计日志

**建议：** 先实现敏感指令确认，后期加审计

---

## 总结

**当前版本（v0.1）：**
- 能听、能识别、能发送命令
- 但是"笨"：无记忆、无并行、无智能判断

**目标版本（v1.0）：**
- 真正的对话助手
- 记住上下文、智能判断、并行执行
- 可动态调整任务

**最High Impact的3件事：**
1. **上下文记忆** - 从"工具"变成"助手"
2. **Sub-agent并行** - 边工作边听，效率10x
3. **LLM判断** - 知道何时该工作，何时该等

**技术栈演进：**
```
v0.1: Web Speech API + 2秒超时 + 单线程
  ↓
v0.5: + 上下文窗口 + TTS反馈 + CI/CD
  ↓
v1.0: Whisper + LLM判断 + Sub-agent + 任务管理
  ↓
v2.0: 多模态 + 主动提问 + 外部集成
```

---

**让我们从Sprint 1开始！** 🚀

CI/CD + 上下文窗口 + TTS，这周就能做完，而且影响巨大！
