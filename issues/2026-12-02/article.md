---
title: 亚马逊开放 Ergo 权重，英伟达与 Cerebras 分拆推理
author: Juju Radar
summary: 亚马逊发布 Ergo 和专用解码芯片，英伟达与 Cerebras 用两种设备处理同一次推理。另看 Step 5 正式 API、机械臂的分段训练、论文引文核验及无梯度权重编辑的反例。
sourceUrl: https://www.asteronline.cn/juju-radar/2026-12-02/
sourceNote: 检索窗口为北京时间12月1日07:00至12月2日07:00。Harness²和权重编辑论文按arXiv官方公告批次计。Step 5部分合作渠道更早开放，本期记录正式API与评测披露。引文核验报告保留报告原日期。本期无补看。
editorialStatus: reviewed
---

# 亚马逊开放 Ergo 权重，英伟达与 Cerebras 分拆推理

<!-- reading-stats -->约 2,700 字 · 阅读约 9 分钟<!-- /reading-stats -->

Juju Radar · 2026 年 12 月 2 日

## 本期导读

亚马逊公开 Ergo 权重，还展示了把逐词元生成交给专用芯片的方案。英伟达与 Cerebras 用另一种硬件组合拆分同一过程。阶跃公布 Step 5 正式 API。另外三条看具体任务怎么验收：机械臂差在定位还是动作，论文引用能否回到原文，以及直接改权重为什么能改善文字识别，却让一组数学测试掉分。

## ⚡ 亚马逊开放 Ergo 权重，用 SRAM 加速生成
<!-- source-id: amazon-ergo-sram -->

**基础模型 / 推理部署 · 9.5/10 · 建议深挖**

亚马逊把 Ergo 上线到 Bedrock，并发布了量化权重供自托管。它是一个混合专家模型，总参数 1.1 万亿，每个词元激活约 550 亿参数。亚马逊公布的 DeepSWE 首次尝试通过率为 74.2%，同表的 Kimi K3.1 Pro 为 77.9%。这是亚马逊跑出的对照，覆盖的是指定软件工程任务。

真正值得单独看的是解码芯片。推理先读完整提示，生成供后续计算复用的缓存，再一步步吐出词元。Trainium3SR 让 Trainium3 读提示，由配有片上静态随机存储器（SRAM）的专用芯片接手生成，目标是减少等待权重数据搬运的时间。亚马逊称标准 Bedrock 上的 Ergo 每秒输出超过 400 个词元，两种芯片配合的预览环境最高可到 2,200 个。

后一个数字来自有限预览。对部署团队，首词元等待、持续输出速度和整项任务耗时值得分别测。自托管也有独立的许可条件，面向第三方提供模型服务的企业需核对营收条款。

[Ergo 发布与评测](https://www.aboutamazon.com/amazon-ergo) · [模型权重](https://huggingface.co/Amazon-FMR/Ergo) · [Trainium3SR 说明](https://www.aboutamazon.com/news/aws/aws-trainium3sr-ai-inference-chip) · [Bedrock 上线公告](https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-ergo-open-weight-foundation-model-amazon-bedrock/) · [权重许可](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0-license.html)

## 🧩 英伟达处理提示，Cerebras 接手生成
<!-- source-id: nvidia-cerebras-split -->

**芯片算力 / 分离式推理 · 9/10 · 建议深挖**

英伟达与 Cerebras 公布的首套设计，让 GB300 NVL72 处理输入，再把注意力计算留下的键值缓存传给 Cerebras CS-3，由后者逐步生成词元。Dynamo 负责调度，Cerebras 的 KVPortal 负责把缓存经低时延网络转过去。同一批 GPU 还可以在预填充需求较低时分给其他任务。

交接的代价会随请求变化。提示很长、回答很短的时候，系统可能先花不少时间把缓存送过去，解码端能省下的时间则有限。推理链长、输出较多时，生成侧提速才有更多时间兑现。双方称已开始部署，计划于年内通过 Cerebras Cloud 提供服务。公告还没有给出和同类系统在相同负载下的延迟或能效对照。

[英伟达联合公告](https://nvidianews.nvidia.com/news/cerebras-and-nvidia-collaborate-to-accelerate-agentic-inference) · [Cerebras 参考设计](https://www.cerebras.ai/press-release/cerebras-and-nvidia-collaborate-to-accelerate-agentic-inference)

## 🛠️ 阶跃公布 Step 5 正式 API 和任务耗用
<!-- source-id: step5-general-api -->

**基础模型 / Agent 推理 · 8.5/10 · 持续观察**

阶跃公开了 Step 5 的正式 API。部分合作产品在公告前已接入，HungerG 是早期试用名称。正式版文档给出 100 万词元上下文、64,000 词元最大输出和五档推理强度，支持文字、图像和视频输入。正式版权重仍待开放。

在 Artificial Analysis 智能指数上，阶跃列出的正式版与 Preview 是 40 对 29。阶跃还报告，按其逐任务平均口径，输出词元减少了 53%。两版在阶跃公布的每百万词元单价相同。对跑长任务的团队，值得用自己的成功标准比较每次交付的费用，把重试和工具等待也计进去。

[阶跃正式发布](https://x.com/StepFun_ai/status/2127593712020799889) · [API 文档](https://platform.stepfun.ai/docs/en/guides/models/step-5) · [Artificial Analysis](https://artificialanalysis.ai/models/step-5)

## 🤖 Harness² 先找机械臂卡在哪一步，再训练工具
<!-- source-id: harness2-galbot -->

**机器人 / 精细操作 · 9/10 · 建议深挖**

插好一个充电插头，要先看准插孔，再稳定控制手臂接触和推进。Harness² 让编码智能体在仿真里拆任务，把失败的阶段交给能访问准确状态的专家接管，观察是哪种替换救回了任务。若缺的是毫米级位置，就训练视觉定位器。若位置够准、动作仍不稳，就针对这一段训练闭环动作技能。

研究团队在 RoboDojo 八项精细操作中报告平均成功率 69.0%，此前榜单各任务的最佳成绩平均为 38.5%。在一套真实双臂装置上，仿真训练的系统插充电器和插钥匙各成功 9 次，装鸡蛋成功 5 次，每项各试 10 次。两项插入优于它的真机示范对照，装鸡蛋持平。

实机测试的物体由仿真资产打印，定位依赖已有的物体模型和相机校准。换物体、光照和机器人还能否沿用同一套工具，是接下来需要量的泛化成本。

[论文摘要](https://arxiv.org/abs/2611.41846) · [实验方法与结果](https://arxiv.org/html/2611.41846v1) · [真机演示与项目页](https://galaxygeneralrobotics.github.io/Harness-2/)

## 🔎 DeepMind 让论文表格和引文都能回到原文
<!-- source-id: deepmind-literature-tools -->

**AI for Science / 文献核验 · 8.5/10 · 建议深挖**

Google Antigravity 的文献插件加入两个工具。Dataset Curator 先和研究者确定字段与单位，再从论文正文、表格或附件里抽数据，并记录每项数据的出处。Citation Checker 先核参考文献是否有对应记录，再找可读取的原文，判断它是否支持手稿里的具体论断。界面把手稿和证据段落放在一起，便于作者自己核对。

原文公开的 12 项整理基准覆盖 1,036 篇论文，Gemini 4 Carbon 的平均 F1 为 0.65。另一份报告用 969 条参考文献评估存在性检查，发现问题引文的召回率为 70.1%。抽取结果适合用作待核表格，标记也只能缩小全文复查的范围。遇到拿不到全文或说法有细微差异的引用，仍要回到具体段落作判断。

[DeepMind 项目公告](https://deepmind.google/blog/scientific-data-curation-citation-verification-with-google-antigravity/) · [数据整理报告](https://storage.googleapis.com/deepmind-media/papers/google_deepmind_science_accurate_scientific_dataset_curation_with_gemini.pdf) · [引文核验报告](https://storage.googleapis.com/deepmind-media/papers/google_deepmind_science_checking_scientific_citations_with_antigravity.pdf)

## 🧪 改权重让 OCR 少出错，数学测试却掉分
<!-- source-id: wsp-vlm-retest -->

**开源与论文 / 权重编辑 · 9/10 · 建议深挖**

研究者让 Claude Opus 5.5 直接检查并修改小模型 Qwen3.5-0.8B 的权重。编辑过程中没有用梯度更新，Claude 可以反复运行模型，看看一次改动有没有解决同类错误。最后研究者冻结改动，把它放到另一台机器上，用编辑过程看不到的测试数据评分。

英语文字识别的字符错误率从 0.67 降到 0.36。文中发现，许多收益来自模型选对输出格式、少重复或少写无关文字。数学实验则暴露了测试口径的问题。练习给每次回复 256 个词元，编辑让模型更容易在上限前答完，练习分数升高。换到 MathVision，两个版本却从未编辑时的 24.8% 降到 19.9% 和 17.1%。

这些结果来自同一款小模型和同一个编辑智能体。论文没有在私有测试上对照提示修改或微调。团队若想修复输出问题，可以专门查错字、漏字、格式和截断各占多少，再用独立测试确认更少的文字有没有丢掉必要推理。

[论文摘要](https://arxiv.org/abs/2611.39858) · [完整实验](https://arxiv.org/html/2611.39858v1) · [核验代码](https://github.com/misraj-ai/wsp-vlm) · [实验工件](https://huggingface.co/datasets/Misraj/wsp_bundle/tree/main)

## 今日主线

拆开测，才知道提速或提分发生在哪一步。亚马逊和英伟达都把读提示与生成分开，部署时还要算缓存交接和排队。机械臂可以分别验收定位和动作，再查两段接起来能否插稳。权重编辑的结果也提醒人保留最终测试。减少截断能让练习分数变高，那些需要多步推理的题依然要单独做一轮。

## 推荐阅读

先看权重编辑论文的第五节，那里有练习分数和独立测试反向变化的例子。做推理部署的话，可以再对照两份硬件原文，重点看谁处理输入、缓存如何交接，以及哪些速度只是预览环境里的测量。

点击文末“阅读原文”，查看本期全部原始资料和项目链接。

Juju Radar · AI 辅助整理
