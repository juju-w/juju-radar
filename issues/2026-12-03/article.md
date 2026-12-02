---
title: Freehand 精简智能体框架，Dots 扩至 ChatGPT Plus
author: Juju Radar
summary: 同一个模型换个执行框架，成功率和费用会变多少？本期看 Freehand 的对照实验、Dots 扩大开放，以及多模态检索、仿真台球机器人和可编辑科研制图的新进展。
sourceUrl: https://www.asteronline.cn/juju-radar/2026-12-03/
sourceNote: 检索窗口为北京时间12月2日07:00至12月3日07:00。四篇论文按arXiv官方12月2日新公告批次计，原始提交日期另记。Dots的公开时间由官方社区公告确认。本期无补看。
editorialStatus: reviewed
---

# Freehand 精简智能体框架，Dots 扩至 ChatGPT Plus

<!-- reading-stats -->约 2,300 字 · 阅读约 8 分钟<!-- /reading-stats -->

Juju Radar · 2026 年 12 月 3 日

## 本期导读

同一个模型，换一个框架，成功率和费用会变多少？Freehand 在 11 组前沿模型对照中同时提高了得分、压低了费用，到了能力较弱的模型，方向却反过来。另一边，OpenAI 让 Plus 用户也能用 Dots 接手持续任务。机器人台球和科研制图给出了两个具体的例子，说明什么时候该把判断留给模型，什么时候该交给能直接检查的规则。

## 🛠️ Freehand 把规划和上下文整理交回模型
<!-- source-id: freehand-harness -->

**Agent / 执行框架 · 9/10 · 建议深挖**

微软研究院等团队在同一底层模型上比较了 Freehand 和各自的原厂框架。作者报告，11 组前沿模型与基准组合中，Freehand 平均高 **5.1 个百分点**，按公开 API 标价核算的单任务成本平均低 **49%**。但在 Terminal-Bench 4 上换成三款能力较低的模型，原厂框架反过来领先 **5.1 至 6.7 个百分点**。

框架要做的事包括把信息送给模型、执行模型选的动作，再把结果带回来。Freehand 让模型自行安排步骤、选择等待时长、整理接下来还需要的会话记录。运行环境给出命令接口和用量反馈，权限、隔离和总预算继续由宿主管。这让短任务可以少带一些重复的工具定义，也让长任务能在合适的时候压缩记录。

作者还对照了同样只提供命令行、却固定步骤和超时的框架。后者在该项基准得分更低、单题更贵。比较框架时，可以固定模型和任务，分别量任务成功率和单次成功交付的成本，两项都比工具数量更能说明问题。这些结果来自指定版本和实验条件。

[论文](https://arxiv.org/abs/2612.02442) · [实验全文](https://arxiv.org/html/2612.02442v1) · [微软项目页](https://microsoft.github.io/FreeHand/) · [代码与对照结果](https://github.com/microsoft/FreeHand)

## 🧭 ChatGPT Plus 开放可持续接手任务的 Dots
<!-- source-id: dots-plus-expansion -->

**Agent / 消费产品 · 8.5/10 · 持续观察**

OpenAI 将 Dots 扩至 ChatGPT Plus，并将其带到欧洲经济区、英国和瑞士。Dot 有独立的云端电脑与浏览器，能使用已连接的工具。用户可以交代它定期检查一件事，等它在之后的会话里给出进展。Plus 初期主要由 GPT-6.2 Sol 驱动。

当任务可能触发外部操作，产品需要判断何时停下来征求用户同意。例如，用 ChatGPT Wallet 付款前，每笔交易都要确认。Wallet 目前限美国的 Plus 和 Pro。OpenAI 随扩区发表的系统卡中，GPT-6.2 Sol 在刻意设计得较难的职场任务里，有 **0.41%** 的运行轨迹出现高严重度不当操作。这是厂商压力测试的结果，实际用户事故率未知。

[开放公告](https://openai.com/index/bringing-dots-to-more-people-in-chatgpt/) · [扩区系统卡](https://deploymentsafety.openai.com/expanding-dots-to-chatgpt-plus) · [官方社区发布记录](https://community.openai.com/t/dots-are-going-global-available-in-plus-pro-business-and-enterprise-worldwide/1424021) · [功能与使用说明](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot)

## 🔎 OpenEmbed 公开多模态检索的后训练配方
<!-- source-id: openembed-training -->

**基础模型 / 多模态检索 · 8.5/10 · 建议深挖**

OpenEmbed 把文字、图片和文档页放进同一向量空间，一句问题可以直接检索扫描件中相关的页。它提供 8 亿到 90 亿参数的四档模型，并开放后训练代码、数据配方、缓存的教师向量和权重。90 亿参数版本在作者的 MMEB-V2 评测中取得图像任务 **81.1**、视觉文档 **82.4**。两组用的是不同指标。

难点是让模型判断哪一页真的能回答问题。同份报告里的两页表格可能长得很像，只差统计年份。团队把这类页面放进容易误检的负例，再让学生模型分别学习教师怎样区分正确页、怎样给其余页面排序。在论文的 20 亿参数消融中，换用这种蒸馏方式后，ViDoRe V3 比标准蒸馏多 **1.52 分**，图像分数变化小。

公开材料能用于核查检索错误发生在哪一步。教师模型自身的后训练数据仍未公开，90 亿版额外网页图像池也需要按发布说明重建。当前模型覆盖文字、图像和文档页。

[论文](https://arxiv.org/abs/2612.02432) · [训练及消融全文](https://arxiv.org/html/2612.02432v1) · [训练和评测代码](https://github.com/UCSC-VLAA/OpenEmbed) · [9B 权重](https://huggingface.co/UCSC-VLAA/OpenEmbed-9B) · [开放数据](https://huggingface.co/datasets/UCSC-VLAA/OpenEmbed-Data)

## 🤖 PoolBot 打台球时，先判断人形机器人能否挥杆
<!-- source-id: poolbot-executable-shot -->

**机器人 / 全身控制 · 8/10 · 持续观察**

北大团队让模拟的 Unitree G1 在 **512 局**留出测试中打完 **405 局**，每局清掉八颗目标球。它同时规划母球怎样出杆、机器人站到哪里。机器人还没走过去，系统就先排除够不到或会让球杆碰台边的打法。走到实际位置后再复核，出杆后用新球位重新规划。

最有解释力的是拿掉提前做的运动学筛选。机器人到位后仍会复核，最终清台率却从 **79.1%** 降至 **55.7%**。这是因为它容易走到一个实际打不了球的位置，再耗费步数重选。对其他长程操作，规划阶段就纳入身体限制，也可能比到现场再纠正更有效。

全程在仿真，球位直接从模拟器读取。规则没有开球和对手，球杆固定在机器人前臂。仓库提供评估实现，策略权重和训练代码待开放。

[论文](https://arxiv.org/abs/2612.01696) · [实验与失败案例](https://arxiv.org/html/2612.01696v1) · [评估代码](https://github.com/Alice-in-oven/PoolBot)

## 📐 Agent2Figure 先写图的结构，再编译成可改的矢量图
<!-- source-id: agent2figure-editable -->

**AI for Science / 科研制图 · 8/10 · 持续观察**

Agent2Figure 试着从论文的方法部分生成可编辑的 SVG。模型先写出图里有哪些组件、哪些组件相连，以及每个元素能回到正文的哪一段。它把对齐、间距、绕线留给几何编译器。图有问题时，先修图的结构，再重新生成 SVG。

作者用同一批矢量图任务做对照。直接由模型定坐标时，五项布局检查的平均违规率是 **15.2%**。加上编译器后降至 **11.1%**，再加检查与修复后是 **6.4%**。这些数字衡量的是几何布局。图的内容是否忠实于方法，仍需要对照论文原文。作者手绘图在内容忠实度上更好，基准论文也来自单一会议。

[论文](https://arxiv.org/abs/2612.02439) · [方法、图例与消融](https://arxiv.org/html/2612.02439v1) · [实现与说明](https://github.com/Enderfga/Agent2Figure)

## 今日主线

Freehand 的实验提醒我们，框架给模型规定的步骤也有成本。PoolBot 和 Agent2Figure 则展示了约束何时值钱。能否绕开台边挥杆、图上元素是否重叠，都有明确规则可核对。设计智能体时，可以先问哪些决定要结合现场信息，哪些条件值得单独检查，再看每一层做得对不对。

## 推荐阅读

先读 Freehand 的同模型对照，再读它在低档模型上的反转。想看约束改变结果的具体证据，可以对照 PoolBot 的清台率和 Agent2Figure 的矢量图消融。

点击文末“阅读原文”，可查看本期全部原始资料。
