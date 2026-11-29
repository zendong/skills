# 清单图片取证与严格审阅

本规范适用于 `checklist.items[].blocks[]` 的 image block。图片的价值是准确说明物品位置、证照样式、外观特征或步骤对照，不是装饰。

## 来源优先级

1. 用户提供且实际读取的原始资料。
2. 官方规定、正式标准、承运方/主办方/发证机构的一手说明。
3. 专业组织、公共机构或厂商官方资料。
4. 能链接回一手证据的可靠二手材料。

搜索摘要、无出处转载、社交媒体内容和模型参数记忆不能作为唯一证据。证照样式、限量、时限、安全或法律相关内容属于高风险事实；来源不足或相互冲突时停止，不编造通用结论。

## Manifest 合同

顶层使用 `pracmo-checklist-images@v1`，`clientRequestId` 与 checklist 一致，并包含 `resources`、`assets`。每个 resource 记录唯一 `resourceId`、`title`、`publisher`、HTTPS `url`、`sourceType`、`retrievedAt` 以及 `version` 或 `publishedAt`。`sourceType` 仅允许 `primary`、`official`、`standard`、`peer_reviewed`、`reputable_secondary`。

每个 asset：

```json
{
  "assetId": "baggage-tag",
  "localPath": "assets/baggage-tag.png",
  "altText": "行李牌挂在提手处",
  "factuality": "factual",
  "provenance": "generated_from_sources",
  "sourceMode": "real_scene_generated",
  "sourceDetails": {
    "generationMethod": "使用图片生成工具直接生成整张完整成图",
    "resourceIds": ["r1"],
    "wholeImageGenerated": true,
    "localLayoutApplied": false
  },
  "license": "original",
  "claims": [{"claimId": "claim-1", "text": "图片完整表达的事实", "resourceIds": ["r1"]}],
  "expectedVisibleText": [],
  "containsNumbers": false,
  "expectedValues": [],
  "expectedRelations": [{"subject": "行李牌", "relation": "挂在", "object": "提手处", "notes": "需与清单项一致"}],
  "usedBy": [{"itemIndex": 1, "blockIndex": 0}],
  "review": {}
}
```

图片包含证照、限量或时限数字时将 `containsNumbers` 设为 true，并在 `expectedValues` 为每个值登记 `label`、精确 `displayValue`、可选 `unit` 和 `resourceIds`，不得抽查数字。本地路径必须是 manifest 目录内的相对路径；禁止绝对路径、`..` 和指向目录外的 symlink。

## 制作边界

- `web_downloaded` 登记原始 HTTPS URL、下载 SHA-256、资源 ID 和许可；`real_scene_generated` 登记生成方法、资源 ID、`wholeImageGenerated: true` 与 `localLayoutApplied: false`。
- 生成图默认禁止本地排版：不得用 Pillow、Canvas、SVG、HTML/CSS、截图拼贴、后期贴字、透视合成或代码绘图改变可见内容，也不得把生图底图与物品、证照、标签、箭头或背景二次组合。
- 只允许不改变可见内容的压缩、格式转换、元数据清理和透明通道处理。除非用户明确要求本地排版/合成，否则任何错字、错数字、错误物品位置、错误朝向、安全问题或不真实都必须整图重新生成。

## 审阅

必须打开压缩后的最终待上传文件，放大并逐项比较：文字、标签与数字；物品、部件、接口方向与位置；箭头、镜像与步骤顺序；与 caption、清单项判断句、判断标准 block 的一致性；安全提示与禁忌；手机可读性与压缩伪影。

通过后写入：

```json
{
  "sourceVerified": true,
  "pixelInspected": true,
  "textVerified": true,
  "numbersVerified": true,
  "itemConsistencyVerified": true,
  "mobileReadabilityVerified": true,
  "misleadingCueChecked": true,
  "reviewedSha256": "压缩后文件的 64 位小写 SHA-256",
  "reviewedAt": "ISO-8601",
  "notes": "具体记录物品位置、关系、安全条件与清单项一致性核对结果"
}
```

不得为了通过脚本虚填 true。图片变化后 SHA 会失配，必须重新审阅。