# 公开检索与读取回退

宿主 Web 搜索或 fetch 缺失、被拒或无法取得需要的公开内容，或者 `pracmocli explores video-info`、`pracmocli explores subtitles` 读取外部来源失败时，启用 Agent Reach。它是按需安装的检索依赖。练成账号授权、私人对象回读、额度和提交失败按 CLI 的实际错误处理。

## 检查并安装 Agent Reach

1. 运行 `agent-reach version`。已有可用安装时直接复用。缺少命令时，在允许执行终端命令和安装依赖的当前 Agent 环境中运行以下命令。缺少 `uv` 时，先按官方指南安装当前系统的用户级 `uv`。安装后命令仍不在 PATH 时，可用 `uv tool dir --bin` 查找可执行文件并用绝对路径继续。[官方安装指南](https://github.com/Panniantong/Agent-Reach/blob/main/docs/install.md)

   ```bash
   uv tool install https://github.com/Panniantong/Agent-Reach/releases/latest/download/agent-reach.zip
   agent-reach setup
   ```

2. 运行 `agent-reach doctor` 核对环境，运行 `agent-reach channels` 查目标平台的动作和可用后端。当前版已安装但尚未初始化时，运行 `agent-reach setup`。旧版若没有 `channels`，运行 `agent-reach doctor --json`，按其已安装的渠道工具继续，例如用 `bili search` 搜 B 站或 `bili video` 读公开视频详情。宿主无法安装或目标渠道不可用时，记录具体缺口并继续处理可取得的证据。

## 使用可用渠道补取证据

- **找候选。** 按 `channels` 列出的目标平台和 `search` 动作检索。B 站示例是 `agent-reach bilibili search "观察日记 写法"`。普通网页用 `agent-reach web search "$PUBLIC_QUERY"`。公众号、知乎等平台覆盖不完整时，按授权范围找公开原文、作者页、机构官网或作者发布的同源版本。
- **读原文。** 普通公开链接用 `agent-reach web read "$PUBLIC_URL"`。平台有明确的匿名读取动作时按该渠道使用。B 站视频详情用 `agent-reach bilibili read "$BVID"`，核对返回的同一 BV、标题、真实 UP 主、原站封面和互动量。分 P 以可核验的原站信息为准。只返回视频简介、搜索摘要或标题时，记录为候选或元信息。
- **读字幕。** 先用练成 CLI 查用户指定的分 P。Agent Reach 的 B 站 `subtitle` 可能复用已登录会话，且当前上游实现只取 P1。自动回退只调用公开读取能力。确需已登录渠道时，由用户授权该会话的使用，且工具支持并能核对指定分 P 后才采用结果。缺少可读字幕时按[字幕正文规则](workflow.md#读取-b-站字幕并生成正文块)处理。
- **验收。** 读 Agent Reach 输出的 `ok`、结果及 `error.hint`，记录原站链接、获取方式和实际读到的正文、字幕或内容锚点。只有同一来源的字段与证据能够核实，才可进入[选材](curation.md)或保存。限流时停止连续重试。

只向外部工具传公开查询词和无鉴权参数的公开 URL。处理用户指定材料时，仅回退读取其指定的公开来源，扩大搜索范围须已有用户委托。遇到登录、付费、验证码、权限限制或明确的访问拒绝，保留缺口或在委托范围内寻找其他公开来源。私有材料、令牌、Cookie 和带签名的链接留在宿主。Agent Reach 的安装不会授予这些访问权限。

还缺证据时，可用已配置的 Exa 按原站范围搜索，用宿主浏览器或已配置的 Playwright 阅读可公开访问的动态页面，或用 Trafilatura 在本地整理已取得的公开 HTML。按实际读到的正文确认作者、出处和内容锚点。[Exa Search](https://exa.ai/docs/reference/search) · [Playwright](https://playwright.dev/docs/intro) · [Trafilatura](https://github.com/adbar/trafilatura/blob/master/docs/quickstart.rst)
