---
title: Sophon 先开口后下结论，RSI-Exam 测试 Agent 改进方法
author: Juju Radar
summary: 语音助手怎样边说边想，研究 Agent 的改进怎样经过隐藏测试，以及循环 RNA 模型、企业任务入口与暴力风险干预。
sourceUrl: https://www.asteronline.cn/juju-radar/2026-12-10/
sourceNote: 检索窗口为北京时间2026年12月9日07:00至12月10日07:00。六项入选，三项仅有日期精度，保留小时不确定性。四篇论文进入12月9日arXiv新列表，原始提交日为12月8日；既有代码、模型及数据仓库日期另行核对，不将报告发布写成首次开放模型。未独立复现作者实验。
editorialStatus: reviewed
---

# Sophon 先开口后下结论，RSI-Exam 测试 Agent 改进方法

<!-- reading-stats -->约 3,000 字 · 阅读约 10 分钟<!-- /reading-stats -->

Juju Radar · 2026 年 12 月 10 日

## 本期导读

语音助手能很快回应，未必已经想清楚。今天两份新报告分别处理这个矛盾：Sophon 让后台推理约束前台说出的结论，AmphionLive 让前台持续听说、把耗时任务交给后台。另一份 Agent 评测则追问：方法改好了，换一批没见过的输入还管用吗？

## 🎙️ Sophon：可以先开口，结论得等推理追上
<!-- source-id: sophon-v2-report -->

**视觉视频语音 / 实时语音 · 8/10 · 建议深挖**

Sophon-Realtime v2 把同一个 27B 模型分成三个并行角色：判断用户是否说完、在后台推理的“制作人”，以及负责说话的“主播”。主播可以先解释问题、保持交流，但后台尚未支持时，不能抢先报出结论或数字。系统还按已排队语音的播放进度安排下一小段文字生成，把空余计算留给推理。

这里有一组值得看的消融：同样的权重、GPU 和 1,000 道 Big Bench Audio 题，原本已并行运行两个角色，仅加上这套结论约束，实际说出的答案准确率从 **83.1% 升到 97.6%**，改口率从 11.6% 降到 2.2%，代价是首声平均多等 0.34 秒。正式发布的 29B 系统成绩为 97.1%，与前述消融分开计算。

它让“开始回应”和“承诺答案”有了不同时间点。电话助手尤其需要这种区分：抢先说出的错误金额，即使后来改口，也可能已经影响用户行动。不过，作者尚未做听感研究，收益主要来自公开英语基准，规则重点覆盖结论词和数字；书面格式指令测试 IFEval 还下降了 16.8 个百分点。这套结构有明确取舍，不能当成全面能力提升。

[技术报告](https://arxiv.org/abs/2612.12517) · [固定版本代码说明](https://github.com/adventists-ai/sophon-realtime/blob/8a3d92a2a3380374b02f7be26730681adce31759/README.md) · [29B 权重](https://huggingface.co/adventists-ai/Sophon-Realtime-v2-29B)

## 🧪 RSI-Exam：改进方法以后，还得过隐藏测试
<!-- source-id: rsi-exam10-infra -->

**Agent / Coding · 8/10 · 建议深挖**

RSI-Exam 1.0 给 Agent 一套已经能运行的研究方法，最多用 12 小时改进。80 项任务分布在六个领域，35 项公开、45 项私有。Agent 可以在可见输入上反复自测，但最终交付还要由独立验证器运行隐藏输入，检查它学会的是更好的方法，还是只把眼前样本调得更好。

19 组“模型加编程框架”共运行 1,520 次，最高的 GPT-6.2 Astra 配 Codex 平均得 **48.7/100**。这个分数不是完成了 48.7% 的任务：基准把工作起点记为 0、参考实现记为 60，再依任务设置上限 100。所有受测系统在隐藏输入上的成绩都比可见输入低，说明用自己的测试证明自己进步，仍会高估结果。

README 的发布新闻标为 12 月 8 日，仓库在本窗口内提交了 1.0 评测设施更新，论文进入 9 日新列表。它提供了一种检查研究方法改进的办法；实验没有证明模型自主改写自身权重，或已经形成持续的递归自我进化。排行榜还同时受模型和所配框架影响，不能只归功于模型名字。

[论文](https://arxiv.org/abs/2612.12838) · [评测说明](https://github.com/aiming-lab/RSI-Exam/blob/f3b92fa9c95e8351a91b5ad0799ce1d2859ba444/README.md) · [本窗基础设施提交](https://github.com/aiming-lab/RSI-Exam/commit/282b6f6f6a78) · [公开任务](https://huggingface.co/datasets/RSI-Exam/RSI-Exam-1.0)

## 🧬 RiboLoop：同一组层反复计算，RNA 表征逐步变化
<!-- source-id: riboloop-report -->

**AI for Science / 生物医药 · 8/10 · 建议深挖**

RiboLoop 用循环 Transformer 处理 RNA 序列：同一组层反复计算，增加计算深度时不必同比增加独立参数。Alpha 版本可以调整循环次数，Beta 采用固定循环。新报告的价值还在于追踪每一圈的表征变化：功能预测较早接近最终表现，二级结构预测则随更多循环逐步改善。

在 31 项非编码 RNA 活性突变实验中，约 1.585 亿参数的 Beta 模型排在受测模型前列，参数量约为 Evo 2 40B 的 **1/260**。其他结构、结合与功能任务还使用了冻结表征加相同小预测器的比较，因此不能把所有成绩统称为零样本能力，也不能外推成“小模型全面超过生物大模型”。

这提示研究者可以具体检查：多算几圈究竟补出了什么信息，而不只比较最终分数。实际使用仍有边界，当前推理接口会截断超过 1,022 个核苷酸的输入，长 RNA 需要另作处理；论文里的预测结果也没有直接证明药物有效。代码和权重 6 日已有，本期关注的是新公开报告中的机制、实验和表征分析。

[论文](https://arxiv.org/abs/2612.12434) · [代码与输入限制](https://github.com/mbzuai-pai/RiboLoop/blob/48efdf3658c888680a0d54733f14735040c643f0/README.md) · [项目页](https://pa-interp.github.io/riboloop/) · [Beta 权重](https://huggingface.co/mbzuai-pai-lab/RiboLoop-FM-160M-Beta-Base)

## 🗣️ AmphionLive：后台做任务，前台仍能听你改口
<!-- source-id: amphionlive-report -->

**视觉视频语音 / 语音 Agent · 8/10 · 持续观察**

AmphionLive 的分工与 Sophon 不同：语音前端持续听说、判断轮次和打断，耗时工作异步交给后台 Agent。用户不用等任务结束才追加条件，可以一边听进度，一边纠正需求或粘贴精确代码、标识符。项目已提供接入 DeepSeek Harness、Pi、Claude Code 和 Codex CLI 的方案。

新报告公开了这种委派式交互的训练方法。EmiliaDuplex 包含约 **5.58 万小时、十种语言**的合成双通道对话；1.7B、4B、9B 语音前端通过 LoRA 适配公开文本模型。它每 80 毫秒判断轮次和打断，但这只是决策粒度，不能写成用户说完到听到回复只要 80 毫秒。代码及模型较早已有，9 日正式公告技术报告。

离自然交谈仍有明显距离。作者报告，9B 模型在真实对话暂停处的接管比例为 39.8%，合成暂停为 13.1%；对旁人说话和背景语音的回应比例仍达 88% 和 80%，停止说话延迟为 0.99 秒。训练数据能教会委派流程，真实环境中的“这句话是不是对我说的”依然难处理。

[论文](https://arxiv.org/abs/2612.13684) · [代码与接入说明](https://github.com/AmphionTeam/AmphionLive/blob/b3f41854b979/README.md) · [9B 权重](https://huggingface.co/AmphionLive/AmphionLive-1.0-9B) · [EmiliaDuplex 数据](https://huggingface.co/datasets/AmphionLive/EmiliaDuplex)

## 🏢 Gemini Enterprise 把模型选择和企业控制放进任务入口
<!-- source-id: gemini-enterprise-ga -->

**战略 / 企业产品 · 8/10 · 持续观察**

Google 的新版 Gemini Enterprise Standard、Plus 和 Pay-as-you-go 正式可用。官方说明把多步骤任务、定时任务、技能、插件、连接器、项目和记忆放进同一入口，用户可选择 Google 模型，也可选管理员允许的伙伴模型，例如 Claude。

变化落在企业怎样组织执行：把团队步骤保存为技能，经连接器访问业务资料，安排周期任务；管理员同时控制模型、功能、连接器和月度预算，内置 Agent Gateway、Model Armor 提供阻断措施。自建远程或 VPC 内的 MCP 服务器仍属预览功能，不能与正式可用的整套产品混为一谈。

经典版更早已有伙伴模型接入，今天值得关注的是新版任务入口和管理能力的组合。当前发布说明也不足以证明所有伙伴模型都已全面可用。入口统一后，具体任务能访问什么、花多少钱、何时拦截，仍要逐项配置和验证。

[新版正式发布说明](https://docs.cloud.google.com/gemini-enterprise/client/enterprise/release-notes) · [经典版更新记录](https://docs.cloud.google.com/gemini/enterprise/docs/release-notes)

## 🛡️ ChatGPT 把部分暴力风险干预延伸到多轮对话
<!-- source-id: openai-violence-interventions -->

**战略 / 安全干预 · 8/10 · 持续观察**

OpenAI 与暴力预防机构 Moonshot 介绍了新的分级干预：从对话内警告，到结束或限制对话；当令人担忧的暴力行为模式持续跨对话出现，部分账号会被暂停 24 小时。针对已关联青少年账号的家长通知也在逐步扩展。这里的 Moonshot 是安全机构，与 Kimi 公司不是同一主体。

干预从模型某次是否拒答，延伸到对话和账号状态。普通讨论暴力本身不等于触发标准，严重违规的永久停用也属于另一条处置路径。公司回测称，约六成被复核风险账号可以更早受到干预；早期对照中，显示风险信号的消息减少了 43%。

后一数字不能解释成现实暴力减少了 43%。目前尚缺完整公开样本、随机化细节和误报率，真实影响还需独立检验。接下来值得看的，是这些干预能否阻止风险升级，以及正常讨论者被误判后怎样恢复使用。

[OpenAI 原文](https://openai.com/index/violence-interventions-in-chatgpt/) · [合作机构说明](https://moonshotteam.com/ai-safety-lab/)

## 推荐阅读

先看 Sophon 的同权重消融，再看 AmphionLive 的真实对话局限：两者都让语音交互与后台工作并行，但前者重点约束说出的结论，后者重点处理任务过程中的持续交流。接着读 RSI-Exam 的隐藏验证协议，检查“更快回应”和“自测进步”之后，结果是否仍然可靠。RiboLoop 则适合关注科学模型的读者，重点看不同任务怎样受益于更多循环。

## 原始资料

点击文末“阅读原文”查看全部原始资料。
