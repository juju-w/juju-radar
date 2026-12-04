---
title: 千问开放 Qwen4-35B-A3B，SGLang 发布 1.0
author: Juju Radar
summary: 千问公开支持百万词元上下文的多模态权重，SGLang 1.0 能从磁盘按需读取专家。另看并行文字生成、GPU 算子证明、世界模型的长程回访，以及机器人的视觉历史。
sourceUrl: https://www.asteronline.cn/juju-radar/2026-12-05/
sourceNote: 检索窗口为北京时间12月4日07:00至12月5日07:00。四篇预印本按 arXiv 12月4日官方公告批次计，提交时间另记。Qwen 的同日发布由模型仓库及 Ollama 稳定版公告交叉核对。本期无补看。
editorialStatus: reviewed
---

# 千问开放 Qwen4-35B-A3B，SGLang 发布 1.0

<!-- reading-stats -->约 2,600 字 · 阅读约 9 分钟<!-- /reading-stats -->

Juju Radar · 2026 年 12 月 5 日

## 本期导读

Qwen4-35B-A3B 名字里的 35B 指模型主干，旁边还有一张约 200 亿参数的词组表。SGLang 1.0 则让模型按需从磁盘读取专家权重。还有四项研究，分别看语言模型能否同时生成多个词元，怎样验证 GPU 算子结果，世界模型能否认出十分钟前经过的地点，以及机器人怎样利用刚才的画面完成下一步。

## 🧠 Qwen4-35B-A3B 开放权重，主干之外还有大词表
<!-- source-id: qwen4-a3b-open -->

**基础模型 / 多模态 · 9.5/10 · 建议深挖**

千问开放了 Qwen4-35B-A3B 权重，采用 Apache 2.0 许可。它接受文字、图片和视频，输出文字，原生上下文为 **1,048,576 个词元**。Ollama 0.40.21 同日加入支持，Hugging Face 与千问的联合发布也提供了本地量化和服务端部署入口。

模型每四层重复一组处理方式。前三层沿着输入更新一份固定大小的状态，第四层从历史里选出相关位置，再对这些位置做注意力计算。发布材料还披露，约 **350 亿**参数的主干之外，有一张约 **200 亿**参数的词组嵌入表。模型处理词元时只需查相邻词组对应的少量表项。这种查表和每次调用少量专家，都能减少每个词元需要动用的权重。

本地部署仍要给整份模型、可能卸载到系统内存的词组表，以及长提示产生的缓存分别留空间。多数时候，量化版本、设备和服务框架决定了实际能开多长的上下文。

[千问模型卡和权重](https://huggingface.co/Qwen/Qwen4-35B-A3B) · [架构与部署](https://huggingface.co/blog/qwen4) · [千问项目](https://github.com/QwenLM/Qwen4) · [GGUF 权重](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF) · [Ollama 支持](https://github.com/ollama/ollama/releases/tag/v0.40.21)

## ⚙️ SGLang 1.0 更新服务兼容规则并接入磁盘专家分页
<!-- source-id: sglang-10-release -->

**芯片算力 / 推理框架 · 9/10 · 建议深挖**

SGLang 1.0 发布稳定版。新 Rust 路由器负责把请求分给后端推理进程，Rust HTTP 前端仍在试验。部分旧参数以前会被调整或忽略，升级后会在启动时或收到请求时明确报错。管理接口也改为要求单独的管理密钥。

另一个实用变化是把混合专家模型的部分权重放在磁盘上，等需要该专家时再读。项目方给了一个具体的测量。用 **16 GB 显存**的 RTX 5070 Ti 和 **62 GB 系统内存**运行 167 GB 的 DeepSeek-V4-Flash 检查点，输出约 **14 个词元每秒**。这能把试跑所需的显存门槛压下来，但磁盘读得多慢、常用专家能留在内存多久，会直接影响每步耗时。相同显存的机器也可能跑出很不同的速度。

[SGLang 1.0 发布与迁移说明](https://github.com/sgl-project/sglang/releases/tag/v1.0.0) · [路由器发布包](https://pypi.org/project/sgl-router/0.1.0/) · [磁盘分页实现记录](https://github.com/sgl-project/sglang/pull/49195)

## ✍️ FLUNG 8B 试验在一块文字里并行去噪
<!-- source-id: flung8b-flow -->

**基础模型 / 语言生成 · 8.5/10 · 建议深挖**

Black Forest Labs 公布了从头训练的语言模型 FLUNG 8B。它把 **128 个词元**放进一个块里，同时逐步去掉各位置的噪声。块完成后再生成下一块。作者在 10 亿参数的受控对照中固定了数据和训练预算，并行程度提高时，连续去噪模型的质量比离散扩散对照下降得慢。

8B 版本进一步通过蒸馏跳过部分中间步骤。作者在 32 步加提前停止的设置中报告，每次前向计算最多约产出 **6.5 个词元**。这个数字由生成长度和去噪次数算出。实际耗时还受每一步的计算量和推理框架影响。论文里，FLUNG 在多数任务上仍落后较强的自回归参考模型。公开权重适合用来复查这个取舍。

[论文](https://arxiv.org/abs/2612.06003) · [训练与采样对照](https://arxiv.org/html/2612.06003v1) · [Black Forest Labs 研究页](https://bfl.ai/research/flung) · [权重与推理实现](https://huggingface.co/black-forest-labs/flung-8b)

## 🔍 TensorLean 直接验证编译后的 GPU 算子
<!-- source-id: tensorlean-gpu-proof -->

**芯片算力 / 算子正确性 · 9/10 · 建议深挖**

同一个 GPU 算子会针对不同精度、芯片或切块方式编译出不同版本。TensorLean 直接读编译后的 PTX 中间代码，再用张量级规格描述结果应该怎么算。它检查并发访问有无冲突、计算能否结束、结果是否符合数学规格，以及浮点误差是否在允许范围内。数学规格中的计算规则可以在多个版本之间复用。

作者评估了 FlashAttention、DeepGEMM 和 Liger Kernel 中 **143 个算子**的 **2,078 个编译实例**。论文表 4 里，**1,180 个**通过全部四类检查，888 个涉及作者归纳的 66 项正确性问题，另有 10 个超出工具范围。作者已把问题报给上游。结论取决于给定规格和编译配置，论文的方法主要覆盖单 GPU 上的确定性算子。

[论文](https://arxiv.org/abs/2612.05654) · [论文与实验表](https://arxiv.org/html/2612.05654v1) · [项目说明](https://tensorlean.ai/) · [Lean 规格与证明](https://github.com/TensorLean/TensorLean)

## 🎥 WBench-Long 测世界模型能否走回十分钟前的地方
<!-- source-id: wbench-long-revisits -->

**视觉视频 / 交互世界模型 · 8.5/10 · 建议深挖**

WBench-Long 用 **840 段路线**评测 **17 个开放权重模型**，时长从一分钟到一小时。测试要求模型按指令离开一个地点，再用反向动作返回。评测先检查模型是否真的走过这段路，再判断回来的画面是否还能认出原来的地方。镜头原地不动，即使前后画面很像，也无法靠这一点通过检查。

表现最好的 WorldCrafter 在相隔半分钟到两分钟的回访中有 **82.52%** 通过，超过十分钟时降到 **19.39%**。如果还要求估计出的相机位置和朝向接近原点，同一组长回访降到 **5.58%**。这组数字来自合成静态场景，且几何判断依赖相机运动估计。对于交互视频，持续生成、听从方向和记住地点值得分别验收。

[论文](https://arxiv.org/abs/2612.05396) · [回访分组与局限](https://arxiv.org/html/2612.05396v1) · [项目演示](https://meituan-longcat.github.io/WBench/long/) · [评测代码](https://github.com/meituan-longcat/WBench/tree/main/wbench-long)

## 🤖 SageVLA-A2 用视觉历史辅助机器人执行新指令
<!-- source-id: sagevla-a2-history -->

**机器人 / 视觉语言动作 · 8.5/10 · 持续观察**

SageVLA-A2 同时读取当前和过去画面，推断哪些步骤已经完成、接下来需要做什么，再把模型输出转成连续动作。作者用同一套预训练权重，在 ARX-ACONE 和 ARX-LIFT2 上测试新的叠杯、倒液体等指令。这两款机器人在预训练时见过。多步任务的指标是完成步骤的平均比例，能区分卡在中间和完全失败。

另一个经过微调的抓钉实验更直观。作者把钉子放在训练没用过的高度，首轮失败的 12 次里，模型利用过去画面在第二次补救了 **11 次**。开放权重和部署说明可用于复核。新任务、新物品和换一款机器人，仍是三个不同难度的测试。

[论文](https://arxiv.org/abs/2612.06090) · [真机任务与实验全文](https://arxiv.org/html/2612.06090v1) · [项目演示](https://sage-physicalai.github.io/sagevla-a2) · [代码](https://github.com/Sage-PhysicalAI/SageVLA-A-series) · [基础权重](https://huggingface.co/InternRobotics/SageVLA-A2-base)

## 今日主线

Qwen4 和 SGLang 都把部分权重访问从每步计算里拆了出来。前者让词组表按行查，后者让放不下的专家从磁盘按需读。部署时可以先看权重各放在哪，再看长提示的缓存和一项完整任务要等多久。WBench-Long 对视频也做了相似的拆分，把一小时能否持续生成、走得准不准、回来的地方是否还认得，放在不同测试里看。

## 推荐阅读

做本地推理，先看 Qwen 架构里的词组表和 SGLang 1.0 的升级说明。做算子或模型运行时，可读 TensorLean 的表 4。关注世界模型的话，从 WBench-Long 的分段回访结果看起。

点击文末“阅读原文”，可查看本期全部原始资料。
