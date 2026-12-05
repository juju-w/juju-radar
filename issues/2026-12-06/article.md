---
title: OpenAI 公布四维球面反例稿，两家实验室加快密码迁移
author: Juju Radar
summary: OpenAI 的新数学稿声称构造了与标准四维球面同胚、但光滑结构不同的对象，并提供 Lean 验证入口。另一份联合声明披露密码学弱点，两家公司将后量子迁移提前到 2027 年上半年。
sourceUrl: https://www.asteronline.cn/juju-radar/2026-12-06/
sourceNote: 检索窗口为北京时间12月5日07:00至12月6日07:00。数学材料新增提交的时间为12月5日00:56:16 UTC，文件内版次标12月4日；本期读一篇61页稿件、范围说明与形式化入口，未独立编译或审计全部证明依赖。联合声明只确认到12月5日，同日新闻回读确认在截止前公开；不把零点元数据当精确上线时刻。CISA和NCSC旧公告仅作背景。HF截止日API失败，12月5日返回空列表；补查原始发布和仓库后精选两条，无补看。
editorialStatus: reviewed
---

# OpenAI 公布四维球面反例稿，两家实验室加快密码迁移

<!-- reading-stats -->约 1,500 字 · 阅读约 6 分钟<!-- /reading-stats -->

Juju Radar · 2026 年 12 月 6 日

## 本期导读

OpenAI 把一项重大数学主张连同原稿和形式化材料公开了。两家实验室又在另一份声明中确认，未发布模型发现了现用密码学的底层数学弱点，并据此提前自己的系统迁移计划。两项消息分别涉及公开验证与受限披露，需要按各自的证据来读。

## 🔬 OpenAI 公开四维球面反例稿及 Lean 证明文件
<!-- source-id: openai-exotic-four-sphere -->

**AI for Science / 数学研究 · 9/10 · 建议深挖**

OpenAI 的数学仓库新增六份相关稿件，声称找到了光滑四维庞加莱猜想的反例。这里讨论四维球面的光滑结构：一个空间可以与标准球面通过连续变形对应，也就是同胚，但在要求变换及其逆都光滑时，可能无法对应。稿件声称构造了这样的对象。

本期读的《一个奇异四维球面的精确 Yamabe 不变量》有 61 页。作者先通过拼接与填充构造四维流形，再用一个描述曲率性质的不变量来区分光滑结构。稿件给出的新对象取负值，标准四维球面取正值。如果构造和计算都成立，这个符号差异便能排除两者微分同胚。这是一个可定位到构造与不变量计算的反例主张。

随附的 Lean 形式化采用另一条收尾路线，使用非阿贝尔单极子计数直接排除微分同胚，省去求出完整 Yamabe 不变量这一步。公开验证配置把标准流形定义下的命题，与实际解答模块对应起来，并限定允许的公理。比较用的题目模板带有 `sorry` 占位，实际证明位于另一模块，检查时要沿配置找到它。论文与形式化的路线差异，也意味着两份材料需要分别理解和核对。

OpenAI 将这批材料称为模型产生的原始研究数据。原稿与 Lean 文件的公开，让专家可以检查构造、定义与证明依赖。本期没有在本机重编整个库，也没有独立确认这项反例的正确性，结论仍按作者主张呈现。

[范围说明](https://github.com/openai/math/blob/14ea6cac63e09eabec378c78c21b8c106640cc33/lean/docs/381.md) · [本期阅读的数学稿](https://github.com/openai/math/blob/14ea6cac63e09eabec378c78c21b8c106640cc33/preprints/The-exact-Yamabe-invariant-of-an-exotic-four-sphere-December-4-2026/paper.pdf) · [仓库核验状态说明](https://github.com/openai/math/blob/14ea6cac63e09eabec378c78c21b8c106640cc33/README.md) · [实际证明入口](https://github.com/openai/math/blob/14ea6cac63e09eabec378c78c21b8c106640cc33/lean/OAI/Geometry/SmoothPoincare.lean) · [比较器配置](https://github.com/openai/math/blob/14ea6cac63e09eabec378c78c21b8c106640cc33/lean/ComparatorChallenges/SmoothPoincare.json)

## 🔐 OpenAI 与 Anthropic 确认发现密码学弱点，提前迁移系统
<!-- source-id: joint-cryptography-disclosure -->

**真实风险 / 密码学披露 · 9/10 · 建议深挖**

OpenAI 与 Anthropic 在 12 月 5 日联合声明中表示，研究人员测试未发布模型时，分别发现了一些保护互联网的密码系统在底层数学上的弱点，并已向美国政府报告。声明称，这些发现目前不构成对公众的即时威胁，不影响 NIST 的后量子密码标准，也与 Anthropic 此前发表的格密码论文无关。两家公司没有公开具体方法和发现时间线。

与这次披露同时给出的，是一项明确的工程安排。两家公司把原本计划数年后完成的后量子密码迁移，提前到 **2027 年上半年**，关键系统还会更早完成。后量子标准采用不同的数学基础，目的是替换现有系统中面向未来计算能力更脆弱的部分。

迁移要先盘清数据、资产与供应商，确定哪些系统依赖需要替换的密码组件。NCSC 的建议还包括预留投资，以及让系统能较方便地更换算法和接受安全更新。这次最具体的变化，是两家实验室把自己的系统改造日程明显提前。受影响算法、所需算力和攻击适用范围仍未公开，声明不足以支持“某种通用加密已被实用破解”的判断。

英国 NCSC 在 12 月 1 日对此前格密码研究的评估，则认为其理论攻击所需资源极大，不威胁已标准化的 ML-KEM 和 ML-DSA。那份评估对应的是较早的另一组研究。把两组发现的对象与证据范围分清，才能理解为何两家公司一边支持迁移到后量子标准，一边收紧最强模型和研究结果的访问。

[OpenAI 联合声明](https://openai.com/index/joint-statement-recent-advances-cryptography/) · [Anthropic 同步声明](https://www.anthropic.com/news/joint-statement-cryptography) · [美国政府联合声明](https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities) · [NCSC 对此前研究的评估](https://www.ncsc.gov.uk/sites/default/files/2026-12/NCSC-statement-on-recent-post-quantum-cryptography-research_1.pdf)

## 推荐阅读

数学条目先读范围说明，再对照论文开头的构造与不变量主张；技术读者可继续沿比较器配置查实际证明依赖。密码学条目先读两家联合声明，再看 NCSC 对数据、资产和供应商的盘点建议。前者的判断要靠公开材料的逐步核验，后者已经给出了具体迁移时间，但仍保留了方法与适用范围。

## 原始资料

点击文末“阅读原文”查看全部原始资料。
