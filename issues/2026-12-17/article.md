---
title: 你说话时，Gemini 还能及时提醒你吗？
author: Juju Radar
summary: Gemini Live Duplex 1 能边说边看，用户开口时却容易漏掉该提醒的事。另看 Arm 怎样接入多台设备，以及 NVIDIA 如何验证智能体装了哪个版本的技能。
sourceUrl: https://www.asteronline.cn/juju-radar/2026-12-17/
sourceNote: 北京时间 12 月 16 日 07:00 至 17 日 07:00。按 Google、Arm 与 NVIDIA 的公告时间计。评测为作者报告，未独立复现。评分为编辑判断，AI 辅助整理。
editorialStatus: reviewed
---

# 你说话时，Gemini 还能及时提醒你吗？

Juju Radar · 2026 年 12 月 17 日

## 本期导读

假设你把屏幕共享给 AI，嘱咐它：“等进度条走完就叫我。”你继续给同事讲方案。进度条已经走完了，AI 还在听你讲。等你问起来，它倒是答得很准。

这个例子里，助手究竟漏掉了什么？Google DeepMind 刚公布的一组测试，把“看见后能答对”和“没人再问也能及时开口”分开考了。最值得翻的是论文末尾的表 E1。

## 🎙️ Gemini 边说边看，什么时候能插上话

<!-- source-id: live -->
**语音与多模态 · 9/10 · 建议深挖**

按[Google 发布说明](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-live-duplex-1/)，Gemini Live Duplex 1 可以一边说话，一边接收用户的声音和摄像头或共享屏幕的画面。这就是这里说的全双工。你随口应一声“嗯”，它可以接着讲。你说“等等，刚才那一页”，它又得及时停下来。

还有更难的情形。你没叫停它，画面里却发生了你请它留意的事。这时，它得自己决定要不要打断你。

[LiveAV-Bench 论文](https://storage.googleapis.com/gweb-uniblog-publish-prod/documents/liveav-bench__evaluating_real-time_audio-visual_full-duplex_assistants.pdf)用 861 段预先录好的素材，设置了 1,944 个评分时刻。下面只看 Gemini Live Duplex 1 主动出声提醒的三组结果。

| 画面发生变化时 | 评分时刻数 | 提醒得分 |
| --- | ---: | ---: |
| 双方都没说话 | 63 | 66.7 |
| 助手正在说话 | 48 | 22.9 |
| 用户正在说话 | 57 | 8.8 |

提醒得说对，还得赶上时间。研究者给画面中的事件标了时间，允许助手提前一秒到事后三秒之间开口。前面留一秒，是为了容纳视频抽帧、标注误差，以及画面中提前出现的线索。晚一点才说对的，另行统计。

三组用的片段不同，无法据此算出同一个人一开口，助手会损失多少分。录音里的用户说话声和背景人声也经过合成，脚本不会跟着助手的回答临时改变。仅凭一次漏报，我们还分不清它是没看见，还是看见了却决定继续听。

想试自己的场景，可以把同一段进度条录像放三遍。第一遍保持安静，第二遍让助手讲解，第三遍自己说话。每次都先约好提醒条件，记录它何时开口。漏报后再追问一次画面内容，看看它还能不能答对。按[开发文档](https://aistudio.google.com/docs/live-api/live-interactions)选模型时留意名称，Duplex 1 主要针对英语优化，手机端这次公布上线的是 Gemini Live 1。

## 🦾 Arm 把设备接入能力带进 MHS

<!-- source-id: armnews -->
**机器人 / 设备接入 · 8/10 · 建议深挖**

车间里有一台相机和一台机械臂。让助手查看画面，和允许它移动机械臂，是两项需要分别确认的权限。

据[Arm 公告](https://newsroom.arm.com/news/arm-anthropic-model-hardware-standard)，Arm 为模型硬件标准（MHS）贡献了 Device Connect。获准的智能体可以通过网络找到多台设备。设备所有者决定谁能接入、能请求哪些操作，设备本身仍执行自己的限制。

[Anthropic 的说明](https://www.anthropic.com/news/model-hardware-standard-arm)还给了一个更小的例子。温度传感器里的芯片就能运行 MHS，读取温度可以省掉一台中转电脑。对准备接设备的团队，值得先试的是，能否只开放读数，把调整设置留给操作员。MHS 仍在研究预览阶段，合作公告没有给出大规模混用不同厂商设备的成功率。

## 📦 NVIDIA 给智能体技能包加了两层签名验证

<!-- source-id: nv -->
**智能体 / 软件分发 · 7.5/10 · 持续观察**

同事用某个技能跑通了任务，你装了同名技能，结果却不一样。先核对一件具体的事，两次装进去的文件相同吗？

[NVIDIA 的演示](https://developer.nvidia.com/blog/making-agentic-artifact-distribution-more-secure-with-verifiable-oci-packaged-skills/)用一个生产排程任务说明了怎么查。团队可以把技能按版本放进兼容开放容器倡议（OCI）规范的仓库。安装前，先验外层软件包的签名，再验里面那份技能的签名。团队把软件包转存到内部仓库时，还得把验证材料一起带过去。

这两次检查能帮助确认发布者和内容有没有被改过。排程表能不能用，得另外核对每条生产约束。NVIDIA 已公开[打包规范草案](https://github.com/NVIDIA/agent-package-spec)，演示用的是小算例，没有测试大型工厂的求解速度。

## 今日主线

如果要复查一次失败，除了保存提问和回答，还应该留下什么？语音助手漏报，得听画面变化时谁在说话。设备没动作，得查当时准许它做什么。技能跑出的结果变了，要找回当时装的那一版。只存聊天记录，恰好会丢掉这几条线索。

## 推荐阅读

先读 LiveAV-Bench 表 E1，再翻到第 2.3 节之前的时间窗口说明。负责接入设备或分发软件的读者，可以对照 Arm 的设备授权说明和 NVIDIA 演示里的两次验签，看看自己的系统能留下哪些记录。
