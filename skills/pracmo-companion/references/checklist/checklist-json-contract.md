# 甲程清单 JSON 合同

Skill 保存本类型的新私有练法时，按[投稿预填资料](../publication-metadata.md)补齐 `publicationMetadata` 的适合谁、分类及标签；封面可选。不改变 API 对旧客户端的兼容性。

顶层只允许 `schemaVersion`、`clientRequestId`、`checklist`。版本固定为 `pracmo-track-checklist@v1`。

`clientRequestId` 长 8–64，只使用字母、数字、点、下划线、短横线，首字符为字母或数字。同一内容重试保持不变。

清单必填：`checklist.title`。可选：`checklist.scene`、`checklist.whenToUse`、`checklist.description`。`title` 不超过 200 个字符，`scene` 不超过 500，`whenToUse` 不超过 1000，`description` 不超过 2000。

`checklist.items` 包含 1–30 个清单项。每项必填 `title`（不超过 255 个字符，同一清单内不得重复）；可选 `isRequired`、`groupTitle`、`groupOrder`、`sortOrder`、`blocks`。未提供 `sortOrder` 时服务端按输入顺序以 1000 间隔补全。

每项最多 8 个 block。每个 block 使用 `{"blockType":"text","payload":{"text":"核对标准"}}` 这样的结构。文本、图片地址和链接字段放在 `payload` 对象内。`blockType` 只允许三种：

| blockType | payload 必填 | 说明 |
|-----------|--------------|------|
| `text` | `text`（不超过 2000 个字符） | 判断标准或口径说明 |
| `image` | `url` | 创作阶段为 `asset://<assetId>`，最终请求必须是带 host 的绝对 HTTPS URL；可选 `caption`（不超过 200 个字符） |
| `link` | `url` | 必须是带 host 的绝对 HTTPS URL；可选 `title`（不超过 200 个字符） |

`image` 的 payload **不得**携带 `privateObjectId`：开放 API 无法建立私有对象绑定，图片一律走最终化后的 HTTPS 地址。

图片内部来源和审阅信息保存在独立 `pracmo-checklist-images@v1` manifest，不发送给 Server。最终 checklist JSON 禁止 `assetId`、manifest、`asset://`、`file://`、data URL 或本地路径。

不得携带 accountId、trackId、`isTemplate`、`sourceType`、`sourceRefId`、分享/公开/审核状态、运行记录或打卡数据。Server 从 URL 和 API Key 绑定 owner 与 active 甲程，固定来源为 `manual`，并固定为可核对的清单内容（`is_template=0`）。
