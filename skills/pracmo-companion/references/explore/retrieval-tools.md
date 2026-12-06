# 检索与原文工具备选

仅用于用户委托的公开内容发现。用户说「按我的材料生成」时默认不启用，不向外部服务提交私有材料、原文片段、带签名/鉴权的链接、令牌或个人信息。宿主自带搜索和读页够用时就用现成工具。

| 卡在哪一步 | 可选工具 | 如何用 |
| --- | --- | --- |
| 宿主没有好用的检索，或 B 站站内候选太少 | [Agent Reach](https://github.com/Panniantong/Agent-Reach) | 多平台的工具调度层，不是新索引。它按渠道与动作调用上游、规范化结果；部分动作有备选。只启用任务所需的公开能力 |
| 只缺独立、可按来源范围检索的服务 | [Exa Search](https://exa.ai/docs/reference/search) | 宿主已配且获准使用时，按站点与学习主题找公开候选；用原站核对作者、正文、版本与出处。不保证中文平台覆盖，不因返回摘要就视为已读 |
| 已拿到公开文章 HTML，正文夹着导航广告 | [Trafilatura](https://github.com/adbar/trafilatura/blob/master/docs/quickstart.rst) | 在本地提取已取得的 HTML 正文和元数据，适合静态文章；它不是搜索引擎，不负责渲染客户端页面。核对遗漏的小标题、图表、公式和日期 |
| 已有公开 URL，普通读取拿不到动态正文 | 宿主浏览器，或已配置的 [Playwright](https://playwright.dev/docs/intro) | 仅打开可正常浏览的公开页面，读取实际渲染的正文。已有浏览器就不用加 Playwright；不拿它绕登录、付费、验证码或平台限制 |

## Agent Reach 何时用

- 主线 [B 站适配器](https://github.com/Panniantong/Agent-Reach/blob/main/agent_reach/channels/bilibili.py) 的关键词搜索实际交给 `bili-cli`；详情先用 CLI，备选为 B 站公开详情接口。主线 [Web 适配器](https://github.com/Panniantong/Agent-Reach/blob/main/agent_reach/channels/web.py) 的搜索接 Exa，读公开 URL 先用 Jina Reader，再尝试 Exa。是否有备选取决于具体动作；不是每个站点都能搜，也不是每个请求都能读到正文。
- 适合可运行 CLI 的本地 Agent，尤其当通用搜索找不到合适的 B 站课程。已装且经用户允许使用时，先确认当前版本及渠道能力；新版本可用 `agent-reach channels`，经授权执行联网验证时看该版本的 `check --help`。对允许的匿名渠道，可用 `agent-reach bilibili search "Blender 挂件 入门"` 找少量候选，再把规范 BV/URL 交给练成自己的 `explores video-info` 和 `explores subtitles` 核对同一 BV、分 P、封面、UP 主和证据。不要用候选记录替换最终字段，也不要用工具自动回退跨越平台限制。
- [官方安装指南](https://github.com/Panniantong/Agent-Reach/blob/main/docs/install.md)供用户主动选择。Skill 不自动安装、更新或激活外部渠道，不复用已登录浏览器会话，不读取 Cookie 或索取密钥。上游部分渠道可能复用现有登录；无法确认能匿名执行时停止使用，改用公开原站。不要把 GitHub 有项目当作同名包可信的依据。
- 公众号、知乎不承诺完整覆盖。优先找公开原文、作者页、机构官网或作者公开提供的同源版本；读不到就标待核或换源，不用缓存、镜像或其他后端绕过访问限制。

统一记下原站链接、获取方式、已读的正文/字幕或内容锚点。搜索工具只负责找候选，选材、字段核验和保存仍用[本 Skill 的规则](curation.md)。限流时降频并停止连续重试；缺少足够证据就不录为精选。
