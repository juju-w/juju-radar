---
title: 一张工单要检查十项，AI 得读几遍？Google 和 NVIDIA 给出两种做法
author: Juju Radar
summary: Gemini Decision 2 能对同一份材料批量打分，Nemotron 3.5 Decision 允许逐题重读。另看 Copilot 的云端桌面和 Lyria 4 的分轨编辑。
sourceUrl: https://www.asteronline.cn/juju-radar/2026-12-16/
sourceNote: 北京时间 12 月 15 日 07:00 至 16 日 07:00。按官方公告发布时间计。延迟来自厂商披露，未独立复测。评分为编辑判断，AI 辅助检索与编辑。
editorialStatus: reviewed
---

# 一张工单要检查十项，AI 得读几遍？Google 和 NVIDIA 给出两种做法

Juju Radar · 2026 年 12 月 16 日

## 本期导读

“退款已经到账了，为什么又扣了一次钱？”

给这张工单打上“退款”标签很容易。要把它交给对的人，还得分清客户在催退款，还是在投诉重复扣款。如果客服系统要连做十个判断，每问一次都得把整段对话重新读一遍吗？

Google 和 NVIDIA 在几个小时内先后发布了决策模型。前者让多道题共用一份输入，后者还留了一个选项，碰到难题可以带着问题从头再读。今天另外两条也适合放在手边试试，Copilot 能录下应用出错的过程，Lyria 4 可以保留人声只换伴奏。

## 🎯 Gemini Decision 2 能同时回答关于同一段视频的多个问题

<!-- source-id: decision -->
**多模态 / 决策模型 · 9/10 · 建议深挖**

把一段视频交给 Gemini Decision 2，问里面有没有火焰、属于广告还是教程、动作有多激烈。这三道题分别需要判断是非、选择类别、按标准打分。[Google 发布说明](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-decision-2/)里的示例把它们写进了同一个请求。模型直接给出选项概率或评分，程序可以据此决定下一步。

这套接口上个月就已推出。二代加强了对长文档和多媒体材料的判断，支持最长 25.6 万个词元的上下文。Google 披露的端到端接口延迟为 120 至 170 毫秒，具体任务仍要单测。每百万输入词元 0.10 美元，同一请求里的共享材料只算一次，输出词元免费。检查项目越多，省下的重复输入就越多。

老用户更该看一眼[迁移指南](https://aistudio.google.com/docs/decisions-api)。新版的是非题概率能覆盖从 0 到 1 的整个区间。旧程序如果把低于 0.01 或高于 0.99 的数当成异常值，就会把模型最有把握的一批结果挡在门外。

还有一种错误不会报错。假设旧系统把“重复扣款”概率超过 0.9 的工单直接交给账务组。升级后，同一批工单可能有更多越过这条线。先把原来卡在 0.9 附近的单子拿出来，逐张核对转错组的数量，再决定要不要沿用旧门槛。

## 🔍 NVIDIA 让开发者选择要不要逐题重读材料

<!-- source-id: nvdec -->
**开源模型 / 推理 · 8.5/10 · 建议深挖**

再看开头那张工单。问“提到过退款吗”，读到前半句就够了。问“还在等退款吗”，偏偏要留意“已经到账”四个字。要是对话有几十页，客户最后一句更正可能推翻前面所有判断。

[NVIDIA 技术博客](https://developer.nvidia.com/blog/nvidia-nemotron-3-5-decision-brings-fast-accurate-decisions-to-ai-agents/)拆开了 Nemotron 3.5 Decision 8B 的两种读法。快速模式把同一份材料读一遍，一起回答多道题。精确模式把每个问题分别和原文放在一起读，让问题影响模型怎样理解原文。开发者可以下载 [BF16 权重](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Decision-8B-BF16)和 [NVFP4 权重](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Decision-8B-NVFP4)，用自己的工单做对照。

怎么判断多读几遍值不值？可以把客户中途改口的单子单独分一组，比较两种模式各自错派了多少单、每百单多花多少时间。如果差距只出现在这组，就有理由把额外计算留给它。

NVIDIA 引用的单次判断中位延迟约为 18 毫秒，测试用了一张 RTX PRO 6000。Google 给的是远端接口端到端耗时。拿这两个数字相除，算不出同一批工单谁处理得更快。

## 🖥️ Copilot 可以在云端桌面跑应用并交回录像

<!-- source-id: computer-use -->
**编程智能体 / 测试 · 8/10 · 持续观察**

一个弹窗刚打开就消失，最后一张截图里什么都没有。按[GitHub 更新公告](https://github.blog/changelog/2026-12-15-github-copilot-computer-use-available-on-linux-and-in-the-cloud-select-an-option/)，现在可以让 Copilot 在云会话里启动应用、复现问题，再把操作录像和截图交给审查者。录像有机会留下弹窗消失前的那次点击。

[云端操作说明](https://docs.github.com/copilot/concepts/agent-capabilities/agent-powered-workflows-and-operations/computer-use)写明，应用跑在 GitHub 托管的隔离 Linux 桌面里，里面预装了浏览器。网页交互可以先在这里复查。如果故障只在某一版 macOS 的原生窗口里出现，验收时还得回到那台机器。

## 🎵 Lyria 4 可以只换一条乐器音轨

<!-- source-id: lyria -->
**音频 / 音乐生成 · 8/10 · 持续观察**

副歌唱得正好，鼓却太重了。按[Lyria 4 发布说明](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/lyria-4/)，模型在生成音频前会先写出带时间标记的歌曲结构，逐段安排速度、乐器和歌词。想重写副歌，可以选中那几秒。想保留唱法，可以单独替换鼓轨。

这两种修改的成本也不同。[模型文档](https://ai.google.dev/gemini-api/docs/models/lyria-4)列明，一次分轨编辑只处理一轨，每轮编辑单独计费。试用时，不妨把修改前后的副歌各往两头多放几秒。鼓声轻了，进副歌的那一拍还接得上吗？

## 今日主线

一张工单最容易错在客户改口的那句话，一首歌最容易听出改动的地方可能在副歌前后。把工作拆小之后，验收时得多看一点上下文。对客服团队来说，最有用的测试集可能就藏在过去那些被转了两次组的工单里。

## 推荐阅读

已经在用决策模型，先读 Google 迁移指南里的概率范围和阈值校准，再看 NVIDIA 对两种模式的解释。做应用测试或音乐编辑，可以从云端环境和单轨限制读起。
