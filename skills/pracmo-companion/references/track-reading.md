# 授权与甲程读取

本包面向练成国内账号，使用 `--env prod` 和 API 地址 `https://apis.pracmo.com/open/v1`。最低 CLI 版本为 0.1.14。该版本的本地预检支持超过 30 项的清单和超过 20 阶的跟练。跟练的实际账号额度由服务端校验。使用官方 npm registry 安装，安装后核对 `pracmocli version`。

```bash
npm install -g @pracmo/pracmo-cli --registry=https://registry.npmjs.org/
pracmocli version
```

执行前可用 `pracmocli help` 核对命令。CLI 已识别命令但服务端尚未提供对应能力时，记录实际响应，继续可验证的只读查询与草案准备。

## 宿主授权

1. 优先采用当前宿主已配置的 `PRACMO_AGENT_ID`。首次接入时使用宿主或集成方指定的稳定小写标识，之后复用同一值。一个宿主内的不同会话、设备与 Skill 共用这个标识。无法明确宿主标识时先确认，勿借用其他 Agent 的标识。把该值设为下列示例中的 `AGENT_ID`。
2. 运行 `auth status`。尚未登录时运行 `auth login`，把生成的练成 HTTPS 授权链接给用户。用户在对应 Agent 的网页确认账号与授权后，使用同一标识运行 `auth status` 领取凭证。状态仍为 `pending` 时沿用现有授权链接。
   - `auth status` 对当前凭证做服务端只读校验，只有校验通过才显示已连接。`invalid` 表示凭证未获授权，可重新授权。`unavailable` 表示暂时无法验证，待连接恢复后再检查。
3. 使用手动集成时，用户可在 `https://www.pracmo.com/app/agents/<agent-id>/api-key` 登录、生成并查看 Key，由宿主的安全配置注入 `PRACMO_AGENT_API_KEY`。一对凭证与标识一起配置。对话、草案、命令参数与日志均不得包含 Key。
4. 对联网命令始终显式使用 `--env prod` 并固定 `--base https://apis.pracmo.com/open/v1`，不让本地环境变量更换目的地。遇到凭证错误可用下列自检核对 `baseUrl`，已撤销的 Key 需重新授权。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" doctor
```

## 甲程、目的地与阶段

- 按关键词缩小范围，按响应的分页信息继续读取。读取成功且只有一个明确匹配时使用它，在保存前告知用户甲程名称。存在多个合理候选时列出名称与真实 ID 给用户选择。没有可用的 active 甲程时提示先在手机端创建或选择甲程。
- 用户直接给出 ID 时用当前凭证读取详情。写入路径要求 active 甲程，练习还需要按模块规则核验练习册。基础读取失败、归属不符或容器消失时停在该项并复核。
- 本次确定的甲程 ID 写作 `TRACK_ID`。每项内容的本地产物目录写作 `DRAFT_DIR`。替换示例变量后再运行相关命令。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" tracks list "甲程关键词" --page 2 --page-size 20
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" tracks context "$TRACK_ID" --days 14
```

上下文的 `quality` 标出各分区的可用性。已完成练习事件可用作完成事实，推断掌握水平时仍需具体作答证据。缺少手机端回写的数据保持未知。返回的 `basis.goalPathFingerprint` 作为本次建议的阶段依据，在相关内容提交前应复读并重新核对。

- `path.currentState` 是已确认的位置，`path.focusState` 是下一关注阶段，`path.targetState` 是目标。只有 `evaluations.accepted` 中的阶段评估已定稿。`pendingConfirmationCount` 只用来说明待确认数量。具体标准缺少充分证据时保留不确定性。
- `progress.metrics` 按 `progress.days` 和 UTC `progress.asOf` 统计已记录的练习完成、行动期完成和清单核对完成。只有 `quality.progressMetrics=ready` 才可以报告计数；0 表示观察窗口内没有相应服务端记录。历史无可靠归属的活动可能不在统计内。近期条目有 `eventId`、`targetId` 和 `origin`，可核验的服务端事实来自 `live` 或 `backfill`。
- 涉及阶段的提交缺少 `basis`，或接口提示上下文已变化时，重新读取后核对建议依据，再决定是否提交。

## 按类型查已有内容

按当前计划需要查询相应类型，`--kind` 接受 `explore`、`exercise`、`action`、`checklist`、`material`。可按标题筛选。响应有 `nextCursor` 时保持原条件并追加 `--cursor "$NEXT_CURSOR"`。以返回的 `objectId` 和实际 `containerId` 核对对象，接下来用对应详情回读。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" tracks content "$TRACK_ID" --kind explore --keyword "$KEYWORD" --limit 20
```

资料结果只包括当前账号所有且与该甲程相关的对象。目录中的 `currentRevisionId` 表示当前版本。需要回看见闻引用的原文时，以见闻详情中的固定 `revisionId` 读取。目录中的匹配结果用于寻找候选和去重。阅读、完成或掌握情况由各自的实际记录确认。

练习目录的 `status` 表示内容生成状态。查看 `playStateQuality` 后使用 `playStatus`。只有 `ready` 时可解读待开始、进行中和已完成。进行中的记录用 `ongoingRecordId` [查询真实作答位置](exercise/read-back-and-migration.md#回读实际作答)。`unavailable` 或字段缺失时，仍可用目录查找练习，作答状态保留未知。
