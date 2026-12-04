# 词记 Code Wiki

> 文档快照：2026-12-02  
> 分析方式：只读检查当前源码、构建脚本、规则与交接记录；本次未执行构建、探针或安装。  
> 文档范围：以当前活跃 App 为主，历史版本与归档只说明其定位，不逐版本展开。

## 目录

1. [项目概览与当前状态](#1-项目概览与当前状态)
2. [仓库结构与真相源](#2-仓库结构与真相源)
3. [技术栈与外部依赖](#3-技术栈与外部依赖)
4. [整体架构](#4-整体架构)
5. [启动、路由与页面模块](#5-启动路由与页面模块)
6. [前端状态与持久化模型](#6-前端状态与持久化模型)
7. [学习调度核心](#7-学习调度核心)
8. [单词、短语与详情数据流](#8-单词短语与详情数据流)
9. [发音、音效与交互动画](#9-发音音效与交互动画)
10. [Android 原生层](#10-android-原生层)
11. [提醒系统](#11-提醒系统)
12. [词库与静态资源](#12-词库与静态资源)
13. [运行、构建与安装](#13-运行构建与安装)
14. [数据再生成与资源同步](#14-数据再生成与资源同步)
15. [测试、探针与诊断](#15-测试探针与诊断)
16. [依赖关系汇总](#16-依赖关系汇总)
17. [维护注意事项与已知边界](#17-维护注意事项与已知边界)
18. [常见改动入口与参考文档](#18-常见改动入口与参考文档)

---

## 1. 项目概览与当前状态

### 1.1 项目定位

“词记”是一款以本地数据为主的 Android 单词/短语记忆应用，核心能力包括：

- 每日新词、跨天遗留、九档复习、一天三场学习与整批计时。
- 单词和短语两套独立进度，共用卡片、会话与大部分展示逻辑。
- 全部单词、学习计划、生词本、学习统计、词汇画像、收藏与熟记归档。
- 词书导入、备份恢复、手抄词清单、A4 打印/PDF 与 CSV 导出。
- 本地/在线发音、Android 系统 TTS、按键音效和卡片动画。
- 单次复习提醒、每日提醒、系统闹钟与系统日历双通道兜底。

它不是传统的多 Activity 原生应用，而是：

> **一个 Android WebView 容器 + 一个大型单页 HTML/JavaScript 应用 + 本地静态词库 + 原生提醒/TTS/文件桥接。**

没有业务后端，也没有前端框架或包管理器。学习数据默认保存在 WebView 的 `localStorage` 中。

### 1.2 当前版本必须分开看

| 对象 | 当前状态 | 依据 |
|---|---|---|
| 产品规则 | `唯一规则/规则_现行版.md` **v1.6** | 规则文件第 3～9 行 |
| 活跃源码 | 已落地规则 v1.6 的 8 项改动，计划版本为 **v9.11** | `交接文档/124_v1.5落地完成记录_八项与17支探针.md` |
| 内层源码 HEAD | 分析时为 `8af6906`，另修复检验第 3 步排期 | 内层 Git 记录 |
| 最新正式 APK | **v9.10 / versionCode 35** | `最新版/版本清单.md` 第 8～17 行 |
| Gradle 版本字段 | 仍是 `versionName '9.10'`、`versionCode 35` | `壳工程/app/build.gradle` 第 9～15 行 |
| 开屏标识 | 主 HTML 仍显示 `BUILD 9.10` | 主程序第 5418 行 |

因此：

- **当前源码不等于最新正式 APK。** v9.11 源码已经完成，但尚未按正式版本打包。
- `最新版/词记_v9.10_20261130-0018.apk` 是发布成品；不能用当前源码行为反推该 APK 的全部行为。
- 本次只读核查还发现：`源码/词记主程序.html` 已包含 `mRepass`、三步检验和按场统计等新逻辑，而 `壳工程/app/src/main/assets/wordnote.html` 仍是较旧快照。构建前必须经过同步或重打包流程，不能假设两份文件天然一致。
- 分析时两个仓库均已有用户未提交改动；本 Wiki 描述的是磁盘上的当前内容，不把这些改动视为已发布版本。

### 1.3 最新正式成品

根据 `最新版/版本清单.md`：

- 文件：`最新版/词记_v9.10_20261130-0018.apk`
- 大小：170,268,337 字节
- MD5：`e9ecccbab85e259bf55498641c17ea87`
- 包名：`com.wordnote.mobile`
- 签名：`CN=WordNote`
- 发布校验：APK 内 10 个 HTML/JS 资源与当时源码一致

---

## 2. 仓库结构与真相源

### 2.1 双层 Git 仓库

项目有两个独立 Git 仓库，且均未配置远端：

| 仓库 | 路径 | 内容 |
|---|---|---|
| 外层仓库 | `单词记忆软件/.git` | 素材、生成器、探针、规则、交接文档、版本清单 |
| 内层仓库 | `下方中文释义版/.git` | App 主程序、静态数据、Android 壳工程 |

外层 `.gitignore` 排除了整个 `下方中文释义版/`，避免内层被记成 Git 子模块或 gitlink。提交时需要分别在对应仓库操作；本 Wiki 不执行任何提交。

### 2.2 目录地图

```text
单词记忆软件/
├─ CODE_WIKI.md                  本文档
├─ 唯一规则/
│  └─ 规则_现行版.md             唯一现行产品规则
├─ 交接文档/                    历次实现、验证和版本交接记录
├─ 最新版/                      当前正式 APK、版本清单
├─ 调试版/                      独立包名的调试 APK
├─ 下方中文释义版/               活跃 App 内层仓库
│  ├─ 源码/
│  │  ├─ 词记主程序.html         前端功能唯一主源文件
│  │  ├─ wordnote_*.js          词库及扩展数据
│  │  ├─ _sense_ext.js          冷启动义项补丁
│  │  ├─ _ph_order.js           短语人工排序配置
│  │  ├─ _ph_index.js           短语索引与排序算法
│  │  └─ deco_*.webp            首页装饰资源
│  ├─ 壳工程/                   当前 Android Gradle 工程
│  │  └─ app/src/
│  │     ├─ main/               公共 Java、Manifest、assets
│  │     ├─ dev/                调试 flavor 覆盖资源
│  │     └─ prod/               正式 flavor 覆盖资源
│  ├─ _tools/build_apk.py       早期一键构建脚本，见运行章节的警告
│  └─ Android壳源码/             更早期的遗留壳代码，不是当前工程
├─ 拓展/                        例句、短语、词形、派生等 Markdown 真相源
├─ 增加的/                      后续补充的同类 Markdown 数据
├─ 改进/                        生成、同步、打包、校验、截图与探针脚本
├─ 归档/                        旧工程、旧 APK、旧资料与历史文档
├─ 旧的规则/                    历史规则，仅作追溯
└─ .workbuddy/memory/           项目约定和每日工作记录
```

### 2.3 各类信息的权威来源

| 要修改或确认的内容 | 应查看/修改 | 不应直接修改 |
|---|---|---|
| 学习规则 | `唯一规则/规则_现行版.md` | `旧的规则/`、过期交接记录 |
| 页面与学习逻辑 | `下方中文释义版/源码/词记主程序.html` | `build/` 中的 HTML、APK 内文件 |
| 词库运行数据 | 对应生成流程及 `源码/` 文件 | `build/intermediates/` |
| 例句、短语、易混词内容 | `拓展/` 与 `增加的/` 的 Markdown | 手工改生成后的 JS |
| 词形与派生内容 | `拓展/05_屈折变化/`、`拓展/06_派生词/` | `wordnote_form.js` |
| Android 行为 | `壳工程/app/src/main/` 下源码 | `Android壳源码/` 遗留版本 |
| 当前正式包 | `最新版/版本清单.md` | 仅凭 APK 文件名或序号判断 |

---

## 3. 技术栈与外部依赖

### 3.1 运行时技术

| 层 | 技术 | 说明 |
|---|---|---|
| Android 容器 | Java、Android SDK、`Activity`、`WebView` | 无第三方 Android 库 |
| Web UI | HTML、CSS、原生 JavaScript | 单页应用，Hash 路由，无 Vue/React |
| Web 数据 | 普通 `<script>` 暴露的全局变量 | 大量紧凑 JSON 风格数组，降低体积 |
| Web 持久化 | `localStorage` | 保存学习进度、设置、统计、手抄词等 |
| 原生持久化 | `SharedPreferences` | 保存提醒台账和原生开关 |
| 发音 | 本地 MP3、在线音频、Android TTS、Web Speech API | 多级回退 |
| 提醒 | `AlarmManager`、通知、系统日历、广播接收器 | 主提醒加兜底提醒 |
| 文件能力 | SAF、MediaStore、系统分享、系统打印 | 备份、导出、PDF/打印 |

### 3.2 Android 构建配置

`下方中文释义版/壳工程`：

- Android Gradle Plugin：`8.9.1`
- `compileSdk 34`
- `targetSdk 34`
- `minSdk 26`
- Java 17 源码/目标兼容级别
- 只有 `:app` 一个 Gradle 模块
- `dependencies {}` 为空，业务代码只依赖 Android SDK 与 `org.json`
- `release` 不开启混淆或压缩：`minifyEnabled false`
- 工程没有 `gradlew`，当前环境使用本机 Gradle 8.11.1 的绝对路径

### 3.3 构建与测试工具依赖

| 工具 | 用途 | 主要依赖 |
|---|---|---|
| Python 脚本 | 数据生成、同步、重打包、APK 校验 | 核心脚本主要使用 Python 标准库 |
| Node.js 脚本 | Headless Edge 注入、探针、WebView 远程求值 | Node 内置模块及现代 Node 的 `fetch`/`WebSocket` |
| Microsoft Edge | 本地 HTML 的 CDP 测试与截图 | `_shot_eval.js` 使用固定 Edge 路径 |
| Android SDK Build Tools 35.0.0 | `zipalign`、`apksigner` | 重打包与签名 |
| ADB | 安装和 WebView DevTools 转发 | 当前 MuMu 常用端口为 7555 |

### 3.4 离线能力边界

- 词库、详情数据、美音资源和主要学习逻辑都随 APK 本地提供。
- 本地美音位于 `app/src/main/assets/audio_us/`；项目记录为 21,920 个 MP3，且被 Git 忽略。
- 英音可下载到应用私有目录；本地文件不存在时会尝试在线音源。
- Android TTS 或 Web Speech API 是后续回退。实际可用声音依赖系统引擎与语音数据。
- **核心记忆功能可离线运行，但在线音源回退需要网络。**

---

## 4. 整体架构

### 4.1 运行时架构

```mermaid
flowchart TB
    subgraph A[Android 原生层]
        MA[MainActivity]
        WV[WebView]
        TTS[TTSBridge / AndroidTTS]
        BR[匿名 Bridge / AndroidBridge]
        BARS[BarsBridge / WNBars]
        REM[提醒、日历、文件与音频类]
        MA --> WV
        MA --> TTS
        MA --> BR
        MA --> BARS
        BR --> REM
    end

    subgraph W[Web 单页应用]
        ROUTER[Hash 路由与视图渲染]
        SESSION[会话与卡片交互]
        SCHED[新词、复习、检验与跨天调度]
        PHRASE[短语适配与 PhIndex]
        AUDIO[音源状态机与音效]
        STATE[words / settings / stats / phraseProgress]
        STORE[loadData / saveData / flushSave]
        ROUTER --> SESSION
        SESSION --> SCHED
        SESSION --> AUDIO
        SCHED --> STATE
        PHRASE --> STATE
        STATE --> STORE
    end

    subgraph D[本地静态资源]
        BOOKS[wordnote_books.js]
        SENSE[_sense_ext.js]
        EXT[EG / PH / CF / FORM / SYN]
        MP3[本地美音]
    end

    WV --> ROUTER
    BOOKS --> STATE
    SENSE --> ROUTER
    EXT --> ROUTER
    EXT --> PHRASE
    STORE --> LS[(WebView localStorage)]
    AUDIO --> TTS
    AUDIO --> BR
    AUDIO --> MP3
    ROUTER --> BARS
    SCHED --> BR
    BR --> SP[(SharedPreferences)]
    BR --> SYS[AlarmManager / Calendar / MediaStore]
```

### 4.2 职责划分

- **Web 层负责产品行为**：学习规则、页面、卡片、队列、统计、备份内容与用户交互。
- **Android 层负责系统能力**：加载 WebView、原生 TTS、文件保存、通知、闹钟、日历、权限和系统设置跳转。
- **静态 JS 负责数据供应**：词库、义项、例句、短语、近义词、易混词、词形与派生词。
- **Python/Node 工具负责工程流程**：从素材生成数据、同步 assets、构建/重打包、注入探针和校验产物。

### 4.3 关键设计取向

1. **单文件主程序**：绝大部分 UI 和业务函数集中在 `词记主程序.html`，不是按模块拆包的现代前端工程。
2. **统一队列判据**：首页数字、今日名单和实际会话应尽量共同读取 `sessionGroups()`，避免多处各自判断。
3. **静态词库与动态进度分离**：每次启动从 `WORD_BOOKS` 重建词对象，再用 `progress` 覆盖学习字段。
4. **紧凑数据格式**：扩展数据用数组而不是重复键名，减少 APK 和解析成本。
5. **大资源按需加载并空闲预热**：首屏只同步加载必要文件，其余数据在详情/短语需要时加载，并在浏览器空闲时预热。
6. **原生提醒有台账**：闹钟本身不可持久恢复，因此所有提醒同时写入 `SharedPreferences`，供重启、覆盖安装和回到前台时恢复。

---

## 5. 启动、路由与页面模块

### 5.1 Android 启动链

`MainActivity.onCreate()`（`MainActivity.java:1045-1143`）：

1. 调用 `WordNoteDeviceAdmin.autoRelease()`，清除历史版本遗留的设备所有者身份。
2. 开启 Web Contents Debugging。
3. 创建 `WebView`，开启 JavaScript、DOM Storage、文件/内容访问与媒体播放。
4. 固定 `textZoom=100`，避免系统字体倍率破坏按 360dp 设计的布局。
5. 配置文件选择器与下载监听。
6. 注册三个 JavaScript 接口：
   - `AndroidTTS`
   - `AndroidBridge`
   - `WNBars`
7. 加载 `file:///android_asset/wordnote.html` 并设为内容视图。

### 5.2 Web 启动链

主程序末尾的 `init()`（`词记主程序.html:17120-17188`）执行：

```text
loadData()
  ├─ 成功：rebuildWords(progress) 恢复进度
  └─ 失败：seedData() 初始化词书与词库
        ↓
applyIntervals() / applySfxVol()
        ↓
词库缺失时显示应急模式警告
        ↓
设置 Hash 首页、主题与动画
        ↓
renderAllViews()
        ↓
空闲时预热扩展数据与 TTS
        ↓
申请通知权限、同步每日提醒、清理过期提醒、重挂提醒
```

若 `wordnote_books.js` 加载失败，代码会退到内置六级小词库，并显示明显警告；这不是完整词库模式。

### 5.3 Hash 路由

`renderView()`（主程序 `15615-15658`）根据 `location.hash` 切换 `.view.active`，并调用各页面的渲染函数。

| 路由 | 页面 | 主要渲染函数 |
|---|---|---|
| `#/home` | 今日学习、首页、卡片会话 | `renderHome()`、`renderDeck()` |
| `#/phd` | 短语详情 | `renderPhd()` |
| `#/today` | 今日词表/当前场列表 | `renderTodayList()` |
| `#/plan` | 学习计划 | `renderPlan()` |
| `#/all` | 全部单词与熟记筛选 | `renderAllWords()` |
| `#/seg` | 词汇画像 | `renderSegPage()` |
| `#/wrong` | 生词本 | `renderWrong()` |
| `#/stats` | 学习统计 | `renderStats()` |
| `#/detail` | 单词详情 | `renderDetail()` |
| `#/import` | 导入词书 | `renderImportView()` |
| `#/settings` | 设置 | `renderSettings()` |
| `#/hwprint` | 手抄词打印 | `renderHwPrint()` |

旧的 `#/archived` 会转入 `#/all` 的归档筛选。

### 5.4 全量渲染入口

- `renderAllViews()`：刷新封面、导航和当前路由页面。
- `renderAll()`：通常等同于 `renderAllViews()`，但受 `mobileNoRender` 抑制。
- `hashchange`：触发 `renderView()`，同时清理结算倒计时并停止旧发音。
- 详情页等局部场景会避免全量重绘，防止覆盖当前详情状态或丢失滚动位置。

---

## 6. 前端状态与持久化模型

### 6.1 主要全局状态

主程序 `7413-7437` 附近定义：

| 状态 | 职责 |
|---|---|
| `books` | 内置词书与用户词书元数据 |
| `words` | 全部运行态单词对象，包含静态词条与动态学习状态 |
| `settings` | 学习范围、每日数量、主题、发音、间隔、提醒等设置 |
| `phraseProgress` | 独立短语进度，key 为规范化短语文本 |
| `handwrite` | 手抄词/短语清单 |
| `studyStats` | 按逻辑日保存 `{ok, ng, nw}` 等增量统计 |
| `undoStack` / `redoStack` | 撤销历史；`redoStack` 保留但核心撤销主要使用前者 |
| `searchKw` / `currentBook` / `sortMode` | 全部单词页的查询与筛选状态 |
| `allShowCount` / `planShowCount` | 大列表分页，避免一次创建数万行 DOM |

会话状态主要包括：

- `mQueue`：当前真实卡片队列。
- `mSessionActive`：是否处于学习会话。
- `mSessionSeg` / `mSessionHadFresh`：当前场次与后续接段依据。
- `mKeyOf`、`mBatchBase`：整批计时账本。
- `mNoSettle`：不允许被整批结算重写到期的特殊遗留词。
- `mRepass`：已经当场补过的词，防止循环补过。
- `mServed`：中途接段时去重。

### 6.2 单词对象模型

`baseWord()`（主程序 `7620-7630`）将词库项转为运行态对象。

| 字段 | 含义 |
|---|---|
| `id` / `word` / `phonetic` | 词条标识、文本、音标 |
| `bookIds` / `freq` | 所属词书、频次排序值 |
| `meanings` | 基础词性和释义 |
| `detail` | 可选扩展详情引用 |
| `learnedAt` | 发放/进入学习批次的时间 |
| `lastResultAt` | 最近一次作答时间，也是“是否答过”的关键判据 |
| `okAt` | 最近一次真正点“认识”的时间；回炉不写 |
| `stage` | 内部档位索引 `0..7`，与显示 L 档并不完全同名 |
| `nextReviewAt` | 下次到期时间戳 |
| `reviewCount` | 作答次数 |
| `lapseStreak` | 连续回炉计数 |
| `lapseTotal` | 累计回炉次数，生词本收录的重要依据 |
| `inspBase` | 检验前档位；0 表示不在检验 |
| `inspStep` | 当前三步检验的 `0/1/2` |
| `inspFail` | 检验第 3 步的连续失败计数 |
| `mark` | 用户收藏开关，不再兼任遗忘次数 |
| `markAt` | 最近回炉时间，用于生词本排序 |
| `archived` | 熟记归档标记 |

`levelOf()` 将内部状态映射到规则中的 L0～L8：从未答过的是 L0；已答过后通常为 `stage + 1`。

### 6.3 localStorage 键与存档结构

- 当前键：`wordnote_state_v1`
- 旧版键：`wordnote_data_v1`
- 损坏原文备份：`wordnote_state_v1_corrupt`

当前存档主要包含：

```text
{
  books,
  settings,
  stats,
  handwrite,
  imported,
  progress,
  phraseProgress
}
```

其中 `progress` 只保存有学习/收藏/归档/回炉状态的词，不保存整份静态词库。启动时通过 `rebuildWords(progress)` 合并：

```text
WORD_BOOKS.top2w 静态词条
        +
progress 中按 id 匹配的动态字段
        +
imported 用户导入词
        ↓
words 运行态数组
```

### 6.4 保存流程

`loadData()`（`7449-7529`）负责：

- 当前存档解析与坏档备份。
- 旧版全量存档迁移。
- 内置词书和自定义词书合并。
- 老设置字段迁移，例如中文遮盖布尔值到三态 `coverMode`。
- 词库重建、导入词去重、历史异常调度状态修复。

保存有两层，不能混为一谈：

| 函数 | 行为 |
|---|---|
| `saveData()` | 只标记脏数据并安排 600ms 防抖写盘 |
| `flushSave()` | 真正序列化并写入 `localStorage` |

`pagehide` 和页面进入后台时会调用 `flushSave()`。存储空间不足时依次尝试：

1. 完整存档。
2. 删除部分可重建时间字段。
3. 进度只保留非默认字段。
4. 进一步压缩手抄词字段。

全部失败时给出可见告警，而不是静默丢失进度。

### 6.5 导入、导出与重置

- `exportData()`（`16976-16994`）导出 `{books, words, settings, handwrite}` JSON，优先使用 Android 保存对话框，其次保存到备份目录，浏览器中回退为 Blob 下载。
- 恢复入口读取上述**全量导出格式**；它与内部的精简 `wordnote_state_v1` 格式不同，不应混用。
- `resetLearningProgress()`（`17057-17093`）只清学习调度、短语进度、统计和会话状态；保留词书、收藏、归档、手抄池、设置和提醒。
- 重置采用两段防误触，不应通过简单删除整个 localStorage 实现。

---

## 7. 学习调度核心

本章描述**当前 v1.6/v9.11 候选源码**，不是对 v9.10 APK 的逆向说明。

### 7.1 时间与档位

- 逻辑日从 **04:00** 开始，00:00～03:59 属于前一逻辑日。
- `dayStartOf()` 计算逻辑日的 00:00 存档键。
- `dayCutAt()` 返回用于到期比较的 04:00 边界。
- `dueDayAt()` 将长间隔落到目标日 04:00。
- `nextAtFor()` 是档位到期的统一计算入口；小时档使用相对毫秒，天档使用目标日 04:00。

默认间隔（`DEFAULT_INTERVALS`，主程序 `7329`）：

| 当前阶段 | 到下一阶段的默认等待 |
|---|---|
| L0 → L1 | 1 小时 |
| L1 → L2 | 5 小时 |
| L2 → L3 | 1 天 |
| L3 → L4 | 2 天 |
| L4 → L5 | 6 天 |
| L5 → L6 | 14 天 |
| L6 → L7 | 30 天 |
| L7 → L8 | 60 天 |
| L8 后续 | 60 天循环，不毕业消失 |

内部只有 8 个 `INTERVALS` 项，`MAX_STAGE=7`；显示层级有 L0～L8 九档。不要误加成 9 个间隔。

### 7.2 每日新词发放

`ensureDailyNew()`（`9202-9314`）：

1. 00:00～04:00 不发新词。
2. 先运行 `rolloverL1Reset()` 处理跨天未完成批次。
3. 计算每日名额：昨日未答新词 `M`、归零词 `N`、今天已发 `already`。
4. 使用 `quota - M - N - already` 决定补发数量。
5. `M` 通过 `settings.dailyQuota.baseM` 在当天冻结，答掉遗留不会立即补发更多词。
6. 超额剩余词顺延到下一逻辑日。
7. 优先从当前学习词书和剔除规则选取，范围为空时回退全库。
8. 支持常考优先、易错优先、字母顺序；同批新词共用发放时间。

### 7.3 到期归类

`dueBucket(w, now, t0)`（`8540-8558`）将词分为：

| 返回值 | 判据概要 |
|---|---|
| `""` | 归档、未发放、未到点或尚未到发放日 |
| `new` | 已发放但从未答过；包括今天新发和过去剩余新词 |
| `carry` | 已答过、已到点，但到期时刻早于本逻辑日 04:00 |
| `review` | 已答过、已到点，且属于本逻辑日 |

### 7.4 批次门控与队列分组

`newBatchState()`（`8575-8606`）分析今日新词批：

- `batchAll`：用于判断批次和门控，包含检验词。
- `batch`：用于普通档位结算，排除检验词。
- `s1`：新词全部完成首次作答。
- `s2`：1 小时轮整轮完成。
- `s3`：5 小时轮整轮完成。
- `anchor`：1 小时轮最后一张的作答时刻。

`sessionGroups()`（`8646-8691`）生成统一队列：

```text
carry   昨日遗留
fresh   今日新词
insp1   检验第 1 步
r1      1 小时轮，含检验第 2 步
r5      5 小时轮，含检验第 3 步
seg1    段一：1 天 + 2 天
seg2    段二：6 天 + 14 天
seg3    段三：30 天 + 60 天
```

段一、段二、段三分别受 `s1/s2/s3` 控制。没有新词的日期还会通过 `stage2Locked()` 与 `armStage2Lock()` 保持场间 1 小时间隔。

### 7.5 三场会话

`startSession()` → `buildSession()` → `sessionGroups()` 是主调用链。

| 场次 | 当前源码装载内容 | 完成后可接入 |
|---|---|---|
| 第 1 场 | 遗留 + 今日新词 + 检验第 1 步 + 已开放的段一 | 段一 |
| 第 2 场 | 1 小时轮 + 段二 | 段二 |
| 第 3 场 | 5 小时轮 + 段三 | 无下一场自动接入 |

- `currentSegment()` 决定第一个有内容的当前段。
- `buildSession(true)` 只接本场刚开放的下一段，不接下一场的 1 小时/5 小时轮。
- `pullNextSegment()` 使用 `mServed` 去重。
- 每场完成后回首页，再按最新状态组装下一场。
- 没有新词的日期仍按三场处理；真正为空的场才跳过。

### 7.6 “认识”流程

`knowWord(id)`（`8799-8882`）：

普通词：

1. 登记作答前批号和批次基础档位。
2. 保存撤销快照，更新 `reviewCount`、`lastResultAt`、`okAt` 和统计。
3. 新词首次作答后等待 1 小时；普通复习升档并计算下一次到期。
4. L8 保持在最高档，60 天循环。
5. 对特殊的 5 小时轮遗留执行补偿路径。
6. `saveData()` 并刷新视图。

检验词：

- 第 1、2 步点认识只推进 `inspStep`，由 `syncInspSchedule()` 安排后续场次，不升档。
- 第 3 步点认识才通过检验，按检验前档位升一档并退出检验。

### 7.7 “回炉”与当场补过

`forgetWord(id)` 包装 `forgetWordInner(w)`，并在 `finally` 中调用 `queueRepass(w)`：

- 普通 L0/L1：按规则升一档，分别进入 1 小时/5 小时等待。
- L2～L8：保留当前档位，进入三步检验，第 1 步排在明天第 1 场。
- 检验第 1、2 步回炉不计失败，只推进步骤。
- 检验第 3 步回炉才增加 `inspFail`；第一次失败明天从第 1 步重走，连续第二次失败降一档并退出检验。
- 回炉会增加 `lapseTotal`、`reviewCount` 和 `markAt`，但不写 `okAt`。
- 会话内点回炉后，该词会排到本场队尾补过一遍；补过的那一遍不会再次排队，避免死循环。

`removeCard()` 负责卡片撤离、队列移除、批次收尾及后续卡片处理；特殊补过路径可通过 `noCount` 避免重复计数。

### 7.8 整批计时

`batchKeyOf()` 为作答前状态生成批次键：

- 今日新词按逻辑日统一成一批，避免不同来源各自计时。
- 1 小时轮和 5 小时轮的短档合并使用统一批号策略。
- 检验词搭已有轮次，但其高档位不能拉高普通新词批的目标档位。

`settleBatch(id)`（`8753-8798`）在同批最后一张撤离后：

1. 确认 `mQueue` 中不再有同批卡。
2. 求本批目标档位和统一下次到期时刻。
3. 将该时刻写给本批成员。
4. 清理已结算批次账本。
5. 必要时把等待中的检验词搭到本轮。

核心原则是：**最后一张完成后才开始整批倒计时，而不是每个词各自计时。**

### 7.9 跨天退回与检验重排

`rolloverL1Reset(t0)`（`9040-9129`）按 `learnedAt` 分批：

- 1 小时轮跨天未完成且本轮完全没碰：整批相关词归零为今日新词，占名额。
- 1 小时轮碰过但没做完：整批退回 L1，进入遗留，不占新词名额。
- 5 小时轮没做完：整批退回 L2，进入遗留，没有归零分支。
- 判定顺序必须是先 1 小时轮、再 5 小时轮。
- 退回时间使用 `04:00 - 1ms`，确保被 `dueBucket()` 识别为遗留。
- 检验词跨天未完成时回到第 1 步，但保留失败计数。

`syncInspSchedule()`（`9137-9178`）负责把检验词搭到已有轮次；没有可搭轮次时按自身间隔或次日 04:00 重排。

### 7.10 首页数字与全部页

- `currentStageBundle()`：将当前场的检验步、轮和段合成一笔账。
- `segDenomOf()`：按逻辑日保存分母，只增不减。
- `homeNumbers()`：输出遗留、新词、当前场到期复习与总计。
- `reviewSegments()`：将全部页拆成 8 组——3 个检验步、2 个短轮、3 个长段。
- `poolByKind()`：使首页点击后的名单与实际队列同源。
- 首页三行 20 格分别使用各自的剩余数和分母，不再共用一条进度账。

### 7.11 提前复习

`earlyReviewPool()` 仅开放规则规定的窗口：

- 1 小时轮必须整轮完成。
- 当前时间至少距离该轮最后一张 3 小时。
- 必须仍早于对应 5 小时轮到期。
- 只包含 L2，不包含检验词。

`startEarlySession()` 复用普通卡片会话，并重置批次、补过、撤销和计时状态。

---

## 8. 单词、短语与详情数据流

### 8.1 词库重建与查询

- `rebuildWords()` 默认从 `WORD_BOOKS.top2w` 创建全量运行词表。
- `inBook()` 判断词书归属。
- `inStudy()` 叠加当前学习词书和排除词书。
- `findWord(id)` 是卡片和详情按 id 找词的基础入口。
- `hardScore()` 用长度、拼写组合、义项数等本地信号估算“易错”程度，不调用网络模型。

### 8.2 义项统一管线

主程序 `14588-14730` 附近定义了卡面、列表和详情共用的义项逻辑：

```text
WN_EG 已加载？
  ├─ 是：使用人工整理的完整义项和例句
  └─ 否：使用同步加载的 WN_SENSE 义项补丁
            ↓
WN_EG/WN_SENSE 都未覆盖？
  └─ 回退词库 w.meanings
            ↓
sensesOf() 合并、去重、保持常用度顺序并缓存
```

- `extSenses()`：选择扩展义项。
- `sensesOf()`：统一普通单词和短语的义项输出。
- `SENS_CACHE` 使用 `WeakMap`，避免把大型扩展数据塞进存档。
- 例句库加载完成后会使旧缓存失效重算，避免一直停留在无例句版本。

### 8.3 扩展数据加载

初始同步加载：

- `wordnote_books.js`
- `_sense_ext.js`
- `wordnote_syn.js`
- `_ph_order.js`
- `_ph_index.js`

`ensureExtData()` 加载：

- `wordnote_eg.js`
- `wordnote_ph.js`
- `wordnote_cf.js`
- `wordnote_form.js`

`ensurePhraseData()` 可单独加载 `wordnote_ph.js`。两处加载逻辑会互相去重，避免重复声明 `WN_PH` 导致白屏。

当前启动流程会在首屏完成后通过 `requestIdleCallback` 或延时调用 `ensureExtData()` 预热，因此“按需加载”不等于永远等到点击详情才下载；它同时兼顾首屏和首次翻页体验。

### 8.4 短语模式

短语不是混入 `words` 的持久词条，而是通过适配层复用单词逻辑：

1. `wordnote_ph.js` 提供 `WN_PH`。
2. `_ph_order.js` 提供 `PH_ORDER` 人工排序配置。
3. `_ph_index.js` 的 `PhIndex.build()` 生成索引、排序和分组。
4. `phBuild()` 注入单词频次函数并缓存索引。
5. `phW(row)` 把短语行包装成带 `_ph=true` 的“伪词条”。
6. 动态字段通过 getter/setter 写入独立的 `phraseProgress`。
7. 卡片、队列、收藏、手抄和统计尽量复用单词实现。

`PhIndex.build()` 的输出：

| 输出 | 用途 |
|---|---|
| `rows` | 全库去重条目 |
| `byHead` | 按短语首词形成同族分组 |
| `byKey` | 保留原词库 key 到短语的查询关系 |
| `modeA` | 常考优先的一条长队 |
| `modeB` | 同族优先的排列 |

注意：`WN_PH` 的对象 key 不一定是短语首词；同族判断必须使用规范化后的首词，而不能直接使用原 key。

---

## 9. 发音、音效与交互动画

### 9.1 单词发音链

主要函数：

| 函数 | 职责 |
|---|---|
| `localAudioUrl()` | 通过 `AndroidBridge.audioFileUrl()` 查本地音频 |
| `downloadUkPack()` / `fetchAudioBase64()` | 下载并保存英音或补充音频 |
| `speakReal()` | 依次使用本地、gstatic、另一在线音源 |
| `speakSources()` | 管理音源切换、超时、媒体事件和最终 TTS 回退 |
| `ttsSpeak()` | 优先 Android TTS，失败后回退 Web Speech API |
| `stopSpeech()` | 停止音频、TTS、换源定时器并使旧播放链失效 |
| `ttsWarm()` | 提前初始化 TTS，降低第一次短语朗读延迟 |

`speakSources()` 使用 `speakGen` 区分不同词的播放代次，避免旧定时器或旧媒体事件干扰新词。

`onended`、真实开始播放和错误处理需要一起判断；只依赖 `Audio` 的理想化模拟不足以验证真机行为。

### 9.2 停止发音的边界

离开当前词的入口都必须停止旧发音，包括：

- 卡片移除 `removeCard()`。
- 顶栏返回 `mhBackAct()`。
- 会话结算 `renderDeckDone()`。
- Hash 路由切换。
- 开始普通会话 `startSession()`。
- 开始提前复习 `startEarlySession()`。

### 9.3 音效与动画

主程序同时包含：

- 开屏门/房间/机械结构绘制与 Web Audio 合成。
- 认识、回炉、完成等可配置音效。
- 卡片飞离、翻页、收藏等动画。
- 主题联动 Android 状态栏/导航栏的 `WNBars.setTheme()`。

这些功能主要影响体验，不是学习调度的上游依赖；业务修改不应无意中改变队列和存档语义。

---

## 10. Android 原生层

### 10.1 原生类清单

当前包名为 `com.wordnote.mobile`，源码位于 `壳工程/app/src/main/java/com/wordnote/mobile/`。

| 类 | 主要职责 |
|---|---|
| `MainActivity` | WebView 容器、JS Bridge、文件选择/保存、权限、生命周期、TTS、系统栏主题 |
| `ReminderUtil` | AlarmManager 注册、取消、存在性查询、每日时间计算、精确/非精确降级 |
| `RemindStore` | 使用 SharedPreferences 持久化提醒、日历事件 id、触发记录和诊断信息 |
| `ReminderReceiver` | 闹钟到点发通知、每日提醒续排、单次提醒清理 |
| `CalReminder` | 专属本地日历、单次/每日备用事件、EXDATE、对账和清理 |
| `CalAlarmReceiver` | 接收系统日历提醒广播，在闹钟未响时补发词记通知 |
| `BootReceiver` | 开机、快速开机、覆盖安装、改时间/时区后重挂提醒 |
| `ReminderLab` | 提醒自检流程、快照、报告与调试事件清理 |
| `WordNoteDeviceAdmin` | 只清理旧版本遗留的设备所有者身份，不再提供强停保护 |

### 10.2 `MainActivity` 内部桥接

#### `TTSBridge` → `window.AndroidTTS`

| 方法 | 说明 |
|---|---|
| `speak(text, accent, gender)` | 设置美音/英音、选择本地音色并朗读，返回状态字符串 |
| `lastStatus()` | 返回 `pending/playing/done/error/idle` 等真实进度 |
| `warm(accent)` | 不发声，仅预热语言和引擎 |
| `stop()` | 停止当前 TTS |

#### 匿名 `bridge` → `window.AndroidBridge`

按职责分组：

| 分组 | 主要接口 |
|---|---|
| 文本备份与导出 | `saveFileAs()`、`saveText()`、`saveAndShare()`、`saveBytesBase64()` |
| 打印 | `printHtml()` |
| 音频 | `saveAudioBase64()`、`audioFileUrl()`、`audioPackStats()` |
| 提醒 | `scheduleReminderEx()`、`scheduleReminder()`、`cancelReminder()`、`cancelDailyReminder()` |
| 闹钟显示 | `setClockIcon()`、`clockIconOn()` |
| 日历 | `hasCalendarPerm()`、`requestCalendarPermission()`、`calendarEventCount()`、`clearCalendar()` |
| 通知与状态 | `notificationsEnabled()`、`getRemindState()`、`debugStatus()`、`pruneStaleReminders()`、`getReminderFireInfo()` |
| 系统设置 | `openNotificationSettings()`、`openExactAlarmSettings()`、`openBatterySettings()`、`openChannelSettings()`、`openPermissionPage()` |
| 权限审计 | `permissionAudit()` |
| 提醒实验 | `labRun()`、`labReview()`、`labSnapshot()`、`labCleanup()` |
| 剪贴板 | `copyText()` |

#### `BarsBridge` → `window.WNBars`

- `setTheme(mode)`：按 Web 主题调整系统状态栏和导航栏颜色及图标明暗。

### 10.3 生命周期与系统回调

- `onResume()`：清理过期提醒、对账日历、补建每日事件；非首次回前台时调用 `window.__onAppResume()`。
- `onRequestPermissionsResult()`：把通知/日历权限结果回调给 Web；日历授权后补建待发事件。
- `onActivityResult()`：处理 SAF 保存和文件选择结果。
- `onKeyDown()`：WebView 可后退时优先 `goBack()`。
- `onDestroy()`：关闭 TTS 引擎。

### 10.4 Manifest 与权限

`AndroidManifest.xml` 声明：

- 网络、通知、精确闹钟、开机广播、振动、电池优化、日历读写权限。
- `MainActivity` 固定竖屏，并处理部分配置变化。
- `ReminderReceiver`、`BootReceiver`、`CalAlarmReceiver` 和旧版善后用 `WordNoteDeviceAdmin`。
- 深链接 `wordnote://review`，供支持 `CUSTOM_APP_URI` 的日历打开 App。

调试 flavor 使用包名 `com.wordnote.mobile.debug`，可与正式版并存。

---

## 11. 提醒系统

### 11.1 双通道设计

```mermaid
sequenceDiagram
    participant JS as Web 学习/提醒逻辑
    participant B as AndroidBridge
    participant S as RemindStore
    participant A as AlarmManager
    participant C as CalReminder/系统日历
    participant R as ReminderReceiver
    participant CR as CalAlarmReceiver

    JS->>B: scheduleReminderEx(...)
    B->>A: setAlarmClock / setExact / setAndAllowWhileIdle
    B->>C: 写晚 30 秒的备用日历事件
    B->>S: 保存 code、triggerAt、标题、日历事件 id

    A->>R: 到点广播
    R->>R: 发词记通知
    R->>S: 记录触发并删除/续排台账
    R->>C: 删除单次备用事件或让每日事件跳过今天

    C->>CR: EVENT_REMINDER
    CR->>S: 检查提醒是否仍未触发
    alt 主闹钟没响
        CR->>R: 复用 notifyNow() 补发通知
        CR->>S: 记录命中并清理/标记
    else 主闹钟已响
        CR->>S: 只记录，不重复通知
    end
```

### 11.2 闹钟策略

`ReminderUtil.schedule()` 的返回状态：

| 状态 | 含义 |
|---|---|
| `clock` | 使用 `setAlarmClock`，通常有状态栏闹钟图标 |
| `exact` | 使用普通精确闹钟 |
| `inexact` | 精确权限不可用，降级为非精确闹钟 |
| `error:*` | 调度失败 |

若系统已有更早的用户闹钟，词记会让出 `setAlarmClock` 的显示位置，退回普通精确闹钟。

### 11.3 提醒持久化

`RemindStore` 使用 `wordnote_remind` SharedPreferences，核心 JSON 包含：

```text
ones[]       单次提醒及 calEventId
daily        每日提醒时间、文案及 calEventId
calhit       最近一次日历广播诊断
last         最近一次主提醒触发记录
lastMissedAt 最近发现的错过提醒
```

原生状态栏闹钟开关另存于 `wordnote_native`。Web 的 localStorage 与原生 SharedPreferences 是两套存储。

### 11.4 日历兜底

`CalReminder`：

- 使用账户 `wordnote` 的专属本地日历，显示名“词记”。
- 单次备用事件比主闹钟晚 30 秒。
- 每日备用事件使用 `RRULE:FREQ=DAILY`。
- 每日主闹钟已响时通过 EXDATE 跳过当天，避免双响。
- 事件描述含 `wordnote-code:<code>`，用于认亲和对账。
- `reconcile()` 清理由取消、触发或状态变化产生的残留事件。

### 11.5 恢复与诊断

- `BootReceiver` 处理重启、快速开机、覆盖安装、改时间和改时区。
- 回到前台时执行过期清理、日历对账和每日事件补建。
- `ReminderLab` 提供独立 code 段的测试提醒，避免与真实提醒互相取消。
- 通知点击统一打开首页，不直接强迫用户进入复习卡。

### 11.6 可靠性边界

- 用户手动“强行停止”后，Android 会阻止应用广播，日历广播钩子也不能视为保底。
- 日历广播路径和部分国产 ROM 行为在历史交接中明确标为需要真机验证。
- 日历自身提醒可能存在几十秒或更长抖动。
- 日历 App 不一定支持 `CUSTOM_APP_URI`，有些设备只能先打开日历详情，再手动回词记。

---

## 12. 词库与静态资源

### 12.1 主要文件

以下均指 `下方中文释义版/源码/` 的源文件，大小为本次快照约值：

| 文件 | 全局数据 | 内容/格式 | 约大小 |
|---|---|---|---:|
| `wordnote_books.js` | `window.WORD_BOOKS` | 内置词书；词条含 `id/word/phonetic/meanings/freq/tags` | 6.76 MB |
| `_sense_ext.js` | `WN_SENSE` | `{词: [[词性, 释义], ...]}`，供冷启动卡面 | 0.84 MB |
| `wordnote_syn.js` | `WN_SYN` | `{主词: [[近义词, 中文, 档次, 辨析?], ...]}` | 2.39 MB |
| `wordnote_eg.js` | `WN_EG` | `{词: [[词性, 释义, 等级, [[EN,ZH,源],...]], ...]}` | 4.81 MB |
| `wordnote_ph.js` | `WN_PH` | `{词库key: [[短语, 类型, 中文, 例句, 译文, 源],...]}` | 4.00 MB |
| `wordnote_cf.js` | `WN_CF`、`WN_CF_IX` | 易混词组数据及词到组号索引 | 3.98 MB |
| `wordnote_form.js` | `WN_FORM` | `{词:{i:[屈折...],d:[派生...]}}` | 1.71 MB |
| `_ph_order.js` | `PH_ORDER` | T1/T2、权威参考清单、词素权重 | 22 KB |
| `_ph_index.js` | `PhIndex` | 纯 JavaScript 索引器，无 DOM 依赖 | 12 KB |
| `deco_ink.webp`、`deco_mecha.webp` | — | 首页主题装饰 | 共约 69 KB |

`词库数据.js` 仍保留在源码目录，但当前主程序实际通过 `<script src="wordnote_books.js">` 取词库。

### 12.2 当前数据规模快照

本次只读解析得到：

| 数据 | 顶层规模 |
|---|---:|
| `WORD_BOOKS.top2w` | 19,581 个词条 |
| `WORD_BOOKS.gk` | 3,669 个词条 |
| `WORD_BOOKS.cet4` | 3,844 个词条 |
| `WORD_BOOKS.cet6` | 5,406 个词条 |
| `WORD_BOOKS.ky` | 4,798 个词条 |
| `WN_EG` | 18,664 个主词 key |
| `WN_SENSE` | 18,664 个主词 key |
| `WN_PH` | 16,298 个词库 key |
| `WN_SYN` | 5,552 个主词 key |
| `WN_CF` | 6,495 个组 key |

词书之间有重叠，不能把各词书数量直接相加作为总词数。`WN_PH` 的数量是对象 key 数，不等于去重后的短语条数。

### 12.3 数据文件生成关系

```mermaid
flowchart LR
    MD1[拓展/02_例句] --> GENEXT[_gen_ext_js.py]
    MD2[拓展与增加的/01_短语] --> GENEXT
    MD3[拓展与增加的/04_易混词] --> GENEXT
    GENEXT --> EG[wordnote_eg.js / WN_EG]
    GENEXT --> PH[wordnote_ph.js / WN_PH]
    GENEXT --> CF[wordnote_cf.js / WN_CF + WN_CF_IX]
    EG --> GENSENSE[_gen_sense_js.py]
    GENSENSE --> SENSE[_sense_ext.js / WN_SENSE]

    MD4[拓展/05_屈折变化] --> GENFORM[_gen_form_js.py]
    MD5[拓展/06_派生词] --> GENFORM
    GENFORM --> FORM[wordnote_form.js / WN_FORM]

    SYNJSON[改进/_syn_q/_all_ranked.json] --> GENSYN[_gen_syn_js.py]
    GENSYN --> SYN[wordnote_syn.js / WN_SYN]

    ORDER[_ph_order.js / PH_ORDER] --> INDEX[_ph_index.js]
    PH --> INDEX
    INDEX --> PHUI[短语队列与详情]
```

---

## 13. 运行、构建与安装

### 13.1 直接运行现有成品

不需要开发环境时，安装 `最新版/` 清单指定的 APK 即可。不要只按版本号文件名判断新旧，应先核对 `版本清单.md` 和 MD5。

正式版与调试版：

| 类型 | applicationId | 显示名 | 关系 |
|---|---|---|---|
| `prod` | `com.wordnote.mobile` | 词记 | 正式数据目录 |
| `dev` | `com.wordnote.mobile.debug` | 词记调试 | 可与正式版并存，进度独立 |

覆盖安装必须保持签名一致；换签名可能无法覆盖，卸载重装会丢失应用内学习数据。

### 13.2 浏览器预览

可直接用现代浏览器打开：

```text
下方中文释义版/源码/词记主程序.html
```

适合检查布局、词库和部分学习逻辑，但有以下限制：

- 没有 `AndroidBridge`、`AndroidTTS`、`WNBars` 时，对应原生能力不可用。
- 浏览器与 Android WebView 的 localStorage 不共享。
- 浏览器文件访问、音频自动播放和下载策略可能不同。
- 该入口不是正式交付形态；正式交付是 APK。

### 13.3 当前 Windows 构建环境

项目当前记录使用的关键路径：

```text
JDK 17:       C:\Users\mo\jdk17\jdk-17.0.14+7
Gradle 缓存:  D:\GradleCache
Gradle 8.11.1:
C:\Users\mo\.gradle\wrapper\dists\gradle-8.11.1-bin\
  5ntgv7cfh0ecuj74vmuhfl0y1\gradle-8.11.1\bin\gradle.bat
Build Tools: D:\AndroidSdk\build-tools\35.0.0
```

Gradle 不在 PATH，且工程没有 wrapper 脚本，因此当前环境应使用上述绝对路径。若迁移机器，需要同步调整脚本中的硬编码路径。

### 13.4 完整 Gradle 构建

适用于 Java、Manifest、资源、Gradle 配置或版本号发生变化的情况。

PowerShell 示例：

```powershell
Set-Location 'D:\软件实现\单词记忆软件'
$env:JAVA_HOME = 'C:\Users\mo\jdk17\jdk-17.0.14+7'
$env:GRADLE_USER_HOME = 'D:\GradleCache'
$gradle = 'C:\Users\mo\.gradle\wrapper\dists\gradle-8.11.1-bin\5ntgv7cfh0ecuj74vmuhfl0y1\gradle-8.11.1\bin\gradle.bat'

# 把唯一主源文件和 JS/图片同步到 main/dev/prod assets
python 改进\_sync_assets.py

Set-Location '.\下方中文释义版\壳工程'
& $gradle assembleProdRelease
```

常用任务：

```powershell
& $gradle assembleDevDebug       # 调试包
& $gradle assembleDevRelease     # dev release 底包
& $gradle assembleProdDebug      # 正式包名的 debug 构建
& $gradle assembleProdRelease    # 正式 release 底包
```

产物位于 `app/build/outputs/apk/<flavor>/<buildType>/`。当前未配置正式 signingConfig，因此 release 产物可能需要后续签名。

**注意**：`_sync_assets.py` 会写入多份 assets；本 Wiki 生成过程中没有执行它。

### 13.5 资源快速重打包与正式签名

只改 HTML、JS、图片时，可使用 `改进/_repack.py` 将最新源码直接写入已有底包，再 zipalign 和签名。若改了 Java 或原生资源，必须先完整 Gradle 构建以更新 DEX/资源。

从外层根目录执行：

```powershell
python 改进\_repack.py `
  '下方中文释义版\壳工程\app\build\outputs\apk\prod\release\app-prod-release-unsigned.apk' `
  '最新版\词记_新版本.apk' `
  --official --release
```

- `--release`：保持 `__WN_DEBUG=false`，避免误打 dev 页面。
- `--official`：使用正式 keystore，而不是 Android debug 签名。
- 两个参数应同时提供。
- 脚本会从 `源码/` 读取主 HTML、9 个 JS 和装饰图片，不依赖 main assets 是否已同步。

正式发布前校验：

```powershell
python 改进\_verify_apk.py '最新版\词记_新版本.apk'
```

### 13.6 旧 `_tools/build_apk.py` 的警告

`下方中文释义版/_tools/build_apk.py` 和 `说明.md` 仍保留早期流程，但脚本中仍有：

- 旧 JDK 21 路径。
- 旧 `D:\GradleCache\wrapper\...` Gradle 路径。
- 输出到已经迁移的 `最新APK/`。
- 固定 `词记_v7.1调试版.apk` / `词记_v7.1正式版.apk` 文件名。
- 默认构建 Debug 类型，不等同于当前正式 Release 签名流程。

因此它是历史工具，**不应在未检查和调整路径前当作当前发布入口**。当前交接记录采用的是 JDK 17 + 本机 Gradle + `_repack.py` + `_verify_apk.py`。

### 13.7 调试台 APK

`改进/_build_debug_apk.py`：

1. 读取当前主 HTML。
2. 注入 `改进/_dbg_live.js` 和 `window.__DBG_LIVE=true`。
3. 以 dev release APK 为底包。
4. 输出独立包名的调试台 APK。

```powershell
python 改进\_build_debug_apk.py [底包APK] [输出APK]
```

当前 v3 调试台在真实首页和卡片流程中铺场景，不再使用单独卡片判卷页。它会写调试包的真实进度；首次铺场景有备份/还原机制，但仍不应把它当正式数据环境。

### 13.8 ADB 安装示例

当前项目记录中 MuMu 使用 `127.0.0.1:7555`：

```powershell
adb start-server
adb connect 127.0.0.1:7555
adb -s 127.0.0.1:7555 install -r --no-incremental 'D:\路径\词记.apk'
```

部分旧脚本注释仍写 16384，应以实际 `adb devices` 和当前模拟器配置为准。

---

## 14. 数据再生成与资源同步

### 14.1 例句、短语和易混词

```powershell
Set-Location 'D:\软件实现\单词记忆软件'
python 改进\_gen_ext_js.py
```

读取：

- `拓展/02_例句/`、`拓展/01_短语/`、`拓展/04_易混词/`
- `增加的/` 下对应的 `part*` 分片

写入：

- `源码/wordnote_eg.js`
- `源码/wordnote_ph.js`
- `源码/wordnote_cf.js`

只编旧数据对照时，可设置 `WN_EXT2=0`。正常构建默认包含《增加的》。其中《增加的/03_近义词》不通过此脚本接入。

### 14.2 冷启动义项补丁

例句数据更新后继续执行：

```powershell
python 改进\_gen_sense_js.py
```

只检查产物是否最新：

```powershell
python 改进\_gen_sense_js.py --check
```

### 14.3 词形与派生词

```powershell
python 改进\_gen_form_js.py
```

输入 `拓展/05_屈折变化/` 与 `拓展/06_派生词/`，输出 `wordnote_form.js`。

### 14.4 近义词

```powershell
python 改进\_gen_syn_js.py
```

该脚本依赖 `改进/_syn_q/_all_ranked.json`，同时写源码 assets 和冲突报告。这个中间 JSON 被 `.gitignore` 排除，干净克隆后可能需要先通过近义词管线重建，不能假设它一定存在。

### 14.5 同步进 Android 工程

```powershell
python 改进\_sync_assets.py
```

同步规则：

- `main/assets/wordnote.html`：保留源码内容。
- `dev/assets/wordnote.html`：`__WN_DEBUG=true`。
- `prod/assets/wordnote.html`：`__WN_DEBUG=false`。
- 9 个 JS 和 2 张装饰图复制到 `main/assets`。

flavor 资源会覆盖 main，所以只同步 main HTML 不足以保证 dev/prod 包内容正确。

主程序 CSS 有专门调节器约束；项目约定要求修改主程序 CSS 后、打包前运行：

```powershell
python 改进\_build_regulator.py
```

以上脚本都会写文件或产物，不属于只读检查命令。

---

## 15. 测试、探针与诊断

### 15.1 测试体系形态

项目没有标准 JUnit、Gradle Test 或 npm test 套件，主要使用：

1. 注入真实主 HTML 的 JavaScript 探针。
2. Headless Edge + CDP 截图和运行时求值。
3. MuMu/Android WebView 真页面验证。
4. APK 内静态资源逐文件一致性校验。
5. 原生提醒自检面板和真机场景测试。

### 15.2 本地探针运行方式

`改进/_shot_eval.js` 参数：

```text
node 改进/_shot_eval.js \
  <html绝对路径> <宽> <高> <输出png> <dpr> \
  <full|-> <选择器或-> <探针JS> <等待毫秒>
```

PowerShell 单行示例：

```powershell
node 改进\_shot_eval.js 'D:\软件实现\单词记忆软件\下方中文释义版\源码\词记主程序.html' 324 740 '_probe_result.png' 1 - - '改进\_probe_inspect_v3.js' 4500
```

该命令会启动 Edge、执行探针并写截图；本 Wiki 没有执行它。

探针通常直接调用真实 `knowWord()`、`forgetWord()`、`buildSession()` 等函数，并操作隔离测试状态。异步 IIFE 应在 `finally` 中返回结果，供 CDP `awaitPromise` 获取。

### 15.3 当前核心规则探针

`交接文档/124` 记录的 17 支全绿探针包括：

| 分组 | 探针 |
|---|---|
| 三步检验 | `_probe_inspect_v3.js`、`_probe_insp1_visible.js` |
| 当场补过 | `_probe_repass.js` |
| 跨天退回 | `_probe_rollover_c.js`、`_probe_rollover_b.js` |
| 无新词分场 | `_probe_no_new_day.js` |
| 首页与列表 | `_probe_home_fraction_v2.js`、`_probe_home_cells.js`、`_probe_all_segments_v2.js` |
| 会话边界 | `_probe_session_boundary.js`、`_probe_session_flow.js` |
| 整批计时 | `_probe_batch_v2.js`、`_probe_batch_v3.js` |
| 九档与门控 | `_probe_9stage.js`、`_probe_gate_round.js` |
| 遗留与提前复习 | `_probe_carry_rule.js`、`_probe_early_window.js` |

后续交接 `125` 又记录了检验第 3 步排期修复及调试台相关回归。上述“全绿”是历史交接记录，不是本次文档任务重新执行的结果。

旧探针 `_probe_inspect_v2`、`_probe_forget_matrix`、`_probe_all_segments`、`_probe_home_fraction` 已退役，不应用旧期望判断当前规则。

### 15.4 APK 内容校验

```powershell
python 改进\_verify_apk.py '<APK路径>'
```

校验 10 项：

- `wordnote.html`
- `wordnote_syn.js`
- `wordnote_eg.js`
- `wordnote_ph.js`
- `wordnote_cf.js`
- `wordnote_form.js`
- `wordnote_books.js`
- `_sense_ext.js`
- `_ph_order.js`
- `_ph_index.js`

允许换行和 release 调试标记的正常差异；其他内容差异会导致失败。它验证的是“APK 与当前源码是否一致”，不是学习规则本身的正确性。

### 15.5 Android WebView 远程求值

`MainActivity` 已开启 WebView 调试。`改进/_wv_eval.js` 通过 DevTools 执行表达式：

```powershell
$device = '127.0.0.1:7555'
$appPid = (adb -s $device shell pidof com.wordnote.mobile).Trim()
adb -s $device forward tcp:9222 localabstract:webview_devtools_remote_$appPid
node 改进\_wv_eval.js 'JSON.stringify({view:location.hash,words:words.length})'
```

调试包需把包名改为 `com.wordnote.mobile.debug`。ADB daemon 重启后 forward 可能失效，需要重新建立。

### 15.6 调试与存档安全

- `saveData()` 不是真正写盘；隔离测试还必须处理 `flushSave()`。
- 测试若只是替换 `saveData()`，切后台仍可能通过 `pagehide/visibilitychange` 写入真实 localStorage。
- `ensureDailyNew()`、`ensurePhDaily()` 也会改变进度，隔离场景需要一并考虑。
- 当前真页面调试台不隔离存档，而是依赖独立 applicationId 与场景备份。
- 场景必须使用词库真实词条再改进度；启动时只保存的 `progress` 会用于重建词表，虚拟词在 reload 后无法自动恢复。

---

## 16. 依赖关系汇总

### 16.1 前端关键调用关系

```text
init
├─ loadData
│  ├─ rebuildWords
│  │  ├─ WORD_BOOKS
│  │  └─ baseWord
│  └─ saveData
├─ applyIntervals
├─ renderAllViews
│  └─ renderView
│     └─ 各页面 render*
├─ ensureExtData（空闲预热）
└─ syncDailyReminder / resyncReminder
   └─ AndroidBridge

首页/开始
├─ ensureDailyNew
│  ├─ rolloverL1Reset
│  └─ saveData
├─ startSession
│  ├─ syncInspSchedule
│  ├─ buildSession
│  │  └─ sessionGroups
│  │     ├─ newBatchState
│  │     └─ dueBucket
│  └─ renderDeck
└─ 首页 homeNumbers
   ├─ currentStageBundle
   └─ segDenomOf

答题
├─ knowWord / forgetWord
│  ├─ batchKeyOf
│  ├─ pushUndo
│  ├─ nextAtFor
│  ├─ syncInspSchedule（检验）
│  ├─ queueRepass（回炉 finally）
│  └─ saveData / renderAll
└─ removeCard
   ├─ stopSpeech
   ├─ settleBatch
   └─ pullNextSegment
```

### 16.2 原生提醒依赖关系

```text
MainActivity / Web JS
└─ AndroidBridge.scheduleReminderEx
   ├─ ReminderUtil.schedule ──> AlarmManager ──> ReminderReceiver
   ├─ CalReminder.addEvent/addDailyEvent ──> CalendarContract
   └─ RemindStore.putOneshot/setDaily ──> SharedPreferences

ReminderReceiver
├─ notifyNow
├─ RemindStore.setLastFire/removeOneshot/setDaily
├─ ReminderUtil.schedule/nextOccurrence（每日续排）
└─ CalReminder.skipToday（每日防双响）

CalAlarmReceiver
├─ CalReminder.codeOfEvent/skippedToday
├─ RemindStore.oneshot/dailyField/setCalHit
└─ ReminderReceiver.notifyNow（补发）

BootReceiver
├─ RemindStore.all
└─ ReminderUtil.schedule/nextOccurrence
```

### 16.3 不存在的外部服务依赖

- 无账号系统。
- 无业务服务器。
- 无远程数据库。
- 无前端 npm 运行依赖。
- 无 Android 第三方 Gradle 依赖。
- 网络主要用于在线发音与音频包下载，而不是学习进度同步。

---

## 17. 维护注意事项与已知边界

### 17.1 源码、assets 与 APK 不是天然同步

修改主源文件后：

- 仅改 `源码/词记主程序.html` 不会让已安装 APK 自动更新。
- main/dev/prod 三份 HTML 可能处于不同状态。
- `_repack.py` 直接读取源码；完整 Gradle 构建则依赖 assets 同步。
- 发布后必须用 `_verify_apk.py` 验证实际内容。

### 17.2 历史文档和注释可能过期

仓库经历大量规则迭代，部分文件仍保留旧版本号、旧端口、旧路径甚至旧算法描述。建议优先级：

1. 当前规则与当前源代码。
2. `最新版/版本清单.md` 判断正式成品。
3. 最新编号交接文档。
4. 旧文档仅用于理解演变，不直接作为执行命令。

尤其注意：

- `说明.md` 与 `_tools/build_apk.py` 有过期构建路径。
- `_wv_eval.js` 注释中的模拟器端口不是当前唯一端口。
- 主程序一些长注释记录历史方案，可能描述“曾经如此”而非当前分支；阅读时应结合真实代码。

### 17.3 规则改动是高耦合操作

学习调度同时影响：

- 新词发放和名额。
- 首页数字、20 格和今日名单。
- 会话装载与中途接段。
- 整批结算和下次到期。
- 跨天退回、检验和补过。
- 结算页、统计和提醒。

修改任一判据时，应检查 `sessionGroups()` 的统一口径，并运行相关探针，而不是只修某一页显示。

### 17.4 数据与签名安全

- APK、MP3、构建目录和多类临时产物被 Git 忽略；Git 历史不能单独恢复全部成品。
- 正式 keystore 在归档资料中有唯一关键副本且不入 Git；丢失后无法按原签名覆盖安装。
- 覆盖安装前建议导出备份。
- 不要在未确认的情况下清理归档、用户素材或调试备份。
- 当前两个 Git 仓库都没有 remote，本地提交不等于云端备份。

### 17.5 性能边界

- 主 HTML 约 1.8 MB，静态数据文件体积较大；不要在首屏无差别同步解析全部资源。
- 大列表已有分页，应避免一次渲染数万行。
- 释义缓存必须保持可失效，且不能把扩展详情挂进持久化进度对象。
- 发音和动画回调需要代次/清理机制，避免旧事件污染新卡。
- 大量探针脚本和截图工具是开发工具，不是 App 运行依赖。

### 17.6 原生提醒并非绝对可靠

精确闹钟、日历和广播受到设备厂商、权限、强停和系统日历实现影响。代码中的多级兜底提高可靠性，但不能把“已写代码”理解为“所有设备均真机验证通过”。

---

## 18. 常见改动入口与参考文档

### 18.1 按任务定位

| 任务 | 首要入口 | 后续检查 |
|---|---|---|
| 改学习规则 | `唯一规则/规则_现行版.md`、主程序调度函数 | 相关探针、首页/列表/会话/结算一致性 |
| 改卡片或页面 | `源码/词记主程序.html` | 不同主题、长单词、长释义、返回和音频清理 |
| 改短语排序 | `_ph_order.js`、`_ph_index.js` | `phBuild()`、A/B 模式、同族分组 |
| 改例句/短语/易混内容 | `拓展/`、`增加的/` Markdown | `_gen_ext_js.py`、`_gen_sense_js.py`、同步与校验 |
| 改词形/派生内容 | `拓展/05_屈折变化/`、`06_派生词/` | `_gen_form_js.py` |
| 改发音 | 主程序 `speakSources()`、原生 `TTSBridge` | 真机媒体事件、重复朗读、离词停止、离线/TTS 回退 |
| 改提醒 | `MainActivity.java` 与 Reminder/Cal 类 | 权限、重启、覆盖安装、双响、强停、日历对账 |
| 改备份/导入导出 | 主程序 `loadData()`、`flushSave()`、`exportData()` | 老档、坏档、容量降级、恢复后重建 |
| 改 Android 包装 | `壳工程/app/src/main/` | 必须完整 Gradle 重编，不能只替换 HTML |
| 发布 APK | 版本号、主 HUD、同步/构建、签名 | `_verify_apk.py`、版本清单、实际安装验证 |

### 18.2 推荐最小验证矩阵

学习规则变化后至少覆盖：

- 今天新发、昨天剩余、归零词混在同一天。
- 新词全部完成与只差一个未完成。
- 1 小时轮和 5 小时轮的完成、跨天、回炉。
- L0/L1 回炉、L2～L8 三步检验、连续失败。
- 当场补过和中途退出。
- 没有新词的日期。
- 首页数字、20 格、今日名单和实际会话是否同源。
- 后台切换与 reload 后进度是否一致。
- 当前 APK 与当前源码是否一致。

### 18.3 关键参考文件

| 文件 | 用途 |
|---|---|
| `唯一规则/规则_现行版.md` | 当前产品规则唯一出处 |
| `下方中文释义版/源码/词记主程序.html` | Web 业务与 UI 主源文件 |
| `下方中文释义版/壳工程/app/src/main/java/com/wordnote/mobile/MainActivity.java` | WebView 与 JS Bridge |
| `最新版/版本清单.md` | 正式 APK 唯一版本清单 |
| `交接文档/00_总交接_从这里读起.md` | 仓库结构和历史交接入口 |
| `交接文档/120_v9.10打包_规则v1.0落地.md` | 当前正式 APK 的构建记录 |
| `交接文档/124_v1.5落地完成记录_八项与17支探针.md` | 当前候选源码的规则落地与测试记录 |
| `交接文档/125_调试台判卷标准重写与检验第3步修复.md` | 后续检验排期修复 |
| `交接文档/126_调试台v3_真机页面版.md` | 当前真页面调试台设计 |
| `.workbuddy/memory/MEMORY.md` | 项目约定、工具路径与历史踩坑 |

---

## 附：一句话心智模型

> **Markdown 素材经 Python 编译成静态 JS；Android 启动 WebView 加载单页词记；Web 端从词库重建词条并用 localStorage 恢复进度，统一调度函数生成三场会话；答题更新批次与档位，原生 Bridge 提供发音、文件和提醒能力；提醒同时落 SharedPreferences、AlarmManager 和系统日历，构建后再用 APK 内容校验确认源码与成品一致。**
