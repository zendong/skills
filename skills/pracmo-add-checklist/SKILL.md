---
name: pracmo-add-checklist
display_name: 练成清单
description: "在用户已有的练成甲程中创建可反复核对的清单内容，包括出发前/就诊前/交付前的关键事项对照清单，以及带文字/图片 block 的逐项说明。用户说创建清单、核对清单、检查清单、别漏东西、出发前要核对什么时使用。必须读取并选择 API Key 用户的存量甲程；不得创建甲程。清单图片必须经过可靠来源取证、与清单项一致性审阅、账号内上传和 HTTPS 最终化。"
description_zh: "在用户已有的甲程中创建可反复核对的清单内容：可明确打钩的关键事项、分组与必核项，并支持图片取证、审阅与上传。"
category: productivity
version: 0.1.0
author: 练成（evertrain）
user-invocable: true
---

# Pracmo Add Checklist

在用户选定的存量甲程中创建清单内容。内容创建后归用户所有，后续如需公开可在公开内容流程中继续推进；这个 skill 不创建甲程，也不含公开清单投稿/审核操作。

开始前完整阅读 `references/checklist-json-contract.md`。涉及图片、事实性物品位置/证照样式/步骤说明或安全相关内容时，再完整阅读 `references/checklist-image-grounding-and-review.md`。

## 强制前置：读取并选择甲程

调用 `GET /open/v1/learning-tracks?state=active&pageSize=100`（用 `pracmocli --env prod tracks list`）；`pracmocli` 安装：`npm install -g @pracmo/pracmo-cli`（无 Python/Pillow/oss2 依赖）。先确认登录：`pracmocli --env prod auth status`，或以环境变量 `PRACMO_API_KEY` 提供 Key。未登录时提示用户运行 `pracmocli --env prod auth login --agent <agent-id>`（或到 `https://www.pracmo.com/app/api-key` 获取 Key）；不要让用户把 Key 发到聊天里。

```bash
pracmocli --env prod tracks list "甲程关键词"
```

只有一个明确匹配项时使用，并在创建前说明甲程名称。🔴 STOP：多个合理匹配项时列出标题和 `trackId` 请用户选择，不要猜，用户确认前不得继续。没有 active 甲程时停止并原样提示：

```text
没有找到可用的存量甲程。请先到练成手机端创建甲程，创建后告诉我，我就能读取到并继续添加清单。
```

不得创建甲程。用户要求新建甲程时也只提示手机端创建。

## 设计清单

这个 skill 只创建**清单内容**（`is_template` 固定为 false，创建后不可变），也就是可以直接开始核对、可反复核对并留下历史的清单。清单模板不在本 skill 范围内。

- 清单是**关键事项的核对表**，不是待办清单、不是排期与提醒、不是一件事的完整步骤拆解。工作本身由用户完成，清单只负责盯住容易遗漏的关键项。
- 一条清单项就是**一个可以明确打钩的判断句**：做完能回答"是/否"，例如「证件已放进随身包」。写不出判断句的条目不要写进清单。
- 条目要**少而关键**：通常 5–12 项，上限 30 项。项数越多越没人看完；宁可少一项，也不要把可以现场判断的事写成清单项。
- 只保留**漏了有实际代价**的项。漏了没代价的项属于清单疲劳，删掉。
- 项标题不超过 255 个字符，全部清单项标题不得重复（服务端会拒绝重复标题）。
- **必核项要克制**：`isRequired=true` 表示这次必须给出结论。必核项过多等于没有重点，通常不超过全部项的一半。
- 一张清单只服务**一个明确的场合**：用 `scene` 写清适用场景、用 `whenToUse` 写清建议使用时机（在哪个暂停点开始核对），用 `description` 写清这张清单能防住什么遗漏。三者合起来让用户知道"什么时候该打开它"。
- 只有确实需要分段（例如"出门前 / 到机场后"）时才用 `groupTitle` 分组；默认扁平。
- 不要生成账号、甲程归属、来源、模板标记、分享、投稿、审核状态、运行记录或任何打卡数据。

最小完整请求（无图片）：

```json
{
  "schemaVersion": "pracmo-track-checklist@v1",
  "clientRequestId": "checklist-20260925-flight-prep",
  "checklist": {
    "title": "带父母第一次坐飞机",
    "scene": "出发前",
    "whenToUse": "出门前一晚与到机场前",
    "description": "防住证件、行李与值机相关的关键遗漏",
    "items": [
      {
        "title": "证件与登机牌已放进随身包",
        "isRequired": true,
        "blocks": [{ "blockType": "text", "payload": { "text": "不要放进托运行李" } }]
      },
      { "title": "充电宝已放进随身行李" },
      { "title": "已确认值机柜台与登机口" }
    ]
  }
}
```

## 内容产出与依据（硬要求）

本节与设计清单、图片门禁同级：任何一条不满足，都不得交付，也不得创建。

- **每条都要能当场打钩**：用户看完能明确说"这条我确认了"或"这条还没做"。凡是只能让人"留意一下""多想想"的条目，改写成可确认的判断句，或者删掉。
- **不写动作指令**：清单不指挥用户怎么做（"先登录网站再打印"是步骤，不是核对项）。留下的是结果状态，不是操作过程。
- **判断标准写进 block**：当一条判断句需要说明"怎样才算做到了"，用该项的 `text` block 写清判断口径（例如"充电宝额定能量不超过 100Wh"），不要把标准塞进标题。
- **事实性内容必须有依据**：数字、限量、时限、机构规定、证照要求、专业关系必须来自用户材料或**实际打开过的可靠资料**。优先官方规定、正式标准、承运方/主办方一手说明；不得依赖模型参数记忆。搜索摘要只能定位资料，不能作为唯一证据。无法确认时删去该断言、降低为非事实表达，或向用户索取资料。
- **能长期用下去**：清单要可反复核对并有变化空间，不是一次性任务；不要写入会很快过期的价格、促销、临时政策。确需写入时效性内容时，以实际打开的一手页面为准并写清核对日期。
- **分场景不重叠**：同一张清单里不要出现两条互相蕴含或互相矛盾的条目（例如"护照在包里"与"证件都带齐"）。服务端体检会把这类问题标为重复或矛盾。
- **安全边界具体**：健康、用药、出行安全类内容只给一般性核对项与提醒，不做个体化建议，不承诺结果；涉及就医、用药、法律等专业判断时，清单只提示"是否已咨询专业人士"，不代替专业结论。

## 图片创作包

图片只在能说明**物品位置、证照样式、外观特征或步骤对照**时使用，不添加纯装饰图。

图片只允许网页原图下载或真实场景生成。生成图的整张完整成图必须由图片生成工具直接产出，默认禁止本地排版：不得用 Pillow、Canvas、SVG、HTML/CSS、截图拼贴、后期贴字、透视合成或代码绘图把物品、文字、数字、箭头或背景排到图上。只允许不改变可见内容的压缩、格式转换、元数据清理和透明通道处理。出现错字、错数字、错误物品、误导性位置或不真实时，整图重新生成；只有用户明确要求本地排版或合成时才可例外并记录。

图片生成连续失败或长时间无进展时停止重试（同一图不得超过 3 次尝试），向用户报告进展并给出选项：更换来源模式、调整场景描述、或稍后重试。

用两个文件创作：

- `checklist.authoring.json`：保持最终 API 结构，image block 的 `payload.url` 临时使用 `asset://<assetId>`。
- `checklist-images.json`：使用 `pracmo-checklist-images@v1`，记录来源、事实、精确文字/数字、物品关系、block 位置、许可和审阅。

```json
{
  "blockType": "image",
  "payload": {
    "url": "asset://baggage-tag",
    "caption": "行李牌应挂在提手处"
  }
}
```

先压缩到独立审阅目录：

```bash
pracmocli --env prod images compress \
  --manifest output/<slug>/checklist-images.json \
  -o output/<slug>/reviewed/checklist-images.json \
  output/<slug>/checklist.authoring.json
```

压缩会清除旧 `review`。必须打开 `reviewed/assets/` 中的实际文件重新检查，并把实际 SHA-256 写入 `review.reviewedSha256`。

## 图片与一致性硬门禁

逐图与来源、caption、清单项标题、判断标准 block 比较：

1. 逐字核对图片文字、标签、符号、数字、单位、限量与时限。
2. 核对物品位置、朝向、接口方向、颜色特征与先后顺序，不得镜像或反转造成误导。
3. 图片与该项的 caption、判断句、判断标准必须一致，不得给未列为清单项的结论配图。
4. 核对安全提示、禁忌与风险说明；不得把需要专业确认的事项表现为可自行判定。
5. 检查裁切、高亮或箭头是否造成误导，手机端缩放后是否仍清楚。
6. 来源与许可完整；事实图中的 claims、数值和关系均可追溯。

OCR 和视觉模型只能辅助，不能代替逐项比较。任何不确定、来源冲突、物品歧义或安全问题都必须先修正并重新审阅。🛑 任何一项未通过都不得创建。

```bash
pracmocli --env prod images validate \
  --stage reviewed \
  --type checklist \
  --manifest output/<slug>/reviewed/checklist-images.json \
  output/<slug>/checklist.authoring.json
```

## 图片上传与最终化

reviewed 校验通过后运行：

```bash
pracmocli --env prod images finalize \
  --manifest output/<slug>/reviewed/checklist-images.json \
  --type checklist \
  -o output/<slug>/checklist.json \
  output/<slug>/checklist.authoring.json

pracmocli --env prod images validate --stage finalized --type checklist output/<slug>/checklist.json
```

最终化使用 `clientRequestId + assetId + reviewedSha256` 构造确定性键，上传到本人 `practiceAssets` 前缀，重新下载比较哈希，再把 `asset://` 替换为 HTTPS `payload.url`。CLI 内置全部能力，无需 Python/Pillow/oss2 依赖，不得绕过最终化命令。

无 image block 的清单跳过压缩、审阅与最终化：直接写 `output/<slug>/checklist.json`（不经过 `checklist.authoring.json`），用同一命令校验通过后即可创建：

```bash
pracmocli --env prod images validate --stage finalized --type checklist output/<slug>/checklist.json
```

创建失败或超时后重用同一份 `checklist.json`；不要重新最终化、改变 URL 或请求 ID。`checklist-images.finalized.json` 是续传台账，不得发送给清单 API。

## 创建

🛑 创建前逐项确认：目标甲程来自本次会话刚读取的 active 列表、所有适用门禁已通过、用户已授权实际创建——任一不满足立即停止，不创建。

```bash
pracmocli --env prod checklists add <trackId> output/<slug>/checklist.json
```

这会调用 `POST /open/v1/learning-tracks/:trackId/checklists`。`trackId` 必须来自当前 API Key 刚读取到的 active 甲程。创建的清单是**可核对**的清单内容，用户可在练成 App「甲程详情 → 清单」里直接开始核对。本 skill 不含公开清单投稿/审核操作。

## 幂等与反馈

- 同一内容重试保持相同 `clientRequestId` 和最终 JSON；相同 ID 换内容会冲突。
- 🛑 用户只要求草稿时保存/展示草稿并停止，不上传、不调用创建接口。
- 成功后报告甲程、`trackId`、清单标题、`checklistId`、项数与必核项数、图片数；内容归用户所有、后续可自行推进公开。
- **创建完成后的固定提醒**：告知用户清单已在「<甲程名>」中创建，可到练成 App「甲程详情 → 清单」打开并开始核对；清单可反复核对，每次核对都会留下独立历史。
- 甲程不存在、已结束或不属于当前用户时停止；不要自动改投其他甲程。

## 红线（绝不做）

- 创建甲程，或调用任何甲程创建/导入接口。
- 创建清单模板、公开投稿，或调用分享/审核/导入接口。
- 把待办、排期、提醒或完整任务拆解写成清单，或写入无法当场打钩的条目。
- 用模型参数记忆、搜索摘要或未实际打开的转载充当事实依据。
- 对生成图做本地排版/合成（用户明确要求时除外并记录）。
- 为通过校验虚填 `review` 字段，或跳过 compress → 审阅 → validate 流程。
- 绕过 `images finalize` 手工拼 URL；重试时更换 `clientRequestId` 或修改 JSON。
- 在门禁未通过或用户未授权时执行创建。

## 退出码与恢复动作

写操作默认**不自动重试**。提交前可用 `--dry-run` 只做本地结构校验、不发请求。

| 码 | 含义 | 恢复动作 |
|----|------|----------|
| 0 | 成功 | 解析 stdout JSON |
| 1 | 参数/用法错误 | 查看 `pracmocli help` 后修正命令；不要改 JSON 内容 |
| 2 | 未登录/凭证失效 | 引导用户 `pracmocli --env prod auth login --agent <agent-id>`（或到 `https://www.pracmo.com/app/api-key` 取 Key） |
| 3 | 业务错误（后端 4xx 非冲突） | 按 stderr 错误信息处理；重复标题、项数超限或甲程越权时修正内容或重新读取列表让用户确认 |
| 4 | 网络/超时 | **用相同 `clientRequestId` 与完全相同的 JSON 重试**，不得生成新 ID |
| 5 | 冲突（409 幂等冲突） | 内容未改 → 核对此前结果；内容已实质修改 → 生成新 `clientRequestId` |
| 6 | 本地门禁未过（校验失败） | 修图或改清单项后**重新完整校验**；**不得创建** |

> 清单的图片流水线**必须带 `--type checklist`**。省略它会拿练习的校验器去校验清单 JSON，
> 表现为 `request top-level keys must be exactly schemaVersion, clientRequestId, exercise`。
> 另外请确认校验输出里的 `stage` 与 `type` 与预期一致——门禁放行错误阶段会造成不可逆后果。

命令速查见 `references/cli-commands.md`。