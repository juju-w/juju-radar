---
title: Mistral 开放视频检索模型，字节让配声可以分轨
author: Juju Radar
summary: Clipstral 让图片、视频与多语种文字共用索引。Seed Audio 1.5 把视频参考与分轨编辑接进配声流程。另看 MultiVerse 的智能体澄清测试、AWS 的工作流预览和 Anthropic 的训练延期。
sourceUrl: https://www.asteronline.cn/juju-radar/2026-12-01/
sourceNote: 检索窗口为北京时间11月30日07:00至12月1日07:00。MultiVerse按arXiv公告批次计，27日为提交日期。Seed与Anthropic原文未给出精确时分，已用窗内报道确认公开时间上界。本期无补看。
editorialStatus: reviewed
---

# Mistral 开放视频检索模型，字节让配声可以分轨

<!-- reading-stats -->约 2,300 字 · 阅读约 8 分钟<!-- /reading-stats -->

Juju Radar · 2026 年 12 月 1 日

## 本期导读

Mistral 开放了能用多语种文字搜图片和视频的 Clipstral。字节的 Seed Audio 1.5 可以看画面配声，也能从已有混音里单独抽出一个角色的声音。工作流方面，MultiVerse 测了智能体在缺信息时会不会先问，AWS 则演示了如何把办公研究交给本机编码助手。Anthropic 披露下一款模型的预训练将推迟至少六周。

## 🎞️ Mistral 把视频和多语种文字放进同一个索引
<!-- source-id: clipstral-mistral -->

**基础模型 / 多模态检索 · 9/10 · 建议深挖**

同一个素材库可以支持两种搜索。输入一句“穿黄外套的人推门进来”，库里返回相近的图片和视频片段。给一张截图，也可以找与它相似的片段。Mistral 的 Clipstral 有 12.4 亿参数，把文字、图片和视频片段各自编码成 1,024 维向量，再用向量距离排出相近素材。权重和推理代码按 Apache 2.0 发布。

它处理视频的办法是把逐帧识别和跨帧关联拆开。每帧先走同一套图像编码器，再由四层时空编码器把不同时间的画面关联起来。单张图像可以保留原始宽高比例。这样，模型既能把单帧当图片处理，又能利用短片里先后发生的动作。

在作者的零样本对比中，Clipstral 的图文和视频文字检索平均首位召回率分别为 80.2% 和 64.0%，在参与比较的 40 亿参数以内开放权重模型中领先。作为大模型参照，Qwen3-VL-Embedding-8B 的两项分数分别为 82.7% 和 66.2%。这些视频实验每段取 16 帧。对几小时的录像，值得单测切片长度和抽帧间隔，因为一闪而过的目标可能从索引里丢掉。

[Mistral 发布说明](https://mistral.ai/news/mistral-multimodal-embed/) · [模型权重与评测表](https://huggingface.co/mistralai/Mistral-Multimodal-Embed-1B) · [技术报告](https://www.alphaxiv.org/abs/2611.clipstral-mistral-multimodal-embed-1b) · [演示与代码](https://github.com/mistralai/mistral-multimodal-embed)

## 🎧 Seed Audio 1.5 看画面配声，按要求分轨
<!-- source-id: seed-audio-15 -->

**视觉与音频 / 音频生成 · 8.5/10 · 建议深挖**

Seed Audio 1.5 把视频、文字和参考音频放在同一条时间线上。视频提供开门、碰撞或换镜头的时机，文字可以指定旁白，参考声音帮助约束角色音色。单次最长生成时长从约 2 分钟提高到 6 分钟，时间戳控制也从对白扩展到配乐、音效和环境声。

另一个变化发生在已有的混音上。剪辑师可以用文字指定要抽出哪名角色的声音，或者把对白和音效一起提出来。比如只重配一位演员的台词时，原来的环境声可以留在时间线上。厂商确认产品已进入即梦等入口，并给出了主观听评。实际能省多少返工，取决于多人同时说话时的串音程度，以及替换对白后停顿和口型的贴合度。

[字节 Seed 官方发布](https://seed.bytedance.com/zh/blog/introducing-seed-audio-1-5-audio-creation-for-professional-production) · [当日发布报道](https://www.ithome.com/1/034/440.htm)

## 🧪 MultiVerse 把会不会先问用户纳入智能体评测
<!-- source-id: multiverse-tool-approval -->

**Agent / 工具使用评测 · 9/10 · 建议深挖**

假设用户让智能体改约晚餐，邮箱里有原安排，日历里有空档，只有用户本人知道新时间。MultiVerse 把这种缺信息的任务放进模拟企业服务中，分别检查智能体有没有问到关键答案、操作结果对不对，以及是否遵循用户要求的操作顺序。测试覆盖 35 个模拟服务、809 个工具，比较 12 个模型在 5 套执行框架下的表现。

论文报告，在多轮澄清设置中，29.5% 的尝试以未向用户询问所需信息告终。框架会影响结果，而且影响方向因模型而异。以该设置为例，OpenHands 相比基础工具循环令 Sonnet 5 提高 10.3 个百分点，却令 Opus 4.6 降低 10.7 个百分点。团队验收这类助手时，可以用真实的权限、请求和字段重做一遍缺信息测试，记录它何时停下询问、何时按猜测继续。论文的数据来自固定配置的模拟环境。

[论文摘要](https://arxiv.org/abs/2611.37957) · [实验与局限](https://arxiv.org/html/2611.37957v1) · [项目页](https://multiverse-benchmark.com/) · [arXiv 公告索引](https://rss.arxiv.org/rss/cs.AI)

## 🛠️ AWS Quick 能把研究简报交给本机 Kiro
<!-- source-id: aws-quick-kiro-bridge -->

**Agent / 工作流预览 · 8/10 · 持续观察**

AWS 公布了 Quick 与编码助手 Kiro 的联动预览。业务人员在 Quick 查完资料，可以把背景整理成任务简报并开启本机 Kiro 会话，还能从 Quick 跟进多个会话。Kiro 有问题时，Quick 可准备答复。需要额外权限的动作仍由 Kiro 请求用户批准。

同日另一项预览让 Quick 在现有权限内关注邮件、会议和文档的变化，并提前准备后续动作，向外发送前需经用户同意。两项功能都在试着省去反复解释背景的往返。联动预览需要管理员申请，官方列出美东弗吉尼亚北部和法兰克福。实际验收可看转交后缺了多少信息、工具是否在正确的节点停下来请求批准。

[Quick 与 Kiro 联动预览](https://aws.amazon.com/about-aws/whats-new/2026/11/aws-quick-kiro-integration-shared-license/) · [Quick 主动跟进预览](https://aws.amazon.com/about-aws/whats-new/2026/11/aws-quick-proactive-capabilities/)

## ⏳ Anthropic 把下一模型的预训练推迟至少六周
<!-- source-id: anthropic-training-timing -->

**公司战略 / 训练治理 · 8.5/10 · 持续观察**

Anthropic CEO Dario Amodei 披露，公司将下一模型的预训练从 11 月推迟到次年 1 月，至少延后六周，用于加强权重保护和模型对齐。Amodei 称这次延期是主动决定。小规模内部研发继续进行，若 1 月安全进展仍低于预期，公司可能继续延后。

公司还将试行一条独立的规则。每次训练出进一步提升前沿能力的模型，训练完成后的前 14 天内，先不让它参与提升下一代模型能力的研发。通过内部安全门槛后，可以用它做安全和对齐工作。1 月对应下一次预训练的计划起点，14 天对应未来模型训练完成后的研发使用，两项承诺可以分别追踪。

[Amodei 原文](https://darioamodei.com/post/we-must-pace-the-frontier-part-2)

## 今日主线

把模型接进工作流，可以从交接处验收。素材检索要能定位到正确的几秒，配声要能单独换掉一条轨道，办公助手要把需求、证据和待确认事项一起交给执行端。如果下一步仍要从头查素材、重做混音或补问背景，单次模型评测的提升就很难换成实际省下的时间。

## 推荐阅读

先看 MultiVerse 的失败分析，尤其是任务结果正确、操作过程却违反要求的样例。做素材检索的读者，可以接着对照 Clipstral 技术报告里短视频抽帧和延迟测试的条件。

点击文末“阅读原文”，查看本期全部原始资料和项目链接。

Juju Radar · AI 辅助整理
