---
title: 同一个底座，NVIDIA 给 Cascade-3 换了哪些编程练习？
author: Juju Radar
summary: Cascade-3 沿用上一代基础模型，扩大了编程训练规模。Qwen Code 和 Ollama 的两处改动，解释了为什么同一段代码换个环境就可能跑出不同结果。
sourceUrl: https://www.asteronline.cn/juju-radar/2026-12-20/
sourceNote: 北京时间 12 月 19 日 07:00 至 20 日 07:00。NVIDIA 按权重仓库初始提交计时。AI 辅助检索与编辑。
editorialStatus: reviewed
---

# 同一个底座，NVIDIA 给 Cascade-3 换了哪些编程练习？

Juju Radar · 2026 年 12 月 20 日

## 本期导读

把一段失败的对话日志交给编程助手，让它找出原因、改代码、跑测试。这里有两个容易忽略的前提。助手看到的日志得和你贴进去的一样，它还得有地方执行测试命令。

今天，NVIDIA 公布的训练细节、Qwen Code 对执行环境的检查，以及 Ollama 对聊天记录的处理，恰好能把这道题拆开来看。

## 🧩 Cascade-3 沿用上一代底座，换了哪些练习？

<!-- source-id: cas -->
**开放模型 / 编程 · 9/10 · 建议深挖**

北京时间 12 月 19 日 07:14，NVIDIA 在 Hugging Face 上提交了 Cascade-3 的初始版本。研究博客标注的是 12 月 18 日，仓库随后又改了一次说明，补上博客链接。本期按首次提交权重的时间收录。

Cascade-3 和 Cascade-2 使用同一个 Nemotron 3 Nano 基础模型。新一代的变化集中在后训练。NVIDIA 把软件工程、终端操作、前端编程、三维创作等领域的**环境和任务合计扩到近百万**。一个环境里可以安排多道题，单看这个总数，还不知道其中有多少独立代码仓库。

为什么要单独计算环境？拿修复网页按钮来说，题目可以只有一句“点了没反应”。要让模型反复尝试，训练者还得准备能启动的项目、对应版本的依赖，以及能判断按钮是否恢复工作的测试。少了最后一步，模型提交一份看似合理的修改，训练程序也很难知道该不该奖励它。

NVIDIA 采用了分阶段强化学习和多领域蒸馏，让模型在自己尝试解题的过程中参考教师模型的反馈。完整技术报告仍待发布，眼下还无法拆分扩大训练规模和改变训练方法各自贡献了多少。

有一组成绩值得并排读。按 NVIDIA 模型卡，Cascade-3 在 Terminal Bench 2.1 上得分 85.3，表中 Qwen4 35B-A3B 为 85.7。换到 NL2Repo，两个数字分别是 55.6 和 51.7。前一项几乎打平，后一项拉开了距离。模型卡列出了终端评测使用的两款工具，却没有保证所有对照模型都在相同预算和工具下重跑过。

如果要给团队选模型，我会拿同一个仓库做两次测试。一次给它配好依赖，另一次让它从空环境开始。把搭环境的时间和修改代码的结果分开记，就能看清助手究竟卡在哪一步。

[初始提交](https://huggingface.co/nvidia/Nemotron-Labs-Cascade-3-30B-A3B/commits/main) · [NVIDIA 研究博客](https://research.nvidia.com/labs/nemotron/nemotron-cascade-3/) · [模型卡与评测设置](https://huggingface.co/nvidia/Nemotron-Labs-Cascade-3-30B-A3B) · [模型配置](https://huggingface.co/nvidia/Nemotron-Labs-Cascade-3-30B-A3B/raw/main/config.json) · [权重索引](https://huggingface.co/nvidia/Nemotron-Labs-Cascade-3-30B-A3B/raw/main/model.safetensors.index.json)

## 🔧 Qwen Code 在接收请求前先检查沙箱

<!-- source-id: night -->
**编程智能体 / 工具执行 · 8/10 · 建议深挖**

Qwen Code 在 12 月 19 日的夜间版里改了一个启动条件。以前管理员配好工具执行沙箱后，负责接收请求的 qwen serve 会因不支持这种模式而拒绝启动。现在它可以带着这项配置运行，VS Code 配套扩展拉起的后台服务也在范围内。

服务会在接收第一个请求之前，逐个检查启动时的工作区能否使用沙箱。提交里的测试专门写了一种失败情形。沙箱探测失败，程序应当以退出码 52 停下。启动后要换隔离策略，需要重启后台服务。

这也解释了为什么升级后有些功能会消失。沙箱限制了命令执行，假如客户端仍能直接打开宿主机终端，就多出一条不受同样约束的路径。这个模式会关闭该终端连接，SSH 工作区等组合也受到限制。依赖远程开发的团队，升级前最好先拿真实工作区试一遍。

[Qwen Code 夜间版](https://github.com/QwenLM/qwen-code/releases/tag/v0.30.6-nightly.20261219.ae885622) · [沙箱改动与测试说明](https://github.com/QwenLM/qwen-code/pull/21368)

## 💬 Ollama 怎样区分对话标记和正文里的例子

<!-- source-id: oll -->
**推理 / 文本处理 · 8/10 · 持续观察**

假设你问助手，“日志里的 `[INST]` 是什么意思？”在 Mistral 的聊天模板里，这串字符可以标记一段指令的开始。在你刚才的问题里，它只是被引用的例子。

把模板和正文先拼成一整串文字，再去识别特殊标记，程序就容易把两处相同的字符当成同一种东西。Ollama 0.40.25 在生成提示时保留了分段信息。到了 MLX 推理后端，分词器知道哪些段来自消息正文，遇到里面的标记就按普通文字处理。

这里有个简单的回归测试。把同一个标记分别放在模板和正文里，检查送入模型的数字编号。再拿一条没有特殊标记的消息做对照，确认编号和升级前一致。目前这条处理路径由 Mistral 格式的渲染器启用，其他格式还要分别检查。

[Ollama 版本说明](https://github.com/ollama/ollama/releases/tag/v0.40.25) · [分段处理的实现与测试](https://github.com/ollama/ollama/pull/20661)

## 今日主线

一次编程测试失败，先看助手实际读到了什么，再看它能执行哪些命令，最后再判断它写的代码对不对。留下一份分词结果和一份工具执行记录，有时就能省掉一次昂贵的模型重测。

## 推荐阅读

先读 Ollama 的分段改动，最容易用一行文字复现问题。再看 Qwen Code 的启动测试。最后翻到 Cascade-3 模型卡的评测设置，把工具名称和版本号写在分数旁边。
