---
title: OpenAI 重建冷冻电镜结构，AlphaFold 预测细胞信号连接
author: Juju Radar
summary: 冷冻电镜 Agent 从真实原始数据重建结构，AlphaFold Kinome 缩短激酶候选名单；另看 Gemini 转写、WeMM 音视频检索、SpatialRT 仿真和 MixLoop 混合深度服务。
sourceUrl: https://www.asteronline.cn/juju-radar/2026-12-11/
sourceNote: 检索窗口为北京时间12月10日07:00至12月11日07:00。六项当前节点，无超窗补看；五项仅日期精度保留小时不确定性。WeMM模型仓库7日建立、README新闻标8日，本窗采用10日Omni推理与服务代码、GGUF运行时和新报告交付。SpatialRT代码较早，论文为10日cs.LG新提交，cs.AI交叉列表；MixLoop为10日cs.LG新提交，cs.DC交叉列表。论文提交日不等于公开日。OpticsLab为10日修订列表、原稿9日已公开，仅留研究扩展，不当新首发。所有性能为原作者实验，本期未独立复现；Kinome全部预测下载未逐项审计。
editorialStatus: reviewed
---

# OpenAI 重建冷冻电镜结构，AlphaFold 预测细胞信号连接

<!-- reading-stats -->约 3,200 字 · 阅读约 11 分钟<!-- /reading-stats -->

Juju Radar · 2026 年 12 月 11 日

## 本期导读

今天两项生物研究分别处理“怎样看清结构”和“结构之间怎样发生作用”：OpenAI 的 Agent 自己写代码分析冷冻电镜数据，AlphaFold Kinome 给未知调节关系列出实验候选。转写、跨模态检索、机器人仿真和循环模型服务也有新进展，几项工作都具体改变了处理数据的方式。

## 🔬 OpenAI：写代码重建冷冻电镜结构，难点仍在科学判断
<!-- source-id: cryoanalysisbench-release -->

**AI for Science / 结构生物学 · 9/10 · 建议深挖**

OpenAI 与 Ligo Biosciences 公布 CryoAnalysisBench，用 100 项任务评估 Agent 能否分析冷冻电镜数据。显微镜得到的是大量噪声很强的二维影像，要经过运动校正、挑选和分类颗粒、三维重建，再把原子模型放进密度图。GPT-6.2 Astra 在隔离的 Codex 环境里自行编写分析程序，根据中间结果决定下一步，评测参考结构保留在环境外。

一个具体案例是 20S 蛋白酶体：面对 **1.7 TB、1,173 段原始电影数据**，Astra 用 3.5 小时得到 2.03 埃的重建结果，专家参考结果为 2.10 埃。它通常重新实现已有算法，并在成功轨迹中用留出的数据检验校正是否有效。这里的重要变化，是 Agent 能把数据处理步骤组织成程序，再根据图像反馈修正流程；底层数值库、CPU 和 GPU 仍然存在。

原论文也提供了宣传标题容易略过的反例。Astra 在小、非对称、低信号的复合物上表现较差，会把应当舍弃的坏颗粒留进后续重建。原子模型“放得像”也不代表几何合理：不用 Coot 时，30 项中有 27 项的多项几何指标差于专家；加入 Coot 及其配套约束、验证工具后，平均模型构建奖励从 **0.76 升到 0.90**。专业工具仍能补足它的弱项，“不用专用软件”不能概括成所有步骤都更好。

[研究介绍](https://openai.com/index/reconstructing-molecular-structures-with-ai/) · [完整预印本](https://cdn.openai.com/pdf/cryoanalysisbench.pdf)

## 🧬 AlphaFold Kinome：给未知的磷酸化位点列出候选激酶
<!-- source-id: alphafold-kinome-release -->

**AI for Science / 生物医药 · 9/10 · 建议深挖**

细胞靠激酶给蛋白质的特定位点加上磷酸基团，调节它们的活性和相互作用。大量位点已经被发现，却不知道由哪种激酶负责。AlphaFold Kinome 基于 AlphaFold 3 的结构表征，把激酶、完整靶蛋白和催化辅因子一起考虑，除了位点附近的短序列，也学习远处的对接结构怎样影响识别。

在 617 个保留的人类测试位点上，它对 372 种活性丝氨酸／苏氨酸激酶排序，已知真激酶的排名中位数从短肽筛选模型的 **33 降到 12**。模型还给出位点信任等级，最低等级建议暂不采用预测。团队称，与 EMBL-EBI 一起提供六个物种超过 1.5 亿条预测，让研究者先缩小候选范围，再安排实验。

这项工作已有一部分活细胞验证：模型没有用酵母数据训练，研究者据其预测关停裂殖酵母的 Ark1 激酶，观察到新预测靶标的磷酸化迅速下降。但三维上能够结合，只是细胞内发生作用的必要条件，还要看它们是否在同一组织、位置和时间出现。当前范围限于丝氨酸／苏氨酸激酶，不含酪氨酸激酶；它适合生成和筛选假设，大批预测仍需实验检验。

[研究介绍](https://deepmind.google/blog/alphafold-kinome-mapping-the-internal-wiring-of-the-cell/) · [完整预印本](https://storage.googleapis.com/deepmind-media/DeepMind.com/Blog/alphafold-kinome-mapping-the-internal-wiring-of-the-cell/Structure-based%20prediction%20of%20kinase%20signalling%20across%20evolution.pdf) · [AlphaFold 数据库](https://alphafold.ebi.ac.uk/)

## 🎙️ Gemini 转写分成实时与长录音两条工作流
<!-- source-id: gemini-transcribe1-release -->

**视觉视频语音 / 语音识别 · 8/10 · 持续观察**

Google 发布 Gemini Transcribe Live 1 和 Gemini Transcribe 1。实时版针对 8 kHz 电话音频、噪声中的短回答和字母数字序列；批处理版支持最长 8 小时录音，并提供逐词时间戳。两者可接受最多 1,000 个自定义词，分别覆盖 88 种和 93 种语言。

这些细节会影响下游 Agent 能不能正确执行任务：账户号顺序错了、药名拼错了，即使后续推理正确，也可能处理错对象。长录音加逐词时间戳，则可以少做一部分切片、字幕对齐和检索定位工作。新模型已开始通过 Gemini API、Google AI Studio 和企业接口提供。

几项能力有各自条件：最多 8 人的说话人分离，官方限定在**少于 15 分钟的录音**，不能与 8 小时上限直接拼接成承诺；自定义词表也只是识别偏置，实际口音、背景噪声和专业词错误率仍需按业务音频测试。

[正式发布说明](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-transcribe-1/) · [开发者文档](https://ai.google.dev/gemini-api/docs/transcribe) · [企业模型说明](https://docs.cloud.google.com/gemini/platform/models/gemini/transcribe-1)

## 🔎 WeMM 把音轨一起编码进视频检索向量
<!-- source-id: wemm-omni-code-release -->

**基础模型 / 多模态嵌入 · 8.5/10 · 建议深挖**

腾讯 WeChat Vision 的 WeMM-Embedding-Omni 将文本、图像、视觉文档、音频和带声音的视频映射到同一个向量空间。相比先转写声音、再把文字和画面分开检索，这条路线让音色、环境声和画面共同参与匹配。项目覆盖 0.9B 至 35B-A3B 五档模型，本次补齐了推理示例、vLLM／SGLang 服务适配、GGUF 运行时和评测入口。

训练先做大规模跨模态对齐，再用多教师蒸馏精修，最后加入联合匹配任务；输出向量也可按需要缩小维度。作者报告，0.9B 模型在 MMEB-v3 得 58.1，35B-A3B 得 65.4。但这个综合分会把不支持的模态记为零，既体现表示能力，也体现覆盖范围，不能据此说它在每种任务上都超过专用模型。

代码还有一个实际使用细节：视频输入默认路径与联合音轨路径分开，示例要显式设置 `use_audio_in_video=True` 才一起编码声音。检索“画面里发生了什么”和“画面伴随什么声音”，可能需要不同证据。它提供的是嵌入与候选匹配能力，实际长视频仍要检验切片策略、音画同步和检索效果。

[代码、服务与示例](https://github.com/Tencent/WeMM-Embedding/blob/845ddf6d95b3f0fbe8d6af1b572a25fb037d8a11/README.md) · [技术报告](https://arxiv.org/abs/2612.15097) · [3B 模型](https://huggingface.co/tencent/WeMM-Embedding-Omni-3B)

## 🤖 SpatialRT 把静态背景只存一份，动态物体再合成
<!-- source-id: spatialrt-report -->

**机器人 / 具身仿真 · 8/10 · 建议深挖**

机器人训练需要大量并行世界，加入相机后，图形管线却常常先成为瓶颈。SpatialRT 把静态建筑、地形和光照烘焙成一份 Scene Capsule，由所有环境共享；每一步只取物理引擎给出的机器人关节、物体和其他 Agent 位姿，在 CUDA 内核中按深度合成画面。

源码文档说明，静态部分由全景 RGB-D 探针和三维距离场组成，动态三角形再投影、着色、分块，最后与背景做深度比较。这样可以绕开 Vulkan、OpenGL 和 RT 核，在 A800、H100 等计算卡上也提供视觉训练输入，减少每个世界重复维护完整渲染场景的开销。

论文的“百万 FPS”有明确配置：**RTX 4090、80×80 静态画面、多个并行环境的总吞吐量**。换成 11 关节、128×128 的机器人配置，4090 上约为 40.59 万 FPS、8,192 个环境；论文另报一项 6B 模型后训练的耦合加速为 3.3 倍。渲染吞吐、物理计算和完整训练是不同口径，不能把标题里的 200 倍直接移到所有训练任务上。

[论文](https://arxiv.org/abs/2612.14607) · [发布说明](https://github.com/xkqin/SpatialRT/blob/db4454b0f568308ca4ecc3bc36ad6dcdfb256e5a/README.md) · [架构与内核说明](https://github.com/xkqin/SpatialRT/blob/db4454b0f568308ca4ecc3bc36ad6dcdfb256e5a/docs/architecture.md)

## ⚙️ MixLoop 让不同推理深度的请求共用一个服务
<!-- source-id: mixloop-report -->

**芯片算力 / 推理服务 · 7.5/10 · 持续观察**

循环语言模型反复执行同一组层，多算几圈可以换取更多推理计算。但服务同时收到浅层和深层请求时，若都按最深配置预留缓存，轻请求也会占用多余显存。MixLoop 为每种循环深度训练独立的低秩适配器，共享冻结骨干，再按一次完整层栈的执行来调度、合批，缓存容量随深度分配。

作者在 HRM-Text-1B、Ouro-2.6B 和 L4／H100 上测试，异质计算预算下，离线吞吐最高达到对照方案的 **2.36 倍**。它把“同一模型可算不同圈数”进一步变成服务调度问题：各请求的循环历史仍须隔离，但显存容量可以共用。

深度由用户在请求进入时指定，之后保持固定，并不是模型自动识别难题或逐个 token 决定多想几圈。每一档还需要训练适配器，训练成本没有包含在吞吐倍数里。目前结果限于受测循环结构和队列条件，本期也未核到可直接下载部署的完整服务实现。

[原始论文](https://arxiv.org/abs/2612.15467)

## 推荐阅读

先读 CryoAnalysisBench 的成功与失败轨迹，再读 Kinome 的候选排序和活细胞验证：前者显示 Agent 能怎样组织数据分析，后者展示怎样把模型预测缩成值得做的实验。共同的瓶颈仍是对中间结果作判断，而不只是把计算跑完。

关注工程实现，可以接着看 WeMM 的音轨输入开关、SpatialRT 的静态缓存与动态合成，以及 MixLoop 的逐循环调度。它们分别保留检索需要的信息、共享不变的场景、减少不同计算预算之间的资源浪费，收益也要分别用检索质量、渲染吞吐和服务延迟来检验。

## 原始资料

点击文末“阅读原文”查看全部原始资料。
