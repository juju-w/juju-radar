---
title: 每次只用 67 亿参数，为什么 Mistral 5 Nano 要下载 63 GB？
author: Juju Radar
summary: 拆开 Mistral 5 Nano 的权重索引，看清单卡推理需要装下什么。再看 NVIDIA 如何测出 3.3 倍出图速度，以及 Claude Conjectures 怎样资助外部验证。
sourceUrl: https://www.asteronline.cn/juju-radar/2026-12-18/
sourceNote: 北京时间 12 月 17 日 07:00 至 18 日 07:00。Mistral 与 NVIDIA 按公告时间计，Anthropic 只标 12 月 17 日，截止前已查到原文，首发时刻未明。性能数据来自厂商，未经独立复测。评分为编辑判断，AI 辅助检索与编辑。
editorialStatus: reviewed
---

# 每次只用 67 亿参数，为什么 Mistral 5 Nano 要下载 63 GB？

Juju Radar · 2026 年 12 月 18 日

## 本期导读

假如你看到一款模型每次只用 67 亿个参数，又看到它用了 4 位量化，顺手一乘，算出约 3.35 GB。可等你去下载，光第一个文件就有 20 GB。

今天发布的 Mistral 5 Nano 正好能把这笔账算清楚。同一天，NVIDIA 公布了一组出图测试，里面也藏着一个容易忽略的条件。最后看一项科研资助计划，Anthropic 希望连没能证实猜想的结果也能公开。

## 🧮 Mistral 5 Nano 每次激活 67 亿参数，权重为什么有 63 GB

<!-- source-id: m5 -->
**前沿模型 / 开放权重 · 9/10 · 建议深挖**

[Mistral 的公告](https://mistral.ai/news/mistral-5)把两款预览模型的参数量取了整。翻开[Nano 模型卡](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview)和[Flash 模型卡](https://huggingface.co/mistralai/NemoChonk-Flash-422B-A24B-Preview)，可以看到更精确的数字。

| 预览模型 | 总参数 | 每个词元激活的参数 |
| --- | ---: | ---: |
| Mistral 5 Nano | 952 亿 | 67 亿 |
| Mistral 5 Flash | 4,221 亿 | 241 亿 |

差距来自混合专家架构。打开 Nano 的[配置文件](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview/raw/main/params.json)，里面有三项很直观的数字。模型在相应的层里有 512 个可供选择的专家，每处理一个词元，从中挑出 10 个，另外还有一个共享专家。这里的专家是分工不同的神经网络模块。

第一个词元用过的那 10 个专家，第二个词元未必还用。要让下一步随时能选到别的专家，部署时就得考虑其余权重放在哪里。即使把一部分放到主存，也要算上搬运的时间。直接用 10 除以 512 也算不出模型的激活比例，注意力等部分同样参与计算。

下载量可以直接查。Nano 的[权重索引](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview/raw/main/consolidated.safetensors.index.json)列出 63,283,851,710 字节，约 63.3 GB。对照[仓库文件清单](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview/tree/main)，四个权重分片分别约为 20、20、20 和 3.31 GB。开头那笔估算只算了一步用到的参数，还假定所有参数都用同样的位宽存储。

模型卡列出单张 H100 或 H200 的部署选项，也列出约百万词元的上下文上限。要把这两个条件放在一起用，还得给对话缓存和计算临时空间留显存。选卡前，可以拿一条典型长对话试跑，再把并发从一路加到四路，分别记下峰值显存和等到第一个字的时间。

## 💾 llama.cpp 可以按剩余内存配置专家缓存

<!-- source-id: fit -->
**开源工具 / 本地推理 · 8/10 · 建议深挖**

今天的另一份更新恰好在处理专家放在哪里的问题。按[llama.cpp 发布说明](https://github.com/ggml-org/llama.cpp/releases/tag/b13435)，在 b13435 版中启用 `--moe-cache-fit`，程序会参考显卡还剩多少空间、主机还有多少内存以及 CPU 的情况，替用户补上尚未指定的缓存和线程等参数。

[对应提交](https://github.com/ggml-org/llama.cpp/commit/0c93da0d76cbbb62489684e048407cfeff73bd31)还做了一件便于复查的事。程序会把选择结果和等效命令一起写进日志。今天一台空闲的机器，明天可能有别的程序占着显存。把两次日志放在一起，就能看出两次运行时有多少专家留在主机端。

自动估算容量时，程序还不知道你的下一批请求会反复用到哪些专家。实际速度仍要用常见请求测。这里讨论的是混合专家模型的一般部署问题，本期没有用 llama.cpp 加载 Nano 的预览权重。

## 🎨 同一张显卡，生成一张图从 5.72 秒缩到 1.73 秒

<!-- source-id: rtx -->
**视觉生成 / 推理 · 8/10 · 持续观察**

[NVIDIA 技术博客](https://developer.nvidia.com/blog/cut-diffusion-model-latency-on-rtx-gpus-with-torch-tensorrt-rtx/)选了 FLUX 3 Image Klein 的 FP8 版本，在一张 RTX PRO 6000 Blackwell 工作站显卡上生成 1024 × 1024 的图片。PyTorch 直接执行需要 5.72 秒，用 Inductor 编译后是 5.04 秒，换成 Torch-TensorRT-RTX 是 1.73 秒。公告里的约 3.3 倍，比较的是第一种和第三种。

加速集中在一个反复执行的步骤。这个模型每出一张图，都要调用 16 次去噪网络。团队把它提前编译，再放回原来的生成流程。哪怕一次只省一点时间，一张图里也能省上 16 次。NVIDIA 在仓库里提供了[演示代码](https://github.com/NVIDIA/TensorRT-RTX/tree/main/demo)。

计时从预热之后才开始。每种配置分五轮，每轮生成 16 张图，取五轮的中位数。每个进程只做一次提示词编码。批量出图的团队可以参考这组数。要是用户打开软件只做一张海报，就得把加载、编译和首次编码都算回去。

## 🔬 Claude Conjectures 公开数百条猜想，资助研究者验证

<!-- source-id: con -->
**AI for Science / 科研资助 · 8/10 · 持续观察**

据[Anthropic 公告](https://www.anthropic.com/conjectures)，研究团队用 Claude 分析公开科学数据，从数万条候选中挑出数百条生物学猜想，放进[公开目录](https://conjectures.claude.com/)。公司同时宣布提供最高 1 亿美元的资助，供研究者申请。这个数字是计划上限，实际发放金额尚未核实。

有些猜想可能是错的，有些可能早有人研究过。公告里最值得跟踪的一条约定，是 Anthropic 请受资助者在六个月内公开结果，包括没能支持原猜想的结果。研究者保留成果，也自行决定发表内容。

如果目录只更新成功案例，后来的人依然很难判断一条猜想是没人试过，还是试过却没有得到预期结果。等第一批项目有了回音，可以看看目录能不能把这两种情况区分开来。

## 今日主线

一台机器能不能用起来，可以分三次量。加载前看权重有多大，第一次请求看要等多久，连续运行再看每次省下多少时间。假如一次编译多花了 60 秒，之后每张图省 4 秒，就得出到第 15 张才能抵掉这笔时间。这里的 60 秒是假设，实际做决定要换成自己机器上的计时。

## 推荐阅读

先在 Nano 的权重索引里找 `total_size`，再对照 llama.cpp 提交里的内存估算。做图片生成的读者，可以直接看 NVIDIA 文章的测量方法。关心科研资助，可以从 Anthropic 公告末尾的结果公开约定读起。
