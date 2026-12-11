---
name: pracmo-companion
description: "查询练成 App 的甲程目标、当前与关注阶段、近期进展和待续练习。把 B 站视频、公开网页、资料或对话收集成私人见闻集与见闻，也可创建练习册、练习、行动和清单，更新私人对象的封面与投稿资料。用户说练成搭子、甲程学到哪、搜素材或链接存成见闻集、在练成里出题、加行动或清单时使用。"
metadata:
  author: evertrain
  version: "0.2.14"
  cli_min_version: "0.1.14"
---

# 练成搭子

围绕用户在练成 App 的存量甲程理解目标、接续已有内容，或按明确要求创建私人内容。用户显式调用本 Skill 或请求带有练成语境时才使用。普通的聊天出题、待办和旅行清单可以直接在对话内完成。

## 连接与选择甲程

先运行 `pracmocli version`，本 Skill 需要 CLI 0.1.14 或更新版本。缺少 CLI 或版本较低时按[授权与甲程读取](references/track-reading.md)更新。公开版只连接练成国内生产 API `https://apis.pracmo.com/open/v1`。认证、读取、写入与回读均将该地址显式传给 CLI，避免宿主覆盖。凭证由每位用户在自己的宿主授权。

按[授权与甲程读取](references/track-reading.md)确定宿主本身的稳定 `AGENT_ID`，后续读取、上传、提交与回读均使用同一个标识。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" auth status
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" auth login
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" tracks list "甲程关键词"
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" tracks get "$TRACK_ID"
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" tracks context "$TRACK_ID"
```

只有需要授权时才运行 `auth login`。用户确认后运行 `auth status` 领取凭证。直接指定甲程 ID 时也须以当前账号读详情、校验归属，私人新建须使用 active 甲程。分页核对候选。多个合理匹配时让用户挑选，没有可用甲程时提示用户先在练成 App 创建。

## 先分清内容依据

用户说「按这份材料生成」时，以实际读取的用户材料为准，包括用户指定的文件、正文、视频、网页或甲程资料。不得自动去全网补写、把外部说法混入材料或将私有内容送进外部搜索。材料不全就缩小范围、标出缺口或请用户补充；用户明确要求补充或核验时才查外部资料，并单独标记来源、冲突和判断。不用热度门槛淘汰用户指定材料。若要把指定链接保存成原站视频见闻，仍按该平台的字段和权限要求做，不因标题或链接可见就假装已读正文。

用户委托「帮我找好内容」时走[全网专题发现与选材](references/explore/curation.md)，搜索用于发现，原文与可靠证据才用于取舍。适用于在此基础上继续生成见闻集、练习册、行动和清单。

宿主 Web 检索或 fetch 被拒、读不到公开内容，或 `pracmocli` 的外部来源读取失败时，立即按[公开检索回退](references/explore/retrieval-tools.md)启用 Agent Reach。已有就直接用，缺失就在当前可安装依赖的 Agent 环境中安装后继续。用户指定公开链接时，回退先读取同一来源，其他来源仍按用户委托范围查找。

## 按意图选择工作流

| 用户意图 | 读取与执行 |
| --- | --- |
| 查进展、接着看或练、想知道下一步 | 读取有界上下文，接续时按需核对目录及原作答记录。按[接续与建议](references/recommendations.md)说明依据、复用项和缺口。 |
| 针对材料或对话出题、加练习册、替换既有题目的图片 | 读[练习与练习册](references/exercise/workflow.md)，确认练习册归属，按知识主线拆分练习与题目。 |
| 做一次或持续执行的行动，包括小璞准备、轻阅读、快问答、跟练 | 读[行动](references/action/workflow.md)，明确完成标准、时间安排和内容形式。 |
| 在特定时刻核对关键项 | 读[清单](references/checklist/workflow.md)，生成判断句和必要的分组、必核项。 |
| 检索 B 站等平台素材，按主题做成具名见闻集 | 读[专题采集](references/explore/curation.md)，先核对甲程目的、已有内容及原站证据，然后按项保存、回读并核对成员。 |
| 整理一条知识、观察或来源为见闻 | 读[见闻与来源](references/explore/workflow.md)，查询目标甲程的见闻集。按用户要求复用原见闻、移动到指定集，或追加带真实来源的私人见闻。正文可独立保存为固定版本资料。按回执回读和恢复。 |
| 给已有见闻补完整字幕 | 先回读原见闻的 ID、版本、BV 和分 P，再按[补写字幕正文](references/explore/workflow.md#补写已有见闻的字幕正文)操作。 |
| 为已有练习册、行动、清单或见闻集换封面，或修改投稿资料 | 先按[更新已有对象](references/publication-metadata.md#更新已有对象)回读目标；新封面交给[练场封面模块](references/practice-cover.md)。 |
| 把计划中选中的内容放进去 | 只打开选中项对应的模块，共用已确认的甲程和来源，逐项核对保存目的地。 |

明确的直接创建请求只读必要的甲程与目的地信息。寻找可复用的内容时，按[类型查询甲程目录](references/track-reading.md#按类型查已有内容)。围绕甲程选材或安排内容时，先读目标、关注阶段、近期进展和匹配目录。依赖阶段的提交前复读 `basis.goalPathFingerprint`。将 `missing`、`unavailable`、`not_loaded` 视为未知（unknown），将 `truncated` 视为部分记录。没有作答、阅读或核对的真实记录时，保留未知。

## 草案、提交和回执

创建并保存**私有**练习册、行动、清单或具名见闻集时，按[投稿预填资料](references/publication-metadata.md)预检并随同一请求写入适合谁、分类、标签，创建后回读；不等公开投稿才补。分类从同一环境的当期目录选；取不到有效分类时照预填指南处理，不伪造。封面可选。用户明确要求生图且当前环境有能力时优先生图；其余模板优先，但 Agent 可按内容[自由设计](references/practice-cover.md#自由设计不需要模板-id)。封面统一压缩、预览，经用户授权后用 CLI 上传并回读。

**B 站见闻的提交门槛：** 自主选材只收录点赞数严格大于 1000 的视频，同时记录收藏数。逐条核实同一视频的真实 UP 主显示名和原站 HTTPS 封面，并写入 `sourceMetadata.author` 与 `sourceMetadata.coverUrl`。任一字段缺失或无法核实，暂不提交该条。优先用 `pracmocli explores subtitles` 读取同一分 P 的原站字幕。有可读且可保存的完整字幕时，按[字幕正文规则](references/explore/workflow.md#读取-b-站字幕并生成正文块)将正文逐字写入视频下方的文字块，最多 50,000 个 Unicode 字符。完整合集整体通过精选检查时，用同一 UP 主的上传版本按原讲次收录。单条和批量收录均适用。

1. 查询、建议与草案只读。创建练习册、上传图片、准备资料或正式提交均须有相应的实际创建授权。
2. 用户明确要求创建，且内容范围、归属与容器均明确时，可直接执行。出现歧义、换甲程或扩大写入范围时，确认变化部分。先完成模块的来源核对、本地校验与图片审阅，再执行获授权的上传和提交。
3. 按[提交回执与恢复](references/read-back-and-recovery.md)维护每项结果。每项请求使用稳定的请求 ID，网络结果未知时保留原文件，恢复只处理未完成项。确认保存后，在用户可见答复中用 Markdown 链接显示「在练成 App 打开」，按[打开已保存的对象](references/read-back-and-recovery.md#打开已保存的对象)交接。内部字段、ID、原始状态和工具回执仅用于核对，不写入用户可见答复。
4. 所有内容归属当前账号。练习、行动和清单按私人内容保存。不创建甲程，不投稿、分享或代用户作答、执行行动与核对，不把新增内容写成学习进展或阶段变更。
5. 任何类型的行动确认创建成功后，在用户可见的答复中按[行动当前状态](references/action/workflow.md#幂等与反馈)交接。通过回执找回时先回读行动。只有当前为「已暂停」才提示手动恢复，并说明恢复后才会按计划安排打卡、按提醒设置发送通知。其他状态按证据用自然语言报告。不要替用户恢复。

## 限额和联系练成

账号的创建额度由服务端决定。收到业务错误时，读 CLI 的完整错误码、消息和结构化 `data`，用服务端实际返回的 `limit`、`remaining`、`resetAt` 解释当前限制。保留草案和请求 ID，按回执规则确认结果后再决定是否重试。

服务端限额详情有 `isMember` 时，以同一授权账号的返回为准。会员与非会员的实际创建额度以服务端返回为准。服务端明确给出 `membershipUpgradeHelps: true` 且 `isMember: false`，或鉴权后的业务响应明确返回 `VIP_REQUIRED` 时，可以提示在练成 App 查看会员权益并升级。会员已达额度时，按实际重置时间交接。若会员状态或升级效果未返回，让用户在 App 查看当前账号权益，别把所有限额解释成会员限制。

用户需要了解产品或打开官方入口时提供[练成官网](https://www.pracmo.com)。遇到需要练成团队协助的账号、授权或异常限制问题时，按需提供 `contact@pracmo.com`。
