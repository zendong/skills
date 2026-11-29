# 练成 / Pracmo Skills

国内用户可以通过 **练成搭子（`pracmo-companion`）** 查询甲程目标、阶段与进展，整理公开来源为私人见闻集，并添加练习册、练习、行动和清单。各工作流共用宿主自己的 Agent 授权。

| Skill | 适用区域 | 语言 | 后端 |
|---|---|---|---|
| `pracmo-companion`（统一入口） | 国内 | 中文 | `apis.pracmo.com` |
| `pracmo-add-exercise`（专项入口） | 国内 | 中文 | `apis.pracmo.com` |
| `pracmo-add-action`（专项入口） | 国内 | 中文 | `apis.pracmo.com` |
| `pracmo-add-checklist`（专项入口） | 国内 | 中文 | `apis.pracmo.com` |
| `pracmo-global-add-exercise` | 海外 | English | `apis.pracmo.app` |
| `pracmo-global-add-action` | 海外 | English | `apis.pracmo.app` |
| `pracmo-global-add-checklist` | 海外 | English | `apis.pracmo.app` |

这些 Skill 向用户已有的甲程添加私人内容。清单模块创建可核对的清单内容。每次任务选择一个 Skill 入口。

## 为什么分两套

国内与海外是**两套完整隔离的部署**：不同后端、不同 App、账号不互通。**一个区域的 API Key
在另一个区域无效**。所以每个 skill 都写清自己的后端与 App 名称，并且每条命令都显式带区域参数：

```bash
pracmocli --env prod   ...   # 国内
pracmocli --env global ...   # 海外
```

显式传参而不是依赖 `PRACMO_ENV` 环境变量，是因为用户完全可能两个区域的账号都有；
靠环境变量会互相覆盖，而显式参数无状态、无冲突。

选哪一套只看用户是哪个区域的账号。**如果用户没有说明，问清楚再动手 —— 不要猜。**

## 安装

```bash
# 国内统一入口
npx skills add https://github.com/zendong/skills --skill pracmo-companion

# 海外
npx skills add https://github.com/zendong/skills --skill pracmo-global-add-exercise
npx skills add https://github.com/zendong/skills --skill pracmo-global-add-action
npx skills add https://github.com/zendong/skills --skill pracmo-global-add-checklist
```

这些 Skill 都通过 `pracmocli` 完成认证、读取甲程和练习册、创建内容与图片流水线
（压缩、校验、OSS 直传、最终化）。**无需 Python / Pillow / oss2**：全部能力已内置到 CLI。

```bash
npm install -g @pracmo/pracmo-cli
pracmocli version
```

## 使用前准备

国内 `pracmo-companion` 使用宿主的稳定 Agent 标识。把 `AGENT_ID` 设为当前宿主的标识，执行授权并在网页确认，再领取本地凭证。

```bash
pracmocli --env prod --agent "$AGENT_ID" auth login
pracmocli --env prod --agent "$AGENT_ID" auth status
```

也可从对应 Agent 的专属页管理 Key，并由宿主的安全配置注入 `PRACMO_AGENT_API_KEY`。本地凭证按 Agent 与实际 API 地址隔离。详见[授权与甲程读取](skills/pracmo-companion/references/track-reading.md)。

使用原有专项入口时可继续在本地配置账号 Key。**不要把 Key 粘贴到聊天或提交到仓库**。

```bash
export PRACMO_API_KEY="你的_API_Key"     # 国内账号的 Key
```

账号页：国内 `https://www.pracmo.com/app/api-key` ／ 海外 `https://www.pracmo.app/app/api-key`

若没有可用甲程，Agent 会提示：

```text
没有找到可用的存量甲程。请先到练成手机端创建甲程，创建后告诉我，我就能读取到并继续添加练习、行动或清单。
```

（海外 skill 用对应的英文提示。）

## 使用示例

- “查一下我的写作甲程进展，再找几条 B 站和公开网页的观察日记素材，存成一个见闻集。”（国内）
- “把这段内容做成练习，加到我的线性代数甲程。”（国内）
- “Turn this into practice questions in my IELTS track.”（海外）
- “在跑步甲程里创建一个每周三次的行动。”
- “给阅读甲程加一个小璞准备的每日轻阅读行动。”
- “做一张带父母第一次坐飞机的清单，把证件、行李和值机该核对的事列全。”
- “Make a pre-departure checklist for my trip so I don't forget anything.”

当多个甲程都可能匹配时，Agent 会先让用户选择。国内统一规则见[练成搭子](skills/pracmo-companion/SKILL.md)。

## 测试

```bash
python3 tests/test_skill_contract.py
python3 tests/test_companion_contract.py
```

统一包的契约检查模块、内部引用和 Agent 凭证路径。专项入口的参数化测试检查区域隔离及结构对等。

1. **区域隔离** —— 国内 skill 不得出现海外域名/区域参数，反之亦然
   （两套账号不互通，走错后端只会得到一个难懂的鉴权失败）；
2. **跨区域结构对等** —— 中英两版必须章节数、表格行数、代码块数、用到的 `pracmocli`
   子命令集合、关键数字完全一致。文字可以不同，**结构不许不同**。

> 语言不同导致两套无法逐字比对，所以第 2 条是能拿到的最强一致性保证。
> 修改任何一侧时，记得同步另一侧并跑这个测试。
