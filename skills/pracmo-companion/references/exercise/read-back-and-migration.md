# 练习回读与重提

从提交回执取真实 `exerciseId`，检查 `collection.collectionId` 与目标一致。通过同一宿主的本地凭证回读练习、题量与解析。回读最多返回 100 道题，覆盖单组练习的上限。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" exercises get "$EXERCISE_ID"
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" exercises questions "$EXERCISE_ID"
```

回读的题目级 `question.explanation` 由逐选项解析动态组合，`options[].explanation` 不出现在读接口。客观题每项形如 `- **A** √/× 该选项解析`，各项之间用空行连接。简答题显示参考答案选项的解析。

先核对返回题数与本地题数，再按题目顺序逐一核对题型、题干、选项内容、正确标记、Bloom 层级与图片 URL。用本地逐选项解析生成上述显示文本，再比较题目解析。替换图片时按模块保存并比较修改前后的题目快照。若回执已成功但读取失败，保留 ID 并重试读取。

## 国内账号之间重提

- 在目标账号下重新确认甲程和练习册，使用目标账号返回的真实 ID。为这次提交使用新 `clientRequestId`。只有恢复同账号、同目标的同一请求时才复用原 ID 与原 JSON。
- 将图片重新最终化到目标账号的 `practiceAssets` 前缀。恢复旧 manifest 时补齐真实的 `sourceType`，可选值为 `primary`、`official`、`standard`、`peer_reviewed`、`reputable_secondary`。
- 源字节不变时可复用已审阅素材。重传前核对 SHA-256，在 `assets[].review.notes` 记录复核并更新 `reviewedAt`，继续按图片合同校验。
- 公开详情仅提供预览，缺少完整答案和解析。重新提交历史内容时，以有权限的 finalized 源包或完整审阅记录为准。

## 回读学练来源

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" exercises sources "$TRACK_ID" "$EXERCISE_ID"
```

按 `studyOrigin` 核对见闻或资料本身，按 `studySources[].revisionId` 核对用于出题的固定资料版本。如果某项的 `canOpen` 为 false，保留原关联并提示该来源当前不可打开。固定版资料使用 `materials get` 带原 `--revision` 回读。只有来源身份实际写入并读回后，才告诉用户练习已关联。

## 回读实际作答

先从甲程练习目录找 `playStatus=ongoing` 的组，使用响应中的 `ongoingRecordId`。需核对已完成结果时，从甲程近期活动的 `exercise.completed`、`targetType=exercise_completion` 条目取得 `targetId`。用户提供明确的记录 ID 时也可读取。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" exercises record "$RECORD_ID"
```

核对 `exerciseId`、`recordId` 与作答状态。使用实际记录中的答对题数、总题数、跳过题和当前位置。如找不到记录，或不能确认记录属于当前讨论的练习，保留未知。把单次练习结果和已确认阶段分开表述。

## 核对练习组回执

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" exercises lookup "$TRACK_ID" "$CLIENT_REQUEST_ID"
```

收到 `succeeded` 时，使用实际 `exerciseId` 和返回的 App 入口。按甲程目录核对归册，再回读题目及来源。收到 `gone` 时报告原练习当前不可用。收到 `not_found` 时先检查该甲程的练习目录，编制早于当前回执机制或已被删除的练习也可能查不到回执。保留原请求和未知状态，由用户确认是否重新提交。

