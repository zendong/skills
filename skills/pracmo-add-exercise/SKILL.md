---
name: pracmo-add-exercise
display_name: 练成出题
description: "在用户已有的练成甲程和指定练习册中创建一组练习（也支持创建练习册），以及为题干或选项制作、检索、校验并上传事实可靠的图片、图表和示意图。用户说练一下、把内容做成练习、给某个甲程或练习册出题、补练习、看图出题时使用。必须先读取 API Key 所属用户的存量甲程；不得创建甲程。没有存量甲程时，提示用户先到练成手机端创建甲程。"
description_zh: "把对话、资料或目标整理成一组练习，加入用户已有的甲程与指定练习册；支持为题干/选项制作、检索、校验并上传事实可靠的图片。"
category: productivity
version: 0.1.14
author: 练成（evertrain）
user-invocable: true
---

# Pracmo Add Exercise

把对话、资料或目标整理成**一个练习**（一组完整题目），并添加到用户选定的存量甲程和练习册。内容创建后归用户所有，后续如需公开可在公开内容流程中继续推进。这个 skill 可以在选定甲程内创建练习册，但不创建甲程。

## 对象模型与层级（先读，避免层级误解）

四层对象，本 skill 只操作后三层；数量关系固定为 **1 甲程 : N 练习册 : N 练习 : N 题目**：

| 层级 | 英文 / 接口 | 说明 | 数量关系 |
|------|-------------|------|----------|
| 甲程 | learning track | 用户创建的大主题容器；本 skill **只读取、不创建** | 1 个甲程含多个练习册 |
| 练习册 | exercise collection | 甲程内的**主题分组容器**，**只分组、本身不放题** | 1 个练习册含多个练习 |
| 练习 | exercise | **一次 `exercises add` 调用创建一个练习** = 一组题目（3–100 道，默认 10–15）；是 App 里可单独打开、一次练完的单元，拥有自己的 `title`、`difficultyLevel` 和**一条可命名的知识主线** | 1 个练习含多道题目 |
| 题目 | question | 练习内的单题（`questions[]`） | — |

**记忆锚点**：练习册是**书架上的一层**，练习是**架上的一本小册子**，题目是**小册子里的一页**。

### 两个必须避免的层级错误

- ❌ **把「练习册」当成「练习」**：一次提交里堆进横跨多个主题的十几道题，得到一个「像一整册」的巨型练习。正确做法：**一个练习只覆盖一条知识主线**；主题多就拆成同一练习册下的**多个练习**（多发几次 `exercises add`）。
- ❌ **把「一个练习」当成「整个练习册」**：用户说「给这个练习册出题」时，**默认不是只出一个练习**。先把材料按主题切成 N 条主线，**先输出「练习册 → 练习清单」规划**（每个练习：标题 + 一句话主线 + 预计题量），与用户对齐后再逐个 `exercises add`。

开始前必须完整阅读：

- `references/exercise-json-contract.md`
- 涉及图片、图表、事实性数字或需要外部资料时，再完整阅读 `references/image-grounding-and-review.md`

## 强制前置步骤：确认甲程 + 练习册

写题前先确认登录：运行 `pracmocli --env prod auth status`，或以环境变量 `PRACMO_API_KEY` 提供 Key。未登录时提示用户运行 `pracmocli --env prod auth login --agent <agent-id>`（或到 `https://www.pracmo.com/app/api-key` 获取 Key）；不要让用户把 Key 发到聊天里。`pracmocli` 安装/升级到最新版：`npm install -g @pracmo/pracmo-cli@latest --registry=https://registry.npmjs.org`（无 Python/Pillow/oss2 依赖）。

排障前置：
- 跨环境（prod/pre/global）API Key **不通用**：`invalid API key` 时先 `pracmocli --env prod doctor` 看 `baseUrl`。

调用 `GET /open/v1/learning-tracks?state=active&pageSize=100`；用户给了名称时同时传 `keyword`。也可使用：

```bash
pracmocli --env prod tracks list "甲程关键词"
```

甲程选择规则：

1. 只有一个明确匹配项时使用它，并在创建前告诉用户甲程名称。
2. 有多个合理匹配项时列出标题和 `trackId`，让用户选择；不要猜。
3. 没有 active 甲程，或搜索结果为空且不存在其他合理候选时，停止并原样提示：

```text
没有找到可用的存量甲程。请先到练成手机端创建甲程，创建后告诉我，我就能读取到并继续添加练习。
```

不得创建甲程，也不得调用任何 import、`with-exercise` 或甲程创建接口。用户明确要求“新建甲程”时同样使用上面的手机端提示。

选定甲程后必须调用 `GET /open/v1/learning-tracks/:trackId/exercise-collections`，或使用：

```bash
pracmocli --env prod collections list <trackId>
```

练习册选择规则：

1. 只依据响应中的 `isDefault` 识别系统默认册，不按“未分类”等显示名称猜测。
2. 如果列表里只有系统默认册，可以自动选中它；在创建前仍要把甲程与练习册名称一起告诉用户。
3. 🔴 STOP：只要存在任意命名练习册，就必须列出候选并让用户明确选择，不要根据练习主题自行推断，用户确认前不得继续创建。默认册仍是可选项。
4. 重名练习册使用描述和 `collectionId` 消歧；最终只使用 API 返回的真实 ID，不得根据名称构造 ID。
5. 🛑 列表正在加载、加载失败、为空或选择不明确时停止，不得通过省略 `collectionId` 静默回退默认册。

用户也可以选择在已确认的甲程内新建练习册。先确认一条完整目的地，例如：

```text
甲程 + 练习册：通用 AI 使用入门与进阶 / AI 协作闯关（将新建）
```

这一次确认同时授权选择甲程、选择或创建练习册以及随后提交已审阅的练习，不需要为创建练习册单独二次确认。若用户只要求草案、设计或预览，不得调用任何写接口；新练习册也等到用户授权实际创建时再创建。

> 练习册是**多练习的容器**：本次先放 1 个练习即可，后续同类主题继续 `exercises add` 到同一个册子。**不要**为了「把多个主题一次装进去」而把题目都塞进一个练习——主题多就多发几次 `exercises add`。

新建练习册请求包含名称、可选描述和稳定的 `clientRequestId`：

```json
{
  "name": "AI 协作闯关",
  "description": "从提问到决策的进阶练习",
  "clientRequestId": "collection-20260827-ai-collab-v1"
}
```

实际创建时调用 `POST /open/v1/learning-tracks/:trackId/exercise-collections`，或使用：

```bash
pracmocli --env prod validate collection output/<slug>/collection.json   # 提交前先校验
pracmocli --env prod collections create <trackId> output/<slug>/collection.json
```

以创建响应中的 `collectionId` 作为后续练习目的地。网络超时或结果未知时，以同一个 `clientRequestId` 和完全相同的 JSON 重试；用户修改名称或描述后，这是新意图，必须生成新的 ID。

## 资料取证与出题

- **每个练习**生成 3–100 道完整可作答题目；默认 10–15 道，除非用户指定。（题量按「一个练习」计，不是整个练习册；多主题要拆成多个练习分别提交。）
- 支持单选、多选、判断、简答；每题包含 1–4 的 Bloom 层级、知识点和可测命题，每个选项包含答案标记和针对该选项的解析。
- 先读用户给出的材料。事实性内容不足时，主动检索并实际打开高质量来源；优先一手资料、官方文档、标准、原始数据和同行评审论文。
- 不得依赖模型参数记忆来断言事实、数字、原话、时效状态或专业关系。搜索摘要只能用于定位来源，不能作为唯一证据。
- 题干、答案、逐选项解析以及图片中的事实都必须能追溯到实际读取的材料；无法找到可靠依据时删去该命题、改成不带事实断言的题，或向用户索取材料。
- 题干与逐选项解析须面向 App 用户自包含，不能依赖 Agent 上下文或本地路径。
- 🛑 用户只要求“先看看”时，先输出或保存草稿并停止，不调用写接口。

## 知识密度与内容依据（硬要求）

一组题目必须让用户学到**具体知识**，而不是练「怎么思考」。本节每一条都与图片门禁同级：任何一条不满足，都不得交付，也不得创建。

- **一条可命名的知识主线**：**每个练习（不是整个练习册）**围绕一条真实的、能命名的知识主线组织（例如「一克钠约等于二点五克食盐」）。写完先自问：用户做完能不能用一句话说出自己学到了什么？说不出，这就是空洞内容；一条主线装不下全部材料，就拆成同一练习册下的多个练习。
- **禁止用元认知操练冒充知识**：把「观察与评价的区别」「记录怎么写」「提问技巧」「先想再答」这类方法题当作一整包的内容，是最典型的空洞练习。方法只能用来承载知识，不能替代知识本身。
- **六问分工**：**同一个练习的题组**建议依次覆盖：先猜（多数人会答错的判断）→ 机制（为什么会这样）→ 数字或换算（可以算一遍）→ 常见误区（流行说法错在哪）→ 换场景迁移 → 一句话带走（能复述、能教别人）。同一个考点不要用同义改写凑满题数。
- **知识点双覆盖（概念 × Bloom）**：每个知识点（`concept`）在本练习内至少被 **2 道题**考核，且这 2 道要**跨 ≥2 个 Bloom 层级**、**不是同义改写**。详见下方「知识点覆盖硬规则」。
- **干扰项必须是真实误解**：错误选项要来自「很多人真的会这么想」，并且让答错的人知道自己错在哪。禁止一眼就能排除的稻草人（例如把「立刻换掉全部家具」写成错误项），也禁止用夸张、荒谬或与题设无关的选项凑数。
- **可复述的锚点**：每组至少给一个数字、换算、机制或命名概念，写在题干或解析里。解析除了说明对错，还要补一句能记住的结论。
- **不靠猎奇与焦虑**：不用夸张、绝对化、恐吓式表达制造吸引力；健康、金融、法律等内容只给一般信息与判断方法，不做个体化建议或承诺。
- **内容要能独立开始**：题设、必要背景、对话与数字都由 AI 生成并放在练习内，不要求用户先找材料。

### 知识点覆盖硬规则（概念 × Bloom 双覆盖）

判定目标：练习做完且**全部答对**时，**每个知识点都应至少被成功检测 2 次**——单次答对可能是蒙对，不足以判定掌握。

- **知识点粒度**：`concept` 必须是**原子知识点**——能用一句话说清、且互不重叠的可测命题。过粗（如「OBS 音频」）会让「≥2 题」失去意义；过细（如某个具体 dB 数值）会让题量爆炸。
- **唯一归属**：每道题**只归属一个** `concept`（`concept` 字段即该题知识点）。禁止一题挂多个知识点，否则覆盖计数会虚高。
- **每点 ≥2 题**：同一 `concept` 在本练习内至少出现 2 次。
- **跨层且非改写**：同一 `concept` 的这 2 道题必须**跨 ≥2 个 Bloom 层级**（如 1 记忆/理解 + 3 应用/迁移），且**不是同义改写**——这与「不要用同义改写凑题数」一致。
- **抗蒙对**：同一 `concept` 的 2 道题中**最多一道是判断题/二选一**（蒙对率约 50%）。
- **题量与知识点预算**：一个练习建议 **5–7 个 `concept`**（10–15 题 ÷ 2）；知识点更多时，**拆成同一练习册下的多个练习**，不要在一个练习里堆知识点或凑题。
- **有效下限**：契约下限是 3 题。本规则只看知识点数：**单个知识点最少 2 题且跨 ≥2 层**即可满足；要覆盖多个知识点时按「2 题/点」递增（2 个知识点 ≥4 题）。`pracmocli validate exercise` 只强制「每个知识点 ≥2 题、跨 ≥2 个 Bloom 层级」，**知识点数量与覆盖面由你在规划阶段保证**。

交付时必须附**知识点覆盖表**（与事实台账一同交付）：

| concept | 题号 | bloomLevel | 一句话可测命题 |
|---------|------|-----------|----------------|
| … | 1, 6 | 1, 3 | … |

🛑 自检门禁（任一不满足即不得交付、不得创建）：逐 `concept` 计数 ≥2；每个 `concept` 的题目**跨 ≥2 个 Bloom 层级**；**不存在只被考 1 次的知识点**；**不存在同时归属多个 `concept` 的题**。（前两项已由 `pracmocli validate exercise` 强制，跑不过即退出码 6。）

### 事实依据台账

事实性断言（数字、换算、机制、机构结论、日期、人物原话、专业关系）必须逐条落到**实际打开过的来源**上，而不是模型印象。

- 每条断言登记：来源 URL、原文摘录、适用边界，并对应到具体题号；台账随内容一起交付。
- 搜索摘要、转载、二手复述和模型参数记忆都不能作为唯一依据；搜索只用于定位来源，找到后必须实际打开。
- 找不到可靠来源时只有三条退路：删掉该断言、改成不带事实断言的题，或者向用户索取材料。不得用「研究表明」这类无法追溯的措辞蒙混。
- 时效性内容（价格、行情、政策、模型版本、工具清单、排名）默认不写；确需写入时以实际打开的一手页面为准，并写清核对日期。
- 交付前逐条自检：每组有一条命名主线；六题之间没有同义改写；每个错误选项都是真实误解；至少有一个可复述锚点；所有事实断言都在台账里有出处；没有无法取证却保留的断言；每个 `concept` 被考 ≥2 次且跨 ≥2 个 Bloom 层级（见「知识点覆盖硬规则」）。

## 选项级解析硬合同

解析只写在 `options[].explanation`，题目对象不得包含解析字段。每个 option 都必须有非空解析，包括错误选项；解析要直接说明这个选项为什么成立或不成立，不能只复述选项、只给正确项写解析，或用一段通用文字复制到所有选项。

- 单选、判断：恰好一个 option 的 `isCorrect` 为 `true`，每个 option 分别解释正确或错误的依据。
- 多选：至少两个 option 的 `isCorrect` 为 `true`，每个 option 分别解释为什么应选或不应选。
- 简答：`options` 中有且只有一个参考答案 option，`content` 是可判定的参考答案，`isCorrect` 固定为 `true`，`explanation` 写评分要点、成立边界和常见遗漏。

```json
{
  "questionType": "single_choice",
  "questionContent": "哪一种处理更合适？",
  "options": [
    {
      "content": "先核实关键信息再行动",
      "isCorrect": true,
      "explanation": "该选项先验证事实，能降低基于错误前提行动的风险。"
    },
    {
      "content": "立即按第一印象行动",
      "isCorrect": false,
      "explanation": "该选项跳过事实核验，第一印象不足以支持当前决策。"
    }
  ]
}
```

请求基础格式：

```json
{
  "schemaVersion": "pracmo-track-exercise@v1",
  "clientRequestId": "exercise-20260823-stable-id",
  "exercise": {
    "title": "练习标题",
    "collectionId": "collection_xxx",
    "userRequest": "练习目标",
    "difficultyLevel": 2,
    "questions": []
  }
}
```

创建接口暂不接受 `accessMode`、`createShare`，请求中不要携带；内容后续如需公开，另行走公开内容流程。

> 顶层 `exercise` 对象就代表**一个练习**：请求体里没有「一个练习册里塞多个练习」的结构。要往同一练习册再加一个练习，就**再发一次 `exercises add`**（各自独立的 `clientRequestId` 与 JSON）。

## 图片创作包

图片不是装饰。只有当它承载观察、比较、空间关系、流程、数据读取或辨认任务时才添加；纯装饰图应省略。

图片还必须具有可信的现实依据，只允许两种来源模式：

- `web_downloaded`：从实际打开的网页下载，登记原始 URL、资源 ID、许可和下载文件 SHA-256。
- `real_scene_generated`：按照真实场景生成，登记生成方法和场景依据。整张完整成图必须由图片生成工具直接产出。

生成图默认禁止本地排版：不得用 Pillow、Canvas、SVG、HTML/CSS、截图拼贴、后期贴字、透视合成或任何其它代码把文字、数字、UI、人物、背景或图形排到生成图上。只允许不改变可见内容的压缩、格式转换、元数据清理和透明通道处理。图片中的文字、数字、关系、姿态或真实性不合格时，整图重新生成；只有用户明确要求本地排版或合成时才能例外，并在 manifest 与交付说明中记录。

图片生成连续失败或长时间无进展时停止重试（同一图不得超过 3 次尝试），向用户报告进展并给出选项：更换来源模式、调整场景描述、或稍后重试。

禁止用扁平卡片、占位框、低保真线框图冒充真实场景。手机画面应使用中性手机界面，不出现厂商 logo、型号、刘海、灵动岛、摄像头孔、实体按键或可识别的第三方 App 品牌。无法同时做到真实、清楚、可验证时，宁可不使用图片。

在最终上传前，用两个文件创作：

- `exercise.authoring.json`：保持最终 API 结构，在题干或选项 Markdown 中用 `asset://<assetId>` 临时占位。
- `exercise-images.json`：按 `pracmo-exercise-images@v1` 记录来源、逐条事实、预期可见文字、逻辑关系、使用位置、许可和严格审阅结果。
  每个 asset 还需 `sourceType`（与 resources 同一套取值）；`web_downloaded` 另需顶层 `sourceUrl` 与 `resourceId`（指向已登记的该图片来源资源）。缺字段会在 `images validate` 阶段被拒，先补齐再跑门禁。

> `exercise.authoring.json` 与 `exercise-images.json` 都**只对应一个练习**（不是整个练习册）；同一练习册下的多个练习，各自准备一份 authoring/manifest，分别提交。

示例：

```markdown
观察图示：![注意力缓存流程](asset://kv-cache-flow)
```

先把原图放入 `source-assets/`，再压缩到独立审阅目录：

```bash
pracmocli --env prod images compress \
  --manifest output/<slug>/exercise-images.json \
  -o output/<slug>/reviewed/exercise-images.json \
  output/<slug>/exercise.authoring.json
```

压缩会删除旧的 `review`（压缩后必须针对实际文件重新审阅）。CLI 内置全部能力，无需 Python/Pillow/oss2 依赖。

> 命令中的 flag 都写在位置参数**之前**。CLI 也兼容另一种顺序，但这一形式最不容易出错，请照抄。

## 图片正确性硬门禁

对 `reviewed/assets/` 中每张实际图片逐像素查看，逐项与证据清单和来源比较。OCR、程序检查和视觉模型只能辅助，不能替代完整人工式复核。至少确认：

1. 所有标题、标签、正文、符号、拼写和语言都准确、无乱码、无截断。
2. 所有数字、单位、比例、坐标轴、图例、日期、小数点和正负号与来源一致。
3. 箭头方向、因果、顺序、包含关系、空间位置、颜色映射和流程分支逻辑正确。
4. 图片、题干、选项、正确答案和逐选项解析互相一致；遮住答案后独立作答一次，正确答案唯一或符合题型定义。
5. 图片不直接泄露答案，干扰项仍合理，手机端缩放后文字可读，关键内容不依赖难以区分的颜色。
6. 检索图或改绘图的来源、许可和事实声明完整；事实图必须逐条引用资源 ID。
7. 场景的布局、光线、透视、设备操作和界面密度符合现实，不是示意卡片伪装成截图。
8. 手机界面保持设备中立；姓名、手机号、账号、订单号、地址、链接、二维码、银行卡和可识别品牌均不存在，或是明确登记且不可路由的虚构值。
9. 图片反映客观知识时，逐项核对数字、文字、状态和逻辑；任何无法从来源确认的内容都要删除或撤图。

将每项真实结果写入 manifest 的 `review`。有任何不确定、看不清、来源冲突或逻辑歧义时，修图后从头复核。🛑 任何一项未通过都不得创建。

复核后运行硬校验：

```bash
pracmocli --env prod images validate \
  --stage reviewed \
  --manifest output/<slug>/reviewed/exercise-images.json \
  output/<slug>/exercise.authoring.json
```

## 上传与最终化

只有 reviewed 校验通过后才能上传。下面的命令会经 CLI 使用当前账号的 `practiceAssets` 前缀 OSS 直传、重新下载并校验上传内容哈希，再把所有 `asset://` 替换成 HTTPS URL；内部证据清单不会进入 API 请求。不得绕过最终化命令手工拼 URL：

```bash
pracmocli --env prod images finalize \
  --manifest output/<slug>/reviewed/exercise-images.json \
  -o output/<slug>/exercise.json \
  output/<slug>/exercise.authoring.json

pracmocli --env prod images validate --stage finalized output/<slug>/exercise.json
```

最终 JSON 不得含本地路径、`asset://`、`file://`、base64 图片或不安全 URL。图片只允许 HTTPS Markdown URL。

## 创建

🛑 创建前逐项确认：目标甲程与练习册来自本次会话刚读取或刚创建的响应、所有适用门禁已通过、用户已授权实际创建——任一不满足立即停止，不创建。

用户要求实际创建、目标甲程和练习册都明确且所有适用门禁通过时：

```bash
pracmocli --env prod exercises add <trackId> output/<slug>/exercise.json
```

这会调用 `POST /open/v1/learning-tracks/:trackId/exercises`。`trackId` 和 `exercise.collectionId` 都只能来自刚读取或刚创建的 API 响应，不可臆造或从别人的分享内容复制。无图片时也应以 `--stage finalized` 校验最终请求。

成功响应必须包含实际 `collection` 摘要。核对其中的 `collectionId` 与目标一致；如果练习册在确认后已删除、停用、越权或不属于该甲程，重新读取列表并让用户重新确认，不得自动切换到默认册或其他同名册。

## 原位替换既有题目图片

只替换既有题目的图片时，不得重新创建练习或用全量同步接口覆盖题目。先保存更新前快照，再为每张图片准备：

```json
{
  "schemaVersion": "pracmo-question-image-replace@v1",
  "clientRequestId": "replace-image-stable-id",
  "expectedOldUrl": "https://.../material/<accountId>/practice-assets/old.png",
  "newUrl": "https://.../material/<accountId>/practice-assets/new.png"
}
```

使用 `pracmocli --env prod exercises image-replace <trackId> <exerciseId> <questionId> <json-file>`（提交前可先 `pracmocli --env prod validate replace-image <json-file>`）。服务端只允许同一可信 OSS host、当前账户的 `practiceAssets` 前缀，并以旧 URL 恰好出现一次作为乐观锁；只修改指定题目的图片 URL并递增练习版本，不重建题目或选项。同一请求重试保持相同 ID 和 JSON；回滚使用新的稳定 ID 反向替换。

多张图片逐项维护台账并回读。必须确认 exerciseId、questionId、optionId、题型、题干非图片文字、选项、正确答案、逐选项解析、顺序、计划和概念关联均未改变。旧图片需保留，以兼容进行中 play 的冻结投影。

## 幂等与反馈

- 同一份内容重试必须保持相同 `clientRequestId` 和 JSON。
- 相同 ID 换内容会返回冲突；内容实质修改后生成新 ID。
- 超时后先用相同请求重试，不要换 ID 制造重复练习。写命令默认 HTTP 超时 120s（`PRACMO_HTTP_TIMEOUT_SECONDS`），`exercises add` 实测可能 1–5 分钟，**建议提交循环里设 `PRACMO_HTTP_TIMEOUT_SECONDS=300`**；退出码 4 时后端可能已建好，重试命中幂等在响应里能看到 **`reusedExisting: true`** 并返回同一 `exerciseId`。
- 成功后报告甲程标题、`trackId`、练习册名称、`collectionId`、练习标题、`exerciseId`、题目数和图片数，并说明内容归用户所有、后续可自行推进公开。
- 甲程不存在、已结束或不属于 API Key 用户时停止；不要自动换到其他甲程。

## 红线（绝不做）

- 创建甲程，或调用任何甲程创建/`import`/`with-exercise` 接口。
- 用模型参数记忆、搜索摘要或未实际打开的转载充当事实依据。
- 对生成图做本地排版/合成（用户明确要求时除外并记录）。
- 为通过校验虚填 `review`，或跳过 compress → 复核 → validate 流程。
- 绕过 `images finalize` 手工拼 URL；省略 `collectionId` 静默回退默认册。
- 从公开详情反推答案；在门禁未通过时执行创建。
- 让一个练习横跨多条知识主线，或把一个练习册的多主题内容压进单个练习（违反「一练习一主线」的层级约束）。
- 让某个知识点在练习里只被考 1 次，或同一知识点的多题全部落在同一个 Bloom 层级／互为同义改写（违反「知识点覆盖硬规则」）。

## 退出码与恢复动作

写操作默认**不自动重试**。提交前可用 `--dry-run` 只做本地结构校验、不发请求。

| 码 | 含义 | 恢复动作 |
|----|------|----------|
| 0 | 成功 | 解析 stdout JSON |
| 1 | 参数/用法错误 | 查看 `pracmocli help` 后修正命令；不要改 JSON 内容 |
| 2 | 未登录/凭证失效 | 引导用户 `pracmocli --env prod auth login --agent <agent-id>`（或到 `https://www.pracmo.com/app/api-key` 取 Key）；不要让用户把 Key 发到聊天里 |
| 3 | 业务错误（后端 4xx 非冲突） | 按 stderr 错误信息处理；甲程/练习册越权或已删除时重新读取列表让用户重新确认 |
| 4 | 网络/超时 | **用相同 `clientRequestId` 与完全相同的 JSON 重试**，不得生成新 ID |
| 5 | 冲突（409 幂等冲突） | 内容未改 → 核对此前结果；内容已实质修改 → 生成新 `clientRequestId` |
| 6 | 本地门禁未过（校验失败） | 修图/改题干后**重新完整校验**；**不得创建** |

> `images validate` 的输出里带 `stage` 字段。**🛑 若 `stage` 与你要的阶段不一致，说明参数没被正确接受**——放行带 `asset://` 的请求会造成不可逆后果，必须停下来检查命令。

## 版本要求

请使用**最新版** CLI（历史版本的已知问题均已修复，以最新版为准）：

```bash
npm install -g @pracmo/pracmo-cli@latest --registry=https://registry.npmjs.org
```

命令与退出码速查见 `references/cli-commands.md`；回读审计、同区内换环境/换账号重提、公开内容与源包的关系见 `references/read-back-and-migration.md`。
