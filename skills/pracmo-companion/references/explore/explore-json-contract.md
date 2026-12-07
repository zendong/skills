# 私人见闻、见闻集与来源资料的请求合同

见闻与见闻集创建都需要 `clientRequestId`。它为 8–64 位，首字符为字母或数字，其余允许字母、数字、点、短横线与下划线。同一个 ID 只用于恢复原请求。改用同一个 ID 提交不同内容会返回冲突。

## 创建具名见闻集

`POST /open/v1/learning-tracks/:trackId/explore-collections`

```json
{
  "clientRequestId": "explore-collection-reading-01",
  "name": "公共政策入门",
  "description": "本阶段的相关阅读"
}
```

`name` 最长 30 字，`description` 最长 300 字。封面统一按投稿预填合同写入 `publicationMetadata.coverUrl`，旧的顶层 `coverUrl` 也必须符合相同 OSS 路径规则。以响应中的 `collectionId` 继续。 `GET .../explore-collections/requests/:clientRequestId` 查询回执。集合内阅读目录使用 `GET .../explores?collectionId=...&keyword=...&limit=20&cursor=...`，其中标题筛选和游标可省略。

Skill 保存本类型的新私有练法时，按[投稿预填资料](../publication-metadata.md)补齐 `publicationMetadata` 的适合谁、分类及标签；封面可选。不改变 API 对旧客户端的兼容性。

## 来源导入见闻

`POST /open/v1/learning-tracks/:trackId/explores`

```json
{
  "schemaVersion": "pracmo-track-explore@v1",
  "clientRequestId": "explore-reading-source-01",
  "explore": {
    "contentMode": "source_import",
    "collectionId": "id-from-collection-list",
    "sourceMetadata": {
      "schemaVersion": 1,
      "sourceKind": "webpage",
      "sourceUrl": "https://example.org/source",
      "title": "实际页面标题",
      "description": "可核实的原站介绍"
    },
    "materialRef": {
      "materialId": "123",
      "revisionId": "prepared-revision-id"
    },
    "userNote": "用户备注或明确标注的推荐理由"
  }
}
```

- `collectionId` 必填。接受查询所得 ID，系统默认集也接受显式 `default`。回执中的 `collectionId` 为实际保存位置。
- 来源类型为 `webpage` 或 `video`，URL 必须使用 HTTPS。可选 `canonicalUrl` 必须与来源平台匹配。B 站规范链接须保留实际 BV 号和分 P。服务器清除统计参数并保留业务参数及定位。
- `explore.title` 可覆盖见闻标题，最多 255 字，`userNote` 最多 20,000 字。其他来源的简介、作者、发布日期和封面按已核实的信息填写。**B 站视频的 `sourceMetadata.author`（UP 主显示名）和 `sourceMetadata.coverUrl`（同一 BV 的可访问原站 HTTPS 封面）是本 Skill 的必填要求**，即使 API 通用 schema 允许缺省。服务端在嵌入可用时将它们映射到 `config.uploaderName` 和 `config.coverUrl`；封面同时用于见闻列表。
- `materialRef` 可以省略。提供时用当前账号自有的资料 ID（十进制字符串）和固定版本 ID。资料版本的来源 URL 必须与见闻采用的规范化 URL 一致。
- 服务器按来源、介绍、可选资料引用、可选备注排序。来源模式直接使用 `sourceMetadata` 计算介绍和封面。

## B 站字幕正文

运行 `pracmocli explores subtitles "$BILIBILI_URL"`。有正文时返回 `status: "ready"`、同分 P 的 `sourceMetadata` 和如下扁平文字块。将时间清理后的原文按段落保留，整个 `text` 最多 50,000 个 Unicode 字符，包含所有换行。

```json
{"type":"text","text":"字幕第一段\n\n字幕第二段"}
```

单视频用 `contentMode: "source_import"`，将有权限保存且未截断的 `block.text` 原样写进 `explore.sourceBody`，并传入对应的 `sourceMetadata`。通过[公开检索回退](retrieval-tools.md)取得了可核验的完整原字幕时，也用本文字字段，元数据应仍能定位原视频的 BV 和分 P。超过正文上限时按[字幕正文规则](workflow.md#读取-b-站字幕并生成正文块)记为待补。同时携带 `collectionId`，可另带 `title` 和 `userNote`。`sourceBody` 只接受可定位到实际 BV 和分 P 的 B 站视频，和 `materialRef` 二选一。回读顺序为视频来源、字幕文字（`role: "body"`）、可选原站介绍、可选备注。

```json
{
  "schemaVersion": "pracmo-track-explore@v1",
  "clientRequestId": "video-subtitle-01",
  "explore": {
    "contentMode": "source_import",
    "collectionId": "id-from-collection-list",
    "sourceMetadata": {
      "schemaVersion": 1,
      "sourceKind": "video",
      "sourceUrl": "https://www.bilibili.com/video/BV1uT4u6CE1D?p=1",
      "title": "实际视频标题",
      "author": "实际 UP 主显示名",
      "coverUrl": "https://i0.hdslb.com/bfs/archive/原站封面.jpg"
    },
    "sourceBody": "字幕第一段\n\n字幕第二段",
    "userNote": "独立的用户备注"
  }
}
```

多视频用 `authored` 时，将相同格式的 `text` 块紧接对应的 `video_embed` 放入 `blocks`。块字段平铺，`text` 不混入介绍、作者、总结和时间轴。字幕未取到时只保存已核实的来源，不写空字幕块。

### 原地补写正文

`PATCH /open/v1/learning-tracks/:trackId/explores/:exploreId/source-body`

```json
{
  "expectedVersion": 1,
  "sourceUrl": "https://www.bilibili.com/video/BV1uT4u6CE1D?p=1",
  "sourceBody": "原样保存的完整字幕"
}
```

`sourceUrl` 的 BV 和分 P 须匹配已保存的首个来源。操作复用原有见闻，保留其他块。相同正文重试返回当前版本，改写时按当前版本检查并发编辑。

## 手工见闻

同一路径使用下列 `authored` 请求。手工块为平铺 JSON，每条见闻最多 50 块。链接、图片、封面等外部 URL 使用 HTTPS。

| 类型 | 写入字段与用途 |
| --- | --- |
| `text` | `text` 使用 Markdown，适合独立解释、示例、观察提示。 |
| `link` | `url`、可选 `title`、`caption`。链接原站或更多读物。 |
| `image` | `url` 指向可直接读取的 HTTPS 图像，可选 `caption`。有外部图片时说明作者及许可。 |
| `video_embed` | 收录单个视频优先使用来源导入。手工卡片只嵌入服务端允许且已核实身份的视频，使用 `url`、可选 `title`、`caption`、`durationSeconds` 和受支持的 `config`。B 站手工嵌入仍必须提供可核实的 `config.uploaderName` 和 `config.coverUrl`。 |
| `reference` | `refType: "material"`、`refId` 为真实资料 ID 字符串、`revisionId` 为已回读的固定版本。文件须先通过宿主支持的资料入口保存。 |

用不同块承载不同信息。单条外部来源采用 `source_import`，让服务端统一组装；多源比较或手工观察卡采用 `authored`，按阅读顺序摆放。

```json
{
  "schemaVersion": "pracmo-track-explore@v1",
  "clientRequestId": "explore-authored-01",
  "explore": {
    "contentMode": "authored",
    "collectionId": "id-from-collection-list",
    "title": "用户的观察",
    "blocks": [
      {"type": "text", "text": "已经核对过的观察正文"}
    ]
  }
}
```

## 固定资料版本

`POST /open/v1/material/prepare` 使用 `freezeSource: true`。网页用 `url`，已验证的 B 站视频用 `bilibili`。以下是请求结构，提交时正文应为已取得的原文或字幕 Markdown。

```json
{
  "freezeSource": true,
  "type": "url",
  "sourceMetadata": {
    "schemaVersion": 1,
    "sourceKind": "webpage",
    "sourceUrl": "https://example.org/source",
    "title": "实际页面标题"
  },
  "contentMd": "实际取得的正文 Markdown"
}
```

响应包括 `material`、`preparedRevisionId`、`processingStatus` 和 `reused`。用 `GET /open/v1/material/:id?revisionId=...` 回读指定版本。资料准备只保存资料。将其归入见闻需要另行提交见闻草案。
