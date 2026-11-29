# 见闻与来源

见闻围绕一个知识点、观察或来源组织，便于用户回到甲程继续阅读。手工正文可以整理用户的观察或已核实的材料。URL 或视频来源先区分实际读取的正文或字幕与可核实的元信息。正文、时间点、逐段结论与事实性题目都需要原始证据。只有元信息时，保存来源和可核实的简短介绍，并说明取材缺口。收藏和打开都不能证明内容已看完。

要检索多条 B 站视频、网页或图像并组成专题时，先照[专题采集](curation.md)备料。

## 确定私人见闻集

按[甲程与授权](../track-reading.md)确认当前账号和 active 甲程，再查询其私人见闻集。以返回的名称、描述和真实 `collectionId` 确认目标；重名时让用户选择。通过 `isDefault` 识别系统项。系统项尚未持久化时可显式使用 `default`。

```bash
pracmocli --env prod --agent "$AGENT_ID" explore-collections list "$TRACK_ID"
pracmocli --env prod --agent "$AGENT_ID" explores list "$TRACK_ID" --collection-id "$COLLECTION_ID" --keyword "$KEYWORD" --limit 20
```

需要继续翻页时，沿用原集合、筛选条件并带 `--cursor "$NEXT_CURSOR"`。若用户要追加，继续用现有 ID。已有内容可复用时先回读验证。查不到用户指定的集，或保存时目标失效，保留草案并重新核对目的地。

用户授权创建新集时，按[请求合同](explore-json-contract.md)保留独立的 `collection.json` 和请求 ID。创建响应丢失时先查回执，拿到真实集合 ID 再投递。

```bash
pracmocli --env prod --agent "$AGENT_ID" explore-collections create "$TRACK_ID" "$DRAFT_DIR/collection.json" --dry-run
pracmocli --env prod --agent "$AGENT_ID" explore-collections create "$TRACK_ID" "$DRAFT_DIR/collection.json"
pracmocli --env prod --agent "$AGENT_ID" explore-collections lookup "$TRACK_ID" "$COLLECTION_REQUEST_ID"
```

## 移动已有见闻

用 `explores get` 取得原 `exploreId` 和当前 `collectionId`。每条见闻只归一个集。如果已经在目标集，直接复用。如果在别的集，只在用户明确要求归集或移动后执行，写 `move.json`，例如 `{"fromCollectionId":"ORIGINAL_ID","collectionId":"TARGET_ID"}`。用回读到的真实原集 ID，旧见闻返回 `default` 时沿用该值。移动保留见闻 ID、内容版本、阅读记录和配套练习。

```bash
pracmocli --env prod --agent "$AGENT_ID" explores move "$TRACK_ID" "$EXPLORE_ID" "$DRAFT_DIR/move.json"
```

响应有 `changed` 和实际目标集。结果未知时先 `explores get` 核对归属。已在目标集就交接原见闻，仍在预期原集才允许重试原文件，归属变化时与用户核对，保留其最新改动。

## 准备资料和见闻草案

- `authored` 用于手工正文。按用户确认的内容写文本和可靠的 HTTPS 链接，可引用当前账号拥有的固定资料版本。
- `source_import` 用于网页或视频导入。将来源、原站介绍、可选固定资料引用及独立备注分开提交。已核实的 B 站 BV 号与分 P 可按后端支持情况嵌入，其他情况保留来源链接。
- 取得真实正文或字幕后，且用户已授权保存时，先独立准备资料。相同规范化来源、标题和正文返回同一个固定版本。正文变化时重新准备，为后续的新见闻使用新回执。旧见闻按原版本回读。
- 只有链接或元信息时，省略 `materialRef`，也省略准备资料的步骤。资料正在处理时如实报告状态。失败时保留原回执，使用资料的恢复流程，避免在不知情的情况下替换引用版本。

```bash
pracmocli --env prod --agent "$AGENT_ID" materials prepare "$DRAFT_DIR/material.json" --dry-run
pracmocli --env prod --agent "$AGENT_ID" materials prepare "$DRAFT_DIR/material.json"
pracmocli --env prod --agent "$AGENT_ID" materials get "$MATERIAL_ID" --revision "$PREPARED_REVISION_ID"
```

固定版本 ID 取 `data.preparedRevisionId`。以它和 `data.material.id` 构造见闻的 `materialRef`，并保持来源 URL 一致。

## 提交、回读和恢复

按[请求合同](explore-json-contract.md)准备每一条 `explore.json`。每条内容使用独立且稳定的请求 ID，保存最终准备提交的 JSON。用户只要草案时到本地校验为止。CLI 可在本地检查目的地、来源字段、分 P、块和固定版引用的形状。实际提交时由服务端核对归属与具体资源。

```bash
pracmocli --env prod --agent "$AGENT_ID" explores add "$TRACK_ID" "$DRAFT_DIR/explore.json" --dry-run
pracmocli --env prod --agent "$AGENT_ID" explores add "$TRACK_ID" "$DRAFT_DIR/explore.json"
pracmocli --env prod --agent "$AGENT_ID" explores get "$TRACK_ID" "$EXPLORE_ID"
```

对照 `trackId`、实际 `collectionId`、`exploreId`、标题、来源 URL、块顺序和引用的 `revisionId`。确认后按项记录结果，交接服务端返回的 `appDeepLink` 和实际标题。宿主无法打开时，给出「练成 App → 甲程详情 → 见闻集 → 目标集」。`lastOpenedAt` 只说明打开过，`readConfirmedAt` 表示用户主动确认看过当前版本。没有可信播放位置时保持未知。区分已保存、复用、失败与结果未知。

```bash
pracmocli --env prod --agent "$AGENT_ID" explores lookup "$TRACK_ID" "$REQUEST_ID"
```

- 结果未知时查回执。返回 `succeeded` 就用真实 ID 回读，返回 `not_found` 才用同一 ID 和完全相同的文件重试。返回 `gone` 记录已删除。
- 明确失败时先处理具体问题。内容或目的地需要修改时，记录原失败，并为确认后的新内容生成新请求 ID。
- 批次里已有回执的条目保留其结果，继续处理失败或未知的条目。再次追加前读原集，按原集合 ID 提交本次新增项。以服务端 `created` 回执区分新增和重放，最终核对集合计数和成员顺序。

## 查看配套练习

```bash
pracmocli --env prod --agent "$AGENT_ID" explores practices "$TRACK_ID" "$EXPLORE_ID" --limit 20
```

响应有 `nextCursor` 时按同一见闻用 `--cursor "$NEXT_CURSOR"` 继续查询。核对服务端提供的真实题数、进行中或已完成状态，有合适内容时给出已有练习。查不到合适配套时，用户明确要求补题后再执行[练习流程](../exercise/workflow.md)，使用本见闻的最新 `sourceFingerprint`。正文取不到时说明证据缺口。
