# 为私人对象保存投稿预填信息

在保存新练习册、行动、清单或具名见闻集时，用户希望日后公开，或已确认补齐资料时，可随同一次私人创建提交可选的 `publicationMetadata`。App 打开投稿表单时带入，用户可以修改或清空。示例由用户在投稿时处理。

- 练习册、见闻集的新建请求把它放在根对象。行动和清单分别放在 `action`、`checklist` 内。
- 根据这份内容写一句「适合谁」，描述人群的起点、困难或目标，最多 255 字。可推荐 2–4 个具体标签，最多 8 个，每个最多 30 字。
## 选择分类

起草每类对象时用同一个 `AGENT_ID` 查询远程目录。取成功响应中该类型的完整列表，替换本次工作的本地候选列表，按远程 `code` 提交。远程新增、删除、改名都以该次响应为准。成功返回空列表时省略分类。类别不明确时也可省略。

```bash
pracmocli --env prod --agent "$AGENT_ID" publication-metadata categories workbook
# 其他支持的类型是 action、checklist、explore-collection
```

远程不可用时，以下内置列表可用于起草。远程恢复后按其最新列表重选。如正式提交时仍无法核对，省略 `category` 并告知用户。服务端拒绝已变化的分类时，刷新该类型列表后再处理被拒绝的请求。

| 对象类型 | 本地默认分类 |
| --- | --- |
| 练习册、行动、见闻集 | `habit` 习惯养成、`reading` 阅读、`fitness` 健康运动、`skill` 实用技能、`other` 其他 |
| 清单 | `travel` 出行、`home` 居家、`work` 工作、`creation` 创作、`learning` 学习、`family` 家庭、`health` 健康、`other` 其他 |

```json
{
  "publicationMetadata": {
    "audience": "会读英文材料，想练习用一句话概括主旨的人",
    "category": "skill",
    "tags": ["英文阅读", "主旨概括"]
  }
}
```

## 准备封面

先按[练场封面模块](practice-cover.md)生成或复用用户指定图片，压缩、审阅并经授权上传。只有模块确认匿名回读后的 `coverUrl` 才能原样写入 `publicationMetadata.coverUrl`。将实际提交的 JSON、已审字节和原始请求 ID 一并保留，创建成功后回读。往已有集合追加练习或见闻时沿用既有封面和投稿资料。见闻正文与单条视频原站封面不使用本模块。

## 更新已有对象

按甲程目录确认唯一目标，取真实对象 ID。类型为 `workbook`、`action`、`checklist` 或 `explore-collection`。先回读现有资料。

```bash
pracmocli --env prod --agent "$AGENT_ID" publication-metadata get "$TRACK_ID" "$KIND" "$SOURCE_ID"
pracmocli --env prod --agent "$AGENT_ID" publication-metadata update "$TRACK_ID" "$KIND" "$SOURCE_ID" patch.json --dry-run
pracmocli --env prod --agent "$AGENT_ID" publication-metadata update "$TRACK_ID" "$KIND" "$SOURCE_ID" patch.json
```

换封面走[模块的换图参数](practice-cover.md#经授权上传并回读)：先回读目标；CLI 上传、验证公读、写入并回读核对 URL。使用已获准复用的账号封面，或单独修改适合谁、分类和标签时，用 `update`。文件根对象只写要调整的 `coverUrl`、`audience`、`category`、`tags`。省略的字段保持原值。用户要求清除时，对前三个字段提交空字符串，对标签提交空数组。分类变更仍须查最新目录。

更新或回执未知时，用 `get` 核对字段后才决定是否续作。换图重试沿用原文件及请求 ID。已成功的对象不重复创建，投稿状态由 App 的正式投稿流程管理。
