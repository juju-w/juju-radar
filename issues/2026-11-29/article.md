---
title: SwaFlow 开放续训检查点，Qwen Code 让项目记忆跨工作树保留
author: Juju Radar
summary: SwaFlow 公开流语言模型和自回归对照的训练状态。Qwen Code 让临时工作树沿用项目记忆，llama.cpp 用小模型缩短多模态回归测试。
sourceUrl: https://www.asteronline.cn/juju-radar/2026-11-29/
sourceNote: 检索窗口为北京时间11月28日07:00至29日07:00。SwaFlow报道窗口内上传的训练中间态，3B最终与指令权重更早。llama.cpp报道测试合入，测试权重此前可见。本期无补看。
editorialStatus: reviewed
---

# SwaFlow 开放续训检查点，Qwen Code 让项目记忆跨工作树保留

<!-- reading-stats -->约 1,600 字 · 阅读约 6 分钟<!-- /reading-stats -->

Juju Radar · 2026 年 11 月 29 日

## 本期导读

东京科学大学和日本产业技术综合研究所把 SwaFlow 训练到一半的状态也放了出来，研究者可以从中途接着跑。Qwen Code 改了项目记忆的归属，临时建工作树时可以沿用原工作区的经验。llama.cpp 则把工具调用、识图和推测解码放进同一组快速测试。

## 🧪 SwaFlow 把模型训练到一半的状态也公开了
<!-- source-id: swaflow-intermediate-states -->

**基础模型 / 非自回归语言建模 · 9/10 · 建议深挖**

常见语言模型从左往右预测下一个词元。SwaFlow 从球面上的随机噪声出发，反复更新一段文本的向量表示，最后再还原成词元。本次新上传的训练状态包括 1.59B、3B 档的流模型，以及 1B 档的自回归对照。此前发布的 3B 最终权重和指令版，可以与这些中间状态对照看。

检查点里有权重、优化器状态、学习率进度和数据读到的位置。以 1.59B 流模型为例，一个完整检查点约 19.4 GB。两条路线使用同一顺序的数据，研究者可以先在相近的训练量下对比，再从某个阶段接续，观察训练方案改变后结果如何分岔。原始随机数状态没有保留，续训结果会与原轨迹逐渐出现差异。

模型方也给了一个不太好看的结果。在他们的多项选择题评测中，所有自回归对照的平均分都超过最终的 3B 流模型，连 1.5 亿参数的对照也超过了它。模型卡没有逐任务分数。公开这些检查点的价值，在于研究者能进一步查清差距在哪个阶段出现，以及加大训练量能不能缩小差距。

[1.59B 训练状态](https://huggingface.co/tokyotech-llm/SwaFlow-1B) · [3B 训练状态](https://huggingface.co/tokyotech-llm/SwaFlow-3B) · [自回归对照](https://huggingface.co/tokyotech-llm/SwaFlow-AR-1B) · [训练代码](https://github.com/swallow-llm/swaflow-suite) · [检查点清单](https://huggingface.co/tokyotech-llm/SwaFlow-1B/raw/main/states.csv)

## 🧰 Qwen Code 让项目记忆跟着工作区走
<!-- source-id: qwen-code-worktree-memory -->

**Agent / 工作区记忆 · 8.5/10 · 建议深挖**

给不同任务各建一棵 Git 工作树，代码改动可以隔离。如果自动记忆也跟着临时目录走，代理刚学到的测试命令和项目约定，回到主工作区后就可能找不到。Qwen Code 0.29.0 会在创建任务工作树之前记住会话的启动目录，托管会话则使用已登记的工作区。任务期间学到的项目经验可以写回原工作区。直接从另一个链接工作树新开会话时，仍用那个目录自己的记忆。

旧记忆也可以按需迁移。选定一个旧工作树后，工具会展示它建议迁移的主题和发现的冲突，确认后才写入。这个版本还补充了托管环境的故障恢复。负责调度工具的 Broker 切换后，执行端会先记录工具结果、验证原检查点，再恢复同一轮任务。开发者的测试覆盖了一次文件编辑中途切换 Broker 的情况，适用范围是发布说明里的托管运行路径。

[0.29.0 发布说明](https://github.com/QwenLM/qwen-code/releases/tag/v0.29.0) · [工作区记忆改动](https://github.com/QwenLM/qwen-code/pull/18230) · [托管恢复改动](https://github.com/QwenLM/qwen-code/pull/18463) · [记忆归属设计](https://github.com/QwenLM/qwen-code/blob/v0.29.0/docs/design/auto-memory/worktree-memory-ownership.md)

## 🔧 llama.cpp 用小模型把三条推理路径带进快速测试
<!-- source-id: llamacpp-ci-smalltest -->

**开源 / 推理回归测试 · 8/10 · 建议深挖**

llama.cpp 把一个从 Qwen3.5 裁到 6 层的测试模型合入服务器快测。文本部分和多词元预测头合计约 9,500 万参数，另接一个视觉模块。多词元预测头可以先草拟几个词元，供推测解码路径验证。用同一套权重，测试能检查服务器是否发出了指定的工具调用、读出了图片里的文字，以及是否按预期处理了草稿词元。

作者报告这批 13 个用例在 CPU 上约 11 秒跑完。此前部分用例依赖十亿参数以上的模型，有些只能进慢速测试，还有些被停用。小测试件让运行时每次改动都能较快发现接口回归。真实模型的精度和吞吐仍需另测，连这套权重的低精度版本也有一项严格的草稿一致性测试过不了。

[llama.cpp 合入记录](https://github.com/ggml-org/llama.cpp/pull/28815) · [测试模型与文件说明](https://huggingface.co/Serveurperso/small-test)

## 今日主线

一次训练只留下终点权重，想换一种方案从中途接着跑，就得先重建当时的训练状态。任务工作树随时可以删，如果项目经验也存在那里，下一个任务就得重新摸索。推理回归也类似，越依赖大模型来复现问题，越难每次提交都跑。先确定下次需要接上的是什么，再决定保存训练进度、给记忆指定归属，还是用固定输出做测试。

## 推荐阅读

先看 SwaFlow 模型卡里检查点包含哪些状态，以及恢复训练时哪些条件会变化。常用 Git 工作树的读者，可直接翻 Qwen Code 的记忆归属设计，核对临时任务和独立会话分别用哪份库。

点击文末“阅读原文”，查看本期全部原始资料和项目链接。

Juju Radar · AI 辅助整理
