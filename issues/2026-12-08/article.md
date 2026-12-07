---
title: Vidu S3 开放实时视频，Cohere 转写带上逐词时间戳
author: Juju Radar
summary: Cohere 转写自带时间戳，Vidu S3 开放实时数字人与视频编辑，Spirit v1.8 交付机器人权重。另看 CodeV 如何用程序检查镜头、RNA 设计的新实验，以及 vLLM 怎样让休眠推理交还显存。
sourceUrl: https://www.asteronline.cn/juju-radar/2026-12-08/
sourceNote: 检索窗口为北京时间12月7日07:00至12月8日07:00。Cohere为12月7日正式发布介绍，权重仓库较早建立；Vidu、Spirit、CodeV为窗口内新代码或权重，论文/研究介绍较早。两篇Nature Methods论文为12月7日期刊正式发表，此前已有预印本和代码；期刊页仅给日期，未推断小时级时间；vLLM为新实验披露，检查点主线功能10月已合并。HF截止日API失败，前一日50篇均回读原始摘要和提交历史，另查代码权重；AI HOT失败。读取原始论文、报告及关键实现，未独立复跑GPU或机器人实验。无超窗补看，无每日小绿书。
editorialStatus: reviewed
---

# Vidu S3 开放实时视频，Cohere 转写带上逐词时间戳

<!-- reading-stats -->约 3,100 字 · 阅读约 11 分钟<!-- /reading-stats -->

Juju Radar · 2026 年 12 月 8 日

## 本期导读

今天几项发布开始交付可检查的实现：Cohere 把文字与时间信息放进同一套转写模型，Vidu 开放实时视频的代码和权重，Spirit 则给出机器人微调入口。读这些进展时，值得同时看清三个边界：开放了哪一部分、需要什么硬件、成绩究竟测了什么。

## 🎙️ Cohere 转写自带时间戳，部署方式决定时间分辨率
<!-- source-id: cohere-transcribe2-release -->

**视觉视频语音 / 语音识别 · 8/10 · 建议深挖**

Cohere 正式介绍 **Transcribe 2 与 Transcribe 2 Nano**，分别为 20 亿和 4.5 亿参数，支持包括中文在内的 14 种语言。新意在于，模型转写文字的同时就能给出时间位置，做字幕、音频引用和片段剪辑时，可以少接一套独立的强制对齐器。

它让转写与对齐共享编码器，再增加细化边界的输出头：CTC 对齐头的时间分辨率为 80 毫秒，边界头可细化到 10 毫秒。**这个差别会随部署方式保留下来**：目前 vLLM 集成用的是 80 毫秒头，需要完整细粒度输出应看 Transformers 接口。中文和日文按 token 标时间，其他语言按词；“逐词时间戳”不能原样套到每一种语言上。

10 毫秒指输出分辨率，不代表每个词的定位误差都小于 10 毫秒。作者的词边界评测仅覆盖英语、法语和荷兰语，中文效果仍需单独验证。模型也没有原生流式解码和说话人区分；用语音活动检测切块接成 WebSocket 服务，与模型本身逐词流式输出是两件事。本期未独立测速。

[正式发布介绍](https://cohere.com/blog/transcribe-2) · [完整模型与接口](https://huggingface.co/CohereLabs/cohere-transcribe-2.0) · [Nano 模型](https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano) · [技术报告](https://cohere.com/research/papers/cohere-transcribe-2-0-robust-speech-recognition-with-timestamps-2026-12-07)

## 🎬 Vidu S3 开放 Avatar 与 Editing，实时运行仍需多卡
<!-- source-id: vidu-s3-code-weights -->

**视觉视频语音 / 实时视频 · 8/10 · 建议深挖**

Vidu S3 新公开的是 **Avatar 数字人和 Editing 视频编辑的推理代码与权重**。前者让人物跟随语音说话、行动和切换道具，后者按文字或参考图修改正在输入的视频。论文还讨论代码驱动游戏，但不能把它算进这次开放的权重清单。

实时生成需要处理一段、输出一段，模型不能等整条视频齐全再统一计算。Vidu 用分块因果注意力保留过去的信息，并沿用 Self-Replay Forcing：先让学生生成自己的历史，再抽取其中一小段做可微重放训练，让它学会应对自己已经产生的偏差。主干负责生成较低分辨率内容，后接一步细化器补细节；Editing 还让输出帧与同一时刻的源帧对齐，以保留原动作和时间关系。

公开实现让开发者能检查从输入、生成到浏览器播放的整条链路，但运行门槛依然明显。**Studio 随附配置用 8 张 NVIDIA GPU，建议每卡至少 32GB 显存；离线命令行配置用 4 张卡**，模型文件还需约 70—150GB 磁盘。实时 1080p 是作者在相应配置下的能力，不能换算成一张消费卡即可运行。项目采用自己的社区模型许可证，包含地域和商业使用条件，部署前还需逐项核对。

[代码与运行条件](https://github.com/shengshu-ai/Vidu-S3/blob/8bbc0e7fa769264212d85b4ab2eb1d3572b6bf85/README.md) · [模型权重](https://huggingface.co/GensPI/Vidu-S3) · [原始论文](https://arxiv.org/abs/2612.05429) · [许可证](https://github.com/shengshu-ai/Vidu-S3/blob/8bbc0e7fa769264212d85b4ab2eb1d3572b6bf85/LICENSE)

## 🤖 Spirit v1.8 开放权重与微调入口，重点是数据效率
<!-- source-id: spirit18-code-weights -->

**机器人 / 具身 · 8/10 · 建议深挖**

Spirit v1.8 的研究介绍此前已经发布，这次新增的是代码、Franka 与 Moz1 机器人权重，以及训练和微调示例。模型将 Qwen3-VL-4B 视觉语言主干与动作专家结合，通过流匹配生成动作；团队重点改进数据质量、不同机器人之间的坐标对齐，以及训练数据的混合方式。

最容易被误读的数字是“500 小时超过旧版 5,000 小时”。研究介绍比较的是相近模型规模下的**动作预测误差**：更合适的数据与训练方式，使新模型用较少数据达到更低误差。它说明原始数据小时数不足以衡量训练价值，不能解读成机器人任务成功率提高十倍。

作者另报告，适配 Moz1 后，在未见任务测试中成功率为 40.4%；这与预测误差是另一套评价，也不等于换一台机器人就能直接使用。代码提供微调入口，实际落地仍要对接机器人观测、控制接口与动作空间，并检查本机安全约束。本期核查了研究介绍、模型卡和实现，未复现实机结果。

[代码与微调示例](https://github.com/Spirit-AI-Tech/spirit-v1.8/blob/7eeaa12cba5a5c376ddd3fcf52fddec3b88709ce/README.md) · [研究介绍与评测](https://www.spirit-ai.com/research/spirit-v1-8) · [Franka 权重](https://huggingface.co/Spirit-AI-robotics/Spirit-v1.8-Franka) · [Moz1 权重](https://huggingface.co/Spirit-AI-robotics/Spirit-v1.8-Moz1)

## 🧩 CodeV 先写程序排动作，再检查画面是否照做
<!-- source-id: codev-harness-release -->

**Agent / Coding / 视频生成 · 7.5/10 · 建议深挖**

要求人物先向左走、再拿起物体，或在多个镜头中保持相对位置，纯文字生成视频往往难以稳定照做。CodeV 先让编码代理搭建可执行的 3D 代理场景，把动作、角色与相机安排成程序，再用这些中间画面约束最终视频。本期新增的是 **CodeV-Harness 的实际代码**，较早的论文是理解方法的依据。

这条路线的价值，是一部分要求可以直接检查。仓库里的 `shot_verify.py` 会把声明的镜头要求与实际轨迹逐项比较，报告期望值、测量值、差值和是否通过；另一层验证器同时看数值测试与画面，发现问题后交还给负责镜头规划或写代码的代理。比如人物左右关系错了，就有机会回到场景程序修正，而非把整段视频盲抽一遍。

仓库保留的示例能在不接模型 API 的情况下重放；生成新场景仍需支持视觉与工具调用的模型。也要分清公开范围：**有了 Harness，不代表论文中的写实扩散渲染模型和完整基准已经全部开放**。即便代理场景符合数值约束，最后生成的写实画面是否保持了这些约束，仍需继续检查。

[新公开的 Harness](https://github.com/robingg1/CodeV/blob/28c05b8227273a5b027fb0a083af18f38817118a/harness/README.md) · [原始论文](https://arxiv.org/abs/2612.07890) · [镜头测量源码](https://github.com/robingg1/CodeV/blob/28c05b8227273a5b027fb0a083af18f38817118a/harness/pvgharness/checks/shot_verify.py) · [验证器源码](https://github.com/robingg1/CodeV/blob/28c05b8227273a5b027fb0a083af18f38817118a/harness/pvgharness/agents/verifier.py)

## 🧬 RFDpoly 与 NA-MPNN：先设计核酸形状，再寻找序列
<!-- source-id: rfdpoly-namppn-journal -->

**AI for Science / 核酸设计 · 8/10 · 建议深挖**

两篇在 Nature Methods 正式发表的工作，把结构设计进一步扩展到 RNA、DNA 及核酸蛋白复合物。此前已有预印本和代码，这次的新节点是期刊发表，页面只标出 12 月 7 日，没有小时级时间。

两套工具分工明确：**RFDpoly 生成骨架形状，NA-MPNN 为给定结构寻找合适序列**。前者要处理核酸比蛋白质更灵活的骨架与扭转自由度，也可用局部结构等条件引导生成；后者将几何环境表示为图，通过消息传递设计碱基序列，并研究蛋白与 DNA 的结合特异性。形状与序列分开设计，再交给实验筛选，使新结构有机会真正做出来。

一组容易传播的结果是：50 个预先筛选的、长 240 个核苷酸的 RNA 设计中，42 个达到 SHAPE-seq 与 OpenKnot 分析的指定阈值。这主要支持**二级结构是否符合设计**，不等于 42 个完整三维结构都被高分辨率确认。论文另对部分样本做了电镜或晶体学验证；设计成功也还不能推出药物有效或具备临床价值。

[RFDpoly 论文](https://www.nature.com/articles/s41592-026-03340-2) · [NA-MPNN 论文](https://www.nature.com/articles/s41592-026-03313-5) · [结构生成代码](https://github.com/RosettaCommons/RFDpoly) · [序列设计代码](https://github.com/baker-laboratory/NA-MPNN) · [研究机构介绍](https://www.ipd.uw.edu/2026/12/researchers-leverage-ai-protein-design-to-create-novel-rna-structures/)

## 💾 vLLM 让休眠推理交还显存，收益要看训练批量门槛
<!-- source-id: vllm-sleep-checkpoint-report -->

**芯片算力 / 训练推理调度 · 8/10 · 建议深挖**

强化学习中，推理生成样本与训练更新权重可以轮流用同一批 GPU。问题是推理进程“睡着”后，CUDA 上下文、计算图和通信状态仍可能占住显存。vLLM 新披露的实验，在 GB300 节点上把一个 DeepSeek-V4.1-Flash 配置的休眠占用，从最忙 GPU 上的 16,730 MiB 降到约 **3 MiB**。

它先卸载权重和缓存，再用 CUDA 检查点把剩余 GPU 状态移到主机，恢复时保留地址与计算图、重建通信资源。单机检查点功能较早已合入主线；本次文章进一步披露了残留显存、主机内存和多卡通信的排查及实验。完整低占用结果仍依赖额外补丁与驱动设置，部分多卡方案尚未合入；主线受限配置还可能因关闭通信优化而降低解码速度。

**腾出的显存也不等于同倍数提速。** 作者用 46B 模型做训练测试，跨过能将微批量从 1 增至 2 的门槛后，吞吐提高约 6%—7%；再释放更多显存，增益不到 1%。它的意义在于训练与推理更充分共用硬件，不能读成模型运行只需 3 MiB，或推理进程可跨主机无条件迁移。本期未独立复测。

[实验、配置与限制](https://vllm.ai/blog/2026-12-07-sleep-whole-gpu) · [主线检查点功能](https://github.com/vllm-project/vllm/pull/64186) · [作者实验版本](https://github.com/aoshen02/vllm/tree/143e7db7d)

## 推荐阅读

想动手，先看 Cohere 模型卡里的时间戳接口、Vidu 的硬件表和 Spirit 的微调示例。想理解方法，CodeV 的镜头测量源码比效果视频更能解释其可控性；两篇核酸论文则值得把“设计目标—验证手段—实验结论”对应着读。

## 原始资料

点击文末“阅读原文”查看全部原始资料。
