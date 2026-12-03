---
title: FantasticML 重测科研基线，PaddleOCR 更新文档解析
author: Juju Radar
summary: 科研智能体交来一段代码，怎样知道它真有进展？本期看 FantasticML 的同场复测，以及新版 PaddleOCR、长视频记忆、机械臂的延迟适配和 Kimi Code 的组织策略。
sourceUrl: https://www.asteronline.cn/juju-radar/2026-12-04/
sourceNote: 检索窗口为北京时间12月3日07:00至12月4日07:00。FantasticML、CodecMem 和 AnyH 按 arXiv 12月3日官方公告批次计，提交时间另记。PaddleOCR 与 Kimi Code 按正式发版记录计。本期无补看。
editorialStatus: reviewed
---

# FantasticML 重测科研基线，PaddleOCR 更新文档解析

<!-- reading-stats -->约 2,200 字 · 阅读约 8 分钟<!-- /reading-stats -->

Juju Radar · 2026 年 12 月 4 日

## 本期导读

科研智能体交来一段代码，怎样知道它真比现有方法强？FantasticML 重跑了文献里的基线，再把智能体的代码放到单独的环境里验收。另一边，PaddleOCR 开始在读字之前校正页面形状，CodecMem 按画面变化存视频记忆，AnyH 则让机械臂根据推理延迟改变一次执行的动作长度。

## 🔬 FantasticML 让智能体和已发表的方法同场复跑
<!-- source-id: fantasticml-research -->

**AI for Science / 科研评测 · 9/10 · 建议深挖**

FantasticML 给出 **48 道**经验机器学习研究题，每题至少有两名相关方向的专家参与建设和复核。研究者先把不同论文的方法放在相同设置里重跑，每题复现方法数的中位数是 **10**。智能体拿到这些实现，提交自己的代码，再由独立的验证环境在预先设定的数据、模型或规模上重跑。

在 **45 道题**上，七套受测系统里至少有一套得分高于该题最强的已发表对照。这个数字汇总的是各题的最好表现。作者读过交上来的实现后发现，确有少数方法引入了新机制，多数仍是在已有技术上迭代，几套系统还会找到相近的做法。

这套评测花钱的地方既有探索，也有复跑。作者估算，测完一个模型的 48 道题，包括智能体试验和验证，约需 **3,000 个 H100 GPU 小时**。读榜时可以先看某道题的旧方法是否在同一环境跑过，再看改进能否跨设置重现。

[论文](https://arxiv.org/abs/2612.03329) · [评测方法与结果](https://arxiv.org/html/2612.03329v1) · [项目与任务](https://fantastic-ml.com/) · [基准代码](https://github.com/imbernoulli/fantastic-ml)

## 📄 PaddleOCR-VL-1.8 先校正页面再识别
<!-- source-id: paddleocr18-layout -->

**基础模型 / 文档识别 · 9/10 · 建议深挖**

PaddleOCR 3.8.0 把 VL-1.8 设为默认文档解析流程。识别模型维持 9 亿参数。改动首先发生在识别之前。新版面模型一次给出区域的四个角、页面形变和阅读顺序。用手机斜拍双栏杂志时，可以先将扭曲的版面校正，再按顺序把文字、表格和公式交给识别模型。

百度同时补了生僻字、复杂表格和少数民族文字的训练数据。报告给出的 OmniDocBench v1.6 综合得分为 **97.44**。在作者的单张 A100 配置中，流水线每秒解析 **4.34 页**，吞吐也得益于多图合批、异步调度等推理改动。

如果要给文档库换解析器，最值得抽查的是过去出错的那批文件。跨页表格有没有接错行，双栏有没有串读，少见字符有没有误识别，三类结果最好分别看。每秒页数随版面复杂度和并发条件变化。

[3.8.0 发布说明](https://github.com/PaddlePaddle/PaddleOCR/releases/tag/v3.8.0) · [百度发布说明](https://ai.baidu.com/support/news?action=detail&id=3293) · [技术报告](https://arxiv.org/abs/2612.04209) · [报告全文](https://arxiv.org/html/2612.04209v1) · [识别模型权重](https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.8)

## 🎞️ CodecMem 用运动预测减轻视频模型的记忆负担
<!-- source-id: codecmem-video -->

**芯片算力 / 视频推理 · 8.5/10 · 建议深挖**

视频里的背景可能连续几十帧几乎一样。CodecMem 借用视频压缩的思路，先根据估计的运动从上一帧重建当前画面，再把难以预测的局部区域写入记忆。一个人经过时，背景墙很少占用新记忆，刚被遮住或重新露出的物体则可能需要额外记录。视频模型随后查阅压缩后的整段历史。

作者在 Wan2.1 1.3B 的参照配置下比较了 30 秒历史的成本。表中每个生成块的推理计算量从 **5.73 PFLOPs 降到 0.32 PFLOPs**，约为密集注意力的十八分之一。另一个测试里，杯子交换次数超过训练范围时，CodecMem 追踪藏球位置的成绩更高。回找指定片段和重建视角的成绩则略低于密集注意力对照。

快速运动会让更多细节需要记录，镜头反复扫过同一个地方也会重复存储。实际要省多少，需要结合视频内容和端到端耗时一起看。

[论文](https://arxiv.org/abs/2612.04174) · [实验全文](https://arxiv.org/html/2612.04174v1) · [英伟达项目页与演示](https://research.nvidia.com/labs/amri/projects/codecmem/)

## 🤖 AnyH 让机械臂按推理延迟调整每次动作长度
<!-- source-id: anyh-latency -->

**机器人 / 动作控制 · 8.5/10 · 建议深挖**

机械臂通常先算一串动作，执行几步后再看一眼现场。执行得太短，下一串还在计算，机械臂就得等。执行得太长，它可能在物体已经移动后继续照旧动作。AnyH 让同一个模型按控制器要求，用一次计算生成指定长度的序列。这个长度可以在运行时调节，包括某些训练未直接使用的步数。

作者在 Franka 真机的静态抓放任务中，分别注入 0.2、0.5 和 1 秒固定延迟。动态选择长度共完成 **59/60 次**，表现最好的固定长度对照完成 **51/60 次**。动态传送带只在仿真检验。现场如果既有不规律的延迟又有移动物体，还要看控制器能否及时选对长度。

[论文](https://arxiv.org/abs/2612.04360) · [真机对照与消融](https://arxiv.org/html/2612.04360v1) · [项目演示](https://enderfga.cn/AnyH) · [训练与控制代码](https://github.com/Enderfga/AnyH)

## 🛠️ Kimi Code 将组织策略应用到恢复会话
<!-- source-id: kimi-code-managed-policy -->

**Agent / 编码工具 · 8/10 · 持续观察**

Kimi Code CLI 2.9.0 和桌面端 1.6.0 加入组织管理策略。管理员可以统一设定可用模型、工具、插件和权限，也能下发组织规则与只读插件。新建和恢复的会话都会加载这些规则。对跨天接续的编码任务，恢复之前的对话记录时，也要按组织当前的配置执行。

这项更新适合从一个真实项目来验收。团队可以先给不同终端下发同一套策略，再看能否用允许的工具继续旧任务，以及桌面端和命令行对同一限制的处理是否一致。

[CLI 稳定版](https://github.com/MoonshotAI/kimi-code/releases/tag/%40moonshot-ai/kimi-code%402.9.0) · [桌面稳定版](https://github.com/MoonshotAI/kimi-code/releases/tag/kimi-code-desktop%401.6.0) · [组织策略变更记录](https://github.com/MoonshotAI/kimi-code/pull/5748)

## 今日主线

页面一歪、视频镜头一动、机械臂的计算一慢，最先出问题的往往是系统里的某一环。PaddleOCR 把版面顺序和字形识别拆开，CodecMem 让历史占用随画面变化，AnyH 把动作长度交给部署控制器。换模型之前，可以先给这些环节各做一组对照。固定识别模型测斜拍页，固定视频模型测快慢镜头，固定机械臂模型测延迟，比较容易查出故障从哪一步开始。

## 推荐阅读

先读 FantasticML 的验证设计，再看 AnyH 按延迟分组的真机对照。做文档导入的读者，可以直接看 PaddleOCR 技术报告中的版面、长尾文字和吞吐测试。

点击文末“阅读原文”，可查看本期全部原始资料。
