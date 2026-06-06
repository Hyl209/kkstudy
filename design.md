# 中医助理技能刷题软件 - 架构设计文档

## 一、技术栈选择

### 前端框架
**推荐：Electron + Vue 3 + TypeScript**

| 组件 | 选择 | 理由 |
|------|------|------|
| 桌面框架 | Electron | 跨平台、离线运行、本地数据存储 |
| UI框架 | Vue 3 + Composition API | 响应式、组件化、学习曲线低 |
| 类型系统 | TypeScript | 类型安全、代码提示、可维护性高 |
| UI组件库 | Element Plus | 成熟稳定、组件丰富、中文友好 |
| 构建工具 | Vite | 快速开发、热更新、现代化 |

### 数据存储
**推荐：SQLite + JSON文件混合方案**

| 数据类型 | 存储方式 | 理由 |
|----------|----------|------|
| 题库数据 | SQLite | 结构化查询、高效检索、支持复杂筛选 |
| 用户配置 | JSON文件 | 简单配置、易于读写、版本控制友好 |
| 学习记录 | SQLite | 统计分析、历史查询、数据关联 |
| 错题记录 | SQLite | 与题库关联、支持筛选和统计 |

**备选方案：**
- 纯JSON方案：适合数据量小、快速原型开发
- IndexedDB：浏览器原生方案，但Electron中SQLite更优

### 开发工具
```
- Node.js 18+
- npm/pnpm 包管理器
- Git 版本控制
- VS Code + Volar插件
```

---

## 二、项目结构

```
kkstudy/
├── src/
│   ├── main/                    # Electron主进程
│   │   ├── index.ts             # 主入口
│   │   ├── database.ts          # SQLite数据库管理
│   │   ├── ipc-handlers.ts      # IPC通信处理
│   │   └── window-manager.ts    # 窗口管理
│   │
│   ├── renderer/                # Vue渲染进程
│   │   ├── index.html           # HTML入口
│   │   ├── src/
│   │   │   ├── main.ts          # Vue入口
│   │   │   ├── App.vue          # 根组件
│   │   │   ├── router/          # 路由配置
│   │   │   │   └── index.ts
│   │   │   ├── stores/          # Pinia状态管理
│   │   │   │   ├── question.ts  # 题库状态
│   │   │   │   ├── user.ts      # 用户配置
│   │   │   │   └── record.ts    # 学习记录
│   │   │   ├── views/           # 页面组件
│   │   │   │   ├── Home.vue     # 首页/仪表盘
│   │   │   │   ├── Practice.vue # 刷题页面
│   │   │   │   ├── Exam.vue     # 模拟考试
│   │   │   │   ├── WrongBook.vue# 错题本
│   │   │   │   ├── Stats.vue    # 学习统计
│   │   │   │   └── Settings.vue # 设置页面
│   │   │   ├── components/      # 通用组件
│   │   │   │   ├── QuestionCard.vue    # 题目卡片
│   │   │   │   ├── OptionItem.vue      # 选项组件
│   │   │   │   ├── AnswerReveal.vue    # 答案解析
│   │   │   │   ├── ChapterNav.vue      # 章节导航
│   │   │   │   ├── ProgressBar.vue     # 进度条
│   │   │   │   └── StatChart.vue       # 统计图表
│   │   │   ├── composables/     # 组合式函数
│   │   │   │   ├── useQuestion.ts      # 题库操作
│   │   │   │   ├── useExam.ts          # 考试逻辑
│   │   │   │   └── useStats.ts         # 统计计算
│   │   │   ├── utils/           # 工具函数
│   │   │   │   ├── storage.ts          # 本地存储
│   │   │   │   └── helpers.ts          # 辅助函数
│   │   │   ├── styles/          # 样式文件
│   │   │   │   ├── variables.scss
│   │   │   │   └── global.scss
│   │   │   └── types/           # TypeScript类型
│   │   │       ├── question.ts         # 题目类型
│   │   │       └── record.ts           # 记录类型
│   │   └── assets/              # 静态资源
│   │
│   └── shared/                  # 主进程和渲染进程共享
│       └── constants.ts         # 常量定义
│
├── data/                        # 数据目录
│   ├── questions.db             # SQLite数据库
│   ├── config.json              # 用户配置
│   └── chapters.json            # 章节配置
│
├── scripts/                     # 脚本工具
│   ├── ocr-extract.py           # OCR提取脚本
│   └── import-questions.ts      # 题库导入脚本
│
├── resources/                   # 打包资源
│   ├── icon.png
│   └── tray-icon.png
│
├── package.json
├── tsconfig.json
├── vite.config.ts
├── electron-builder.json
└── README.md
```

---

## 三、数据模型设计

### 3.1 题目表 (questions)

```sql
CREATE TABLE questions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  type TEXT NOT NULL CHECK(type IN ('single', 'multiple', 'boolean', 'blank', 'essay')),
  chapter_id INTEGER NOT NULL,
  content TEXT NOT NULL,           -- 题目内容
  options TEXT,                    -- JSON格式选项 ["A. xxx", "B. xxx", ...]
  answer TEXT NOT NULL,            -- 答案
  explanation TEXT,                -- 解析
  difficulty INTEGER DEFAULT 1,   -- 难度：1-5
  tags TEXT,                       -- JSON格式标签 ["穴位", "针灸", ...]
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (chapter_id) REFERENCES chapters(id)
);

CREATE INDEX idx_questions_chapter ON questions(chapter_id);
CREATE INDEX idx_questions_type ON questions(type);
```

### 3.2 章节表 (chapters)

```sql
CREATE TABLE chapters (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,              -- 章节名称
  parent_id INTEGER,               -- 父章节ID（支持多级章节）
  sort_order INTEGER DEFAULT 0,   -- 排序
  description TEXT,                -- 章节描述
  FOREIGN KEY (parent_id) REFERENCES chapters(id)
);
```

### 3.3 学习记录表 (records)

```sql
CREATE TABLE records (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  question_id INTEGER NOT NULL,
  user_answer TEXT,                -- 用户答案
  is_correct BOOLEAN NOT NULL,    -- 是否正确
  mode TEXT NOT NULL,             -- 模式：practice/exam/random
  time_spent INTEGER,             -- 用时（秒）
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (question_id) REFERENCES questions(id)
);

CREATE INDEX idx_records_question ON records(question_id);
CREATE INDEX idx_records_date ON records(created_at);
```

### 3.4 错题表 (wrong_questions)

```sql
CREATE TABLE wrong_questions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  question_id INTEGER NOT NULL UNIQUE,
  wrong_count INTEGER DEFAULT 1,  -- 错误次数
  last_wrong_at DATETIME,         -- 最近错误时间
  is_mastered BOOLEAN DEFAULT 0,  -- 是否已掌握
  mastered_at DATETIME,           -- 掌握时间
  FOREIGN KEY (question_id) REFERENCES questions(id)
);

CREATE INDEX idx_wrong_mastered ON wrong_questions(is_mastered);
```

### 3.5 JSON数据结构

**chapters.json** (章节配置)
```json
{
  "chapters": [
    {
      "id": 1,
      "name": "第一章 中医基础理论",
      "sections": [
        {"id": 101, "name": "第一节 阴阳学说"},
        {"id": 102, "name": "第二节 五行学说"}
      ]
    }
  ]
}
```

**config.json** (用户配置)
```json
{
  "theme": "light",
  "fontSize": 16,
  "autoNext": true,
  "showAnswerImmediately": false,
  "examDuration": 120,
  "practiceCount": 20,
  "lastChapter": null,
  "lastPosition": 0
}
```

---

## 四、界面布局设计

### 4.1 整体布局

```
+--------------------------------------------------+
|  Logo    首页  刷题  考试  错题本  统计  设置     |
+--------------------------------------------------+
|                                                    |
|  +--------+  +----------------------------+       |
|  |        |  |                            |       |
|  | 章节   |  |      主内容区域            |       |
|  | 导航   |  |                            |       |
|  |        |  |                            |       |
|  +--------+  +----------------------------+       |
|                                                    |
+--------------------------------------------------+
|  状态栏：进度 | 正确率 | 今日学习时长              |
+--------------------------------------------------+
```

### 4.2 页面设计

#### 首页 (Home.vue)
```
+------------------------------------------+
|  欢迎回来，立哥！                        |
+------------------------------------------+
|  +----------+  +----------+  +--------+  |
|  | 今日学习 |  | 总题数   |  | 正确率 |  |
|  |   45题   |  |  1200题  |  |  78%   |  |
|  +----------+  +----------+  +--------+  |
+------------------------------------------+
|  继续上次学习          随机练习           |
|  [第五章 第三节...]    [开始随机]         |
+------------------------------------------+
|  学习趋势图                              |
|  [折线图：近7天学习量和正确率]           |
+------------------------------------------+
|  错题提醒                                |
|  - 待复习错题：23题                      |
|  - 连续正确：5题                         |
+------------------------------------------+
```

#### 刷题页面 (Practice.vue)
```
+------------------------------------------+
|  章节：第一章 > 第一节    进度：15/20     |
|  [上一题]              [下一题]           |
+------------------------------------------+
|                                          |
|  1. [单选题]                            |
|                                          |
|  下列哪项不属于阴阳学说的基本内容？     |
|                                          |
|  ○ A. 对立制约                         |
|  ○ B. 互根互用                         |
|  ○ C. 消长转化                         |
|  ○ D. 五行相生相克                     |
|                                          |
+------------------------------------------+
|  [提交答案]    [标记]    [收藏]          |
+------------------------------------------+
|  解析：                                 |
|  D选项错误，五行相生相克属于五行学说... |
+------------------------------------------+
```

#### 模拟考试 (Exam.vue)
```
+------------------------------------------+
|  模拟考试          剩余时间：01:45:30    |
+------------------------------------------+
|  题号导航：                             |
|  [1][2][3][4][5][6][7][8][9][10]...     |
|  绿色=已答  红色=标记  灰色=未答        |
+------------------------------------------+
|                                          |
|  第5题 [单选题]                         |
|                                          |
|  ...题目内容...                         |
|                                          |
|  ○ A. ...                              |
|  ○ B. ...                              |
|  ○ C. ...                              |
|  ○ D. ...                              |
|                                          |
+------------------------------------------+
|  [上一题]      [标记]      [下一题]      |
+------------------------------------------+
|  [交卷]                                 |
+------------------------------------------+
```

#### 错题本 (WrongBook.vue)
```
+------------------------------------------+
|  错题本          筛选：[全部][未掌握]    |
+------------------------------------------+
|  章节筛选：[全部章节 ▼]                 |
|  题型筛选：[全部题型 ▼]                 |
|  排序方式：[最近错误 ▼]                 |
+------------------------------------------+
|                                          |
|  +------------------------------------+  |
|  | 第1题 | 单选 | 第一章 | 错误3次   |  |
|  | 题目内容...                        |  |
|  | [查看解析] [再次练习] [标记掌握]   |  |
|  +------------------------------------+  |
|                                          |
|  +------------------------------------+  |
|  | 第2题 | 判断 | 第二章 | 错误1次   |  |
|  | 题目内容...                        |  |
|  | [查看解析] [再次练习] [标记掌握]   |  |
|  +------------------------------------+  |
|                                          |
+------------------------------------------+
|  练习模式：[随机错题] [顺序错题]        |
+------------------------------------------+
```

#### 学习统计 (Stats.vue)
```
+------------------------------------------+
|  学习统计                               |
+------------------------------------------+
|  总览                                   |
|  +----------+  +----------+  +--------+ |
|  | 总做题数 |  | 正确率   |  | 学习天 | |
|  |   856    |  |   76%    |  |  32天  | |
|  +----------+  +----------+  +--------+ |
+------------------------------------------+
|  章节掌握情况                           |
|  [柱状图：各章节正确率]                 |
|                                          |
|  第一章：82% ████████████░░░            |
|  第二章：65% ████████░░░░░░░            |
|  第三章：91% █████████████░░            |
+------------------------------------------+
|  学习趋势                               |
|  [折线图：每日学习量]                   |
+------------------------------------------+
|  题型分析                               |
|  [饼图：各题型占比和正确率]             |
+------------------------------------------+
```

---

## 五、模块划分

### 5.1 主进程模块

#### DatabaseManager (database.ts)
```typescript
class DatabaseManager {
  private db: Database;

  // 初始化数据库
  async init(): Promise<void>;

  // 题库操作
  async getQuestions(filters: QuestionFilters): Promise<Question[]>;
  async getQuestionById(id: number): Promise<Question>;
  async getRandomQuestions(count: number, chapterId?: number): Promise<Question[]>;

  // 章节操作
  async getChapters(): Promise<Chapter[]>;
  async getChapterQuestions(chapterId: number): Promise<Question[]>;

  // 记录操作
  async addRecord(record: StudyRecord): Promise<void>;
  async getRecords(dateRange?: DateRange): Promise<StudyRecord[]>;

  // 错题操作
  async getWrongQuestions(filters: WrongQuestionFilters): Promise<WrongQuestion[]>;
  async markAsMastered(questionId: number): Promise<void>;
  async addWrongQuestion(questionId: number): Promise<void>;
}
```

#### IPCManager (ipc-handlers.ts)
```typescript
class IPCManager {
  // 注册所有IPC处理器
  registerHandlers(): void;

  // 题库相关
  handleGetQuestions(event, filters): Promise<Question[]>;
  handleGetRandomQuestions(event, params): Promise<Question[]>;

  // 学习记录
  handleAddRecord(event, record): Promise<void>;
  handleGetStats(event, params): Promise<Stats>;

  // 错题管理
  handleGetWrongQuestions(event, filters): Promise<WrongQuestion[]>;
  handleMarkAsMastered(event, questionId): Promise<void>;

  // 配置
  handleGetConfig(): Promise<Config>;
  handleSaveConfig(event, config): Promise<void>;
}
```

### 5.2 渲染进程模块

#### 状态管理 (stores/)

**questionStore.ts**
```typescript
interface QuestionState {
  currentQuestion: Question | null;
  questions: Question[];
  currentIndex: number;
  chapters: Chapter[];
  filters: QuestionFilters;
  loading: boolean;
}

// Actions
- fetchQuestions(filters): 获取题目列表
- fetchRandomQuestions(params): 获取随机题目
- setCurrentQuestion(index): 设置当前题目
- submitAnswer(answer): 提交答案
- goToNext(): 下一题
- goToPrevious(): 上一题
```

**recordStore.ts**
```typescript
interface RecordState {
  todayStats: DailyStats;
  totalStats: TotalStats;
  recentRecords: StudyRecord[];
}

// Actions
- addRecord(record): 添加学习记录
- fetchStats(params): 获取统计数据
- fetchTodayStats(): 获取今日统计
```

**wrongStore.ts**
```typescript
interface WrongState {
  wrongQuestions: WrongQuestion[];
  filters: WrongQuestionFilters;
  totalCount: number;
}

// Actions
- fetchWrongQuestions(filters): 获取错题列表
- markAsMastered(questionId): 标记已掌握
- startWrongPractice(mode): 开始错题练习
```

#### 组合式函数 (composables/)

**useQuestion.ts**
```typescript
export function useQuestion() {
  // 题目状态
  const currentQuestion = ref<Question | null>(null);
  const userAnswer = ref<string | string[]>('');
  const isAnswered = ref(false);
  const isCorrect = ref(false);

  // 答案验证
  function checkAnswer(): boolean;
  function resetAnswer(): void;
  function toggleOption(option: string): void;

  // 题目导航
  function nextQuestion(): void;
  function previousQuestion(): void;

  return {
    currentQuestion,
    userAnswer,
    isAnswered,
    isCorrect,
    checkAnswer,
    resetAnswer,
    toggleOption,
    nextQuestion,
    previousQuestion
  };
}
```

**useExam.ts**
```typescript
export function useExam() {
  const questions = ref<Question[]>([]);
  const answers = ref<Map<number, string>>(new Map());
  const markedQuestions = ref<Set<number>>(new Set());
  const timeRemaining = ref(0);
  const isFinished = ref(false);

  // 考试控制
  function startExam(config: ExamConfig): void;
  function submitAnswer(questionId: number, answer: string): void;
  function toggleMark(questionId: number): void;
  function submitExam(): ExamResult;

  // 计时器
  function startTimer(): void;
  function stopTimer(): void;

  return {
    questions,
    answers,
    markedQuestions,
    timeRemaining,
    isFinished,
    startExam,
    submitAnswer,
    toggleMark,
    submitExam
  };
}
```

**useStats.ts**
```typescript
export function useStats() {
  const stats = ref<Stats | null>(null);

  // 统计计算
  function calculateChapterStats(): ChapterStats[];
  function calculateTypeStats(): TypeStats[];
  function calculateTrend(days: number): TrendData[];
  function calculateAccuracy(): number;

  // 图表数据
  function getChapterChartData(): ChartData;
  function getTrendChartData(): ChartData;
  function getTypeChartData(): ChartData;

  return {
    stats,
    calculateChapterStats,
    calculateTypeStats,
    calculateTrend,
    calculateAccuracy,
    getChapterChartData,
    getTrendChartData,
    getTypeChartData
  };
}
```

### 5.3 通用组件

| 组件 | 功能 | Props |
|------|------|-------|
| QuestionCard | 题目展示卡片 | question, showAnswer, mode |
| OptionItem | 单个选项 | option, selected, correct, revealed |
| AnswerReveal | 答案解析展示 | question, userAnswer, isCorrect |
| ChapterNav | 章节树形导航 | chapters, activeChapter, onSelect |
| ProgressBar | 进度条 | current, total, showText |
| StatChart | 统计图表 | type, data, options |
| Timer | 倒计时组件 | duration, onTimeout, autoStart |
| QuestionNav | 题号导航 | questions, answers, marked |

---

## 六、核心流程设计

### 6.1 刷题流程

```
用户选择模式（随机/顺序/章节）
         ↓
    获取题目列表
         ↓
    显示当前题目
         ↓
用户选择/输入答案
         ↓
    点击提交
         ↓
验证答案 → 显示解析
         ↓
保存学习记录 → 更新统计
         ↓
判断是否为错题 → 更新错题本
         ↓
    自动下一题（可选）
```

### 6.2 模拟考试流程

```
设置考试参数（题数、时长、章节）
         ↓
随机抽取题目
         ↓
开始计时
         ↓
逐题作答（可标记、可跳过）
         ↓
    交卷 / 时间到
         ↓
计算分数和正确率
         ↓
显示考试报告
         ↓
保存记录 → 更新错题本
```

### 6.3 错题复习流程

```
进入错题本
         ↓
筛选条件（章节、题型、掌握状态）
         ↓
选择练习模式（顺序/随机）
         ↓
逐题作答
         ↓
答对 → 标记掌握（连续3次正确）
答错 → 保持错题状态
         ↓
更新掌握进度
```

---

## 七、扩展性设计

### 7.1 题库扩展
- 支持导入外部题库（JSON/CSV格式）
- 支持题目标签系统，便于多维度筛选
- 预留AI生成题目的接口

### 7.2 功能扩展
- 学习计划：设定每日目标，提醒学习
- 知识图谱：可视化知识点关联
- 语音朗读：支持题目语音播放
- 笔记功能：支持添加个人笔记
- 导出功能：导出错题为PDF/打印

### 7.3 数据同步（未来）
- 本地备份/恢复
- 多设备同步（通过云存储）

---

## 八、技术实现要点

### 8.1 Electron安全配置
```typescript
// main/index.ts
const mainWindow = new BrowserWindow({
  webPreferences: {
    contextIsolation: true,
    nodeIntegration: false,
    preload: path.join(__dirname, 'preload.js')
  }
});
```

### 8.2 IPC通信封装
```typescript
// preload.ts
const electronAPI = {
  getQuestions: (filters) => ipcRenderer.invoke('get-questions', filters),
  addRecord: (record) => ipcRenderer.invoke('add-record', record),
  // ...其他方法
};

contextBridge.exposeInMainWorld('electronAPI', electronAPI);
```

### 8.3 数据库操作封装
```typescript
// renderer/src/utils/ipc.ts
export const api = {
  question: {
    getList: (filters) => window.electronAPI.getQuestions(filters),
    getRandom: (params) => window.electronAPI.getRandomQuestions(params),
  },
  record: {
    add: (record) => window.electronAPI.addRecord(record),
    getStats: (params) => window.electronAPI.getStats(params),
  },
  // ...
};
```

### 8.4 离线支持
- 所有数据本地存储
- 无需网络连接
- 应用更新通过安装包手动更新

---

## 九、开发计划

### 阶段1：基础架构（1周）
- [ ] Electron + Vue 3 + TypeScript 项目初始化
- [ ] SQLite数据库设计和初始化
- [ ] 基础IPC通信框架
- [ ] 主窗口布局和路由

### 阶段2：核心功能（2周）
- [ ] 题库数据导入
- [ ] 随机/顺序刷题功能
- [ ] 章节筛选功能
- [ ] 答题和判分逻辑
- [ ] 学习记录保存

### 阶段3：进阶功能（1周）
- [ ] 模拟考试功能
- [ ] 错题本功能
- [ ] 学习统计图表

### 阶段4：优化完善（1周）
- [ ] UI美化和交互优化
- [ ] 性能优化
- [ ] 打包和分发

---

## 十、题库数据格式规范

### 单选题
```json
{
  "type": "single",
  "chapter_id": 101,
  "content": "下列哪项不属于阴阳学说的基本内容？",
  "options": ["A. 对立制约", "B. 互根互用", "C. 消长转化", "D. 五行相生相克"],
  "answer": "D",
  "explanation": "五行相生相克属于五行学说的内容，不属于阴阳学说。",
  "difficulty": 2,
  "tags": ["阴阳学说", "基础理论"]
}
```

### 多选题
```json
{
  "type": "multiple",
  "chapter_id": 101,
  "content": "阴阳学说的基本内容包括：",
  "options": ["A. 对立制约", "B. 互根互用", "C. 消长转化", "D. 相互转化", "E. 五行相生"],
  "answer": ["A", "B", "C", "D"],
  "explanation": "阴阳学说包括对立制约、互根互用、消长转化、相互转化四个方面。",
  "difficulty": 3,
  "tags": ["阴阳学说"]
}
```

### 判断题
```json
{
  "type": "boolean",
  "chapter_id": 102,
  "content": "五行中，木的特性是'曲直'。",
  "options": ["正确", "错误"],
  "answer": "正确",
  "explanation": "木的特性是'曲直'，主升发、条达。",
  "difficulty": 1,
  "tags": ["五行学说"]
}
```

### 填空题
```json
{
  "type": "blank",
  "chapter_id": 101,
  "content": "阴阳的对立制约，是指阴阳双方存在着______的关系。",
  "answer": "相互排斥、相互斗争",
  "explanation": "阴阳对立制约是指阴阳双方存在着相互排斥、相互斗争的关系。",
  "difficulty": 2,
  "tags": ["阴阳学说"]
}
```

### 简答题
```json
{
  "type": "essay",
  "chapter_id": 101,
  "content": "简述阴阳学说的基本内容。",
  "answer": "阴阳学说的基本内容包括：1. 阴阳对立制约；2. 阴阳互根互用；3. 阴阳消长转化；4. 阴阳相互转化。",
  "explanation": "这是中医基础理论的核心内容，需要理解每个方面的含义。",
  "difficulty": 4,
  "tags": ["阴阳学说", "简答题"]
}
```

---

## 附录：TypeScript类型定义

```typescript
// types/question.ts
export type QuestionType = 'single' | 'multiple' | 'boolean' | 'blank' | 'essay';

export interface Question {
  id: number;
  type: QuestionType;
  chapter_id: number;
  content: string;
  options: string[] | null;
  answer: string | string[];
  explanation: string | null;
  difficulty: number;
  tags: string[];
  created_at: string;
}

export interface Chapter {
  id: number;
  name: string;
  parent_id: number | null;
  sort_order: number;
  description: string | null;
  children?: Chapter[];
}

export interface QuestionFilters {
  chapter_id?: number;
  type?: QuestionType;
  difficulty?: number;
  tags?: string[];
  keyword?: string;
}

// types/record.ts
export interface StudyRecord {
  id: number;
  question_id: number;
  user_answer: string | string[];
  is_correct: boolean;
  mode: 'practice' | 'exam' | 'random' | 'wrong';
  time_spent: number;
  created_at: string;
}

export interface WrongQuestion {
  id: number;
  question_id: number;
  question: Question;
  wrong_count: number;
  last_wrong_at: string;
  is_mastered: boolean;
  mastered_at: string | null;
}

export interface DailyStats {
  date: string;
  total_count: number;
  correct_count: number;
  accuracy: number;
  time_spent: number;
}

export interface ChapterStats {
  chapter_id: number;
  chapter_name: string;
  total_count: number;
  correct_count: number;
  accuracy: number;
}

export interface TotalStats {
  total_questions: number;
  total_correct: number;
  total_wrong: number;
  accuracy: number;
  study_days: number;
  total_time: number;
}

// types/config.ts
export interface AppConfig {
  theme: 'light' | 'dark';
  fontSize: number;
  autoNext: boolean;
  showAnswerImmediately: boolean;
  examDuration: number;
  practiceCount: number;
  lastChapter: number | null;
  lastPosition: number;
}
```

---

**文档版本：** v1.0
**创建日期：** 2026-06-05
**作者：** Claude Assistant
