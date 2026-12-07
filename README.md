# 练成 / Pracmo Skills

国内用户可以通过 **练成搭子（`pracmo-companion`）** 查询甲程目标、阶段与进展，整理公开来源为私人见闻集，并添加练习册、练习、行动和清单。各工作流共用宿主自己的 Agent 授权。

## 安装

本仓库只维护 `pracmo-companion`，面向练成国内账号（`apis.pracmo.com`）。
原国内三个专项入口由搭子统一承接；原海外三个 Skill 已移除。海外账号与国内账号不互通，不要用搭子的国内授权替代海外授权。

```bash
npx skills add https://github.com/zendong/skills --skill pracmo-companion
```

练成搭子通过 `pracmocli` 完成认证、读取甲程和练习册、创建内容与图片流水线
（压缩、校验、OSS 直传、最终化）。搭子需要 CLI 0.1.13 或更新版本。常规 CLI 流程不依赖 Python，可选封面模块有独立的渲染和压缩依赖。

```bash
npm install -g @pracmo/pracmo-cli --registry=https://registry.npmjs.org/
pracmocli version
```

宿主搜索、网页读取或 CLI 的外部来源读取失败时，搭子按需安装 Agent Reach 辅助取得公开证据。详见[公开检索回退](skills/pracmo-companion/references/explore/retrieval-tools.md)。

## 使用前准备

国内 `pracmo-companion` 使用宿主的稳定 Agent 标识。把 `AGENT_ID` 设为当前宿主的标识，执行授权并在网页确认，再领取本地凭证。

```bash
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" auth login
pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" auth status
```

也可从对应 Agent 的专属页管理 Key，并由宿主的安全配置注入 `PRACMO_AGENT_API_KEY`。本地凭证按 Agent 与实际 API 地址隔离。详见[授权与甲程读取](skills/pracmo-companion/references/track-reading.md)。

**不要把 Key 粘贴到聊天或提交到仓库。**

若没有可用甲程，Agent 会提示：

```text
没有找到可用的存量甲程。请先到练成手机端创建甲程，创建后告诉我，我就能读取到并继续添加练习、行动或清单。
```

## 使用示例

- “查一下我的写作甲程进展，再找几条 B 站和公开网页的观察日记素材，存成一个见闻集。”（国内）
- “把这段内容做成练习，加到我的线性代数甲程。”（国内）
- “在跑步甲程里创建一个每周三次的行动。”
- “给阅读甲程加一个小璞准备的每日轻阅读行动。”
- “做一张带父母第一次坐飞机的清单，把证件、行李和值机该核对的事列全。”

当多个甲程都可能匹配时，Agent 会先让用户选择。国内统一规则见[练成搭子](skills/pracmo-companion/SKILL.md)。

## WorkBuddy

WorkBuddy 与普通安装共享同一份 `skills/pracmo-companion/`。连接器仅在打包时读取这里，
不会在连接器仓库再维护一份正文、引用或版本号。

## 测试

```bash
python3 -m unittest discover -s tests
```

检查包内引用、国内环境、Agent 授权路径和各模块提交约定。
