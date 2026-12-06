---
title: AnyFlow 2.0 接入 ComfyUI，Qwen Code 让工具复用数据
author: Juju Radar
summary: AnyFlow 2.0 新增 ComfyUI 节点和 Gradio 演示，把已有四步 LoRA 接入同步音视频流程；Qwen Code 0.29.5 让工具调用保留中间结果，并核对子进程是否停止后再交还工作区。
sourceUrl: https://www.asteronline.cn/juju-radar/2026-12-07/
sourceNote: 检索窗口为北京时间12月6日07:00至12月7日07:00。AnyFlow论文12月3日提交、LoRA仓库12月4日建立，本期报道12月6日新增Gradio和ComfyUI代码工件，不称新论文或新权重。ComfyUI固定提交31a283088f14de4af3a6a5483e870c59b94e58e8；Qwen v0.29.5发布于12月6日15:11:43 UTC，相关PR12月4日已合并。读取原始论文、设计和源码，未独立运行生成或Linux验收。HF截止日API失败，前两日为空，周末回查12月4日50篇原始摘要与时间，另核项目工件；AI HOT失败。本期两条窗口内工件发布，无补看。
editorialStatus: reviewed
---

# AnyFlow 2.0 接入 ComfyUI，Qwen Code 让工具复用数据

<!-- reading-stats -->约 1,700 字 · 阅读约 6 分钟<!-- /reading-stats -->

Juju Radar · 2026 年 12 月 7 日

## 本期导读

AnyFlow 2.0 的四步音视频生成有了现成的 ComfyUI 流程，关键适配落在模型的输出层。Qwen Code 则让连续工具调用复用中间数据，并给部分托管任务增加工作区交还检查。两项更新都能沿着代码找到具体变化，也各自有需要满足的运行条件。

## 🎬 AnyFlow 2.0 新增 ComfyUI 节点，四步生成同步音视频
<!-- source-id: anyflow2-comfy-gradio-release -->

**视觉视频语音 / 扩散蒸馏 · 7.5/10 · 建议深挖**

AnyFlow 2.0 的论文和 LoRA 权重较早已经公开。12 月 6 日，官方仓库新增了 **ComfyUI 节点与 Gradio 演示代码**，支持 MiniMax-H3 的文本生成音视频、参考素材生成音视频两种四步流程。已有 ComfyUI 用户可以加载现成工作流和 `.pt` 格式的 LoRA，接到原生 H3 节点上，省去自己移植推理入口和输出层的工作。

四步生成的难点，是每一步要跨得更远，学生模型的中间状态容易偏离教师。论文提出“分布轨迹回归”：在学生实际走出的同一批中间状态上，既监督它怎样变化，也监督这些状态是否落在合理的分布中。作者据此报告了生成质量和多样性的改善。只模仿变化速度时，有限的几次网络计算未必足以把整条轨迹都拟合好。

节点里的一个实现细节解释了为什么不能把它当普通 LoRA 直接挂上。AnyFlow 2.0 的输出头用一组时间基函数表示一步之内的变化；这份实现设置了 128 个基。源码会先按当前采样区间的系数，把这些基对应的 LoRA B 矩阵合成一个有效矩阵，再完成低秩投影。这样无需把完整输出头逐个展开，也能让原生 H3 输出层读懂新的轨迹表示。

使用时仍需支持原生 MiniMax-H3 的 ComfyUI，以及相应底模、文本编码器和音视频解码组件。四步指采样预算，实际耗时与显存还取决于这些大模型、分辨率和视频长度；本期没有本机测速。论文主要检验四次网络评估，对一至两次的更紧预算尚未系统研究，蒸馏训练也要额外维护一个分布估计模型。

[节点说明与安装条件](https://github.com/NVlabs/AnyFlow/blob/31a283088f14de4af3a6a5483e870c59b94e58e8/README.md) · [原始论文](https://arxiv.org/abs/2612.05524) · [输出头适配源码](https://github.com/NVlabs/AnyFlow/blob/31a283088f14de4af3a6a5483e870c59b94e58e8/anyflow2/basis.py) · [在线演示](https://huggingface.co/spaces/Enderfga/AnyFlow2) · [已有 LoRA 权重](https://huggingface.co/dc-ai/AnyFlow2-LoRA-Collections)

## 🧰 Qwen Code 让工具调用复用数据，并核对子进程是否停止
<!-- source-id: qwen-code-persistent-repl-confinement -->

**Agent / Coding · 7/10 · 建议深挖**

Qwen Code 在 12 月 6 日发布的 **0.29.5** 正式版本，加入持久 JavaScript 交互环境，也就是 REPL。此前的代码调用模式每执行一次就新建沙箱；选择 REPL 后，主会话的多次调用共享一个 QuickJS 运行时。比如第一次把 JSON 日志读成数组，后续就能直接筛选、统计，再复用前面定义的函数，减少反复读文件和重新组织中间数据的工作。

聊天记录压缩后，计算对象仍能留在运行时中。框架会把可用变量名提示给模型，帮助它接着操作；提示最多列出 200 个名字、占 4,096 字节，不把对象内容重新塞回聊天。这个状态只属于当前运行中的会话：从磁盘恢复聊天会新建运行时，重置或取消正在执行的单元也会清空绑定。工具调用继续走当前权限检查，保存旧引用不能绕过已经撤销的权限。

同一版本还收录了一套需运维显式开启的托管 Shell 隔离。它面向已登记工作区根目录上的持久、会话独占 Linux 本地运行环境，给命令提供指定工作区、只读系统镜像和私有临时目录，并关闭网络。它目前只开放受限的前台 Shell；原生文件工具、后台任务和扩展等不能直接沿用这套执行入口。需要联网下载依赖的任务，也不能原样搬进来运行。

更容易被忽略的是任务如何结束。工作进程退出后，它启动的子进程仍可能继续写文件。新方案会检查原来的 Linux cgroup，也就是由内核管理的一组进程：正常交还前确认执行入口已关闭、没有多余成员；异常清理时核对原组身份和停止证据，再释放工作区。拿不到证据就保留占用，避免后续任务与残留写入者同时改文件。上游报告了真实 Linux 环境测试，本期未独立复跑；这一方案也依赖部署方正确配置镜像、进程权限和工作区存储。

[正式版发布记录](https://github.com/QwenLM/qwen-code/releases/tag/v0.29.5) · [持久运行时设计](https://github.com/QwenLM/qwen-code/blob/a0e171c6590aee49c8f4301c77daabe8f466e959/docs/design/persistent-code-mode.zh-CN.md) · [压缩与恢复提示源码](https://github.com/QwenLM/qwen-code/blob/a0e171c6590aee49c8f4301c77daabe8f466e959/packages/core/src/core/repl-request-notice.ts) · [托管 Shell 隔离设计](https://github.com/QwenLM/qwen-code/blob/a0e171c6590aee49c8f4301c77daabe8f466e959/docs/design/managed-agents/2026-11-21-managed-hosted-confinement.zh-CN.md) · [上游 Linux 测试记录](https://github.com/QwenLM/qwen-code/pull/18155)

## 推荐阅读

AnyFlow 先看节点说明中的模型清单和现成工作流，再读输出头源码；想理解四步生成的训练方法，可继续看论文第 3 节。Qwen Code 先看持久运行时设计中的“运行时与归属”，负责托管部署的读者再看“Session 交还与回收”。这些运行条件决定了新能力能否顺利接进自己的流程。

## 原始资料

点击文末“阅读原文”查看全部原始资料。
