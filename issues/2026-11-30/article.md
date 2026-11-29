---
title: MiniCPM5 接入两套推理引擎，vLLM 优化 AMD 解码缓存
author: Juju Radar
summary: MiniCPM5 的推理适配同日合入 vLLM 和 llama.cpp。vLLM 让 AMD 解码端按上下文分片保存缓存，Antigravity 为本地会话文件增加可撤销的压缩。
sourceUrl: https://www.asteronline.cn/juju-radar/2026-11-30/
sourceNote: 检索窗口为北京时间11月29日07:00至30日07:00。两项推理进展按主线合入计，Antigravity按正式发布计。MiniCPM5权重入口核验时需授权。本期无补看。
editorialStatus: reviewed
---

# MiniCPM5 接入两套推理引擎，vLLM 优化 AMD 解码缓存

<!-- reading-stats -->约 1,700 字 · 阅读约 6 分钟<!-- /reading-stats -->

Juju Radar · 2026 年 11 月 30 日

## 本期导读

MiniCPM5 的适配同日合入两套推理引擎，服务端和 GGUF 路线都有了实现。vLLM 还改了 AMD 上预填充与解码之间交接缓存的方式，一组长输出负载的超时随之减少。Google Antigravity 新版处理了另一个老问题，保存下来的会话如何省磁盘，脚本又怎么知道自己恢复的是哪一次任务。

## 🧩 MiniCPM5 的两套推理实现先合入主线
<!-- source-id: minicpm5-runtime-support -->

**基础模型 / 推理引擎 · 8.5/10 · 建议深挖**

面壁智能的 MiniCPM5-15B-A2.5B 同日接入了 vLLM 和 llama.cpp 的主分支。vLLM 复用服务器已有的注意力和混合专家算子，支持 BF16 和指定布局的 4 位权重。llama.cpp 则实现 GGUF 权重的加载与推理。两边都接上了 DSpark，让一个小模型先草拟接下来几个词元，再交给主模型验证。

两份合入记录给了各自的测试口径。vLLM 的作者在 H800 上测试了 BF16 和 4 位权重，三条测试提示打开或关闭 DSpark 时生成的词元编号一致。llama.cpp 的作者则测了三档精度，两种生成模式都能运行。前者验证了少量样本上的输出一致性，后者验证了不同 GGUF 精度的执行路径。实际能省多少时间，还要看主模型接受多少草稿，以及验证本身的代价。

上游实现已可阅读。核验时，OpenBMB 的完整模型与官方 GGUF 页面仍需授权访问，合入记录的测试使用了已有检查点。公开权重可取后，才有条件在相同版本上比较两套引擎的吞吐和显存。

[vLLM 模型适配](https://github.com/vllm-project/vllm/pull/69127) · [llama.cpp 模型适配](https://github.com/ggml-org/llama.cpp/pull/32644) · [OpenBMB 客户端仓库](https://github.com/OpenBMB/MiniCPM-V-Apps)

## ⚙️ vLLM 让 AMD 解码卡分开保存上下文缓存
<!-- source-id: vllm-amd-dcp -->

**芯片算力 / 分离式推理 · 9/10 · 建议深挖**

长请求可以让一组显卡先处理提示，再交给另一组显卡逐步生成。两组卡交接的是注意力计算留下的键值缓存。此前，vLLM 的 AMD MoRIIO 连接器在写入模式下按块直接复制，预填充和解码两端如果把同一段上下文分给不同的卡，按原有块号写过去就可能落错位置。合入的实现按解码端实际负责的词元位置写入，解码侧可以让各张卡各存一段上下文。

提交者用 8 张 AMD MI355X 跑 DeepSeek-R1，每个请求约输入 8,192 个词元、生成 4,096 个词元。给解码端启用上下文分片后，可用缓存容量约为旧配置的 3.9 倍。新配置完成了全部 640 个请求，原配置有 214 个请求因解码缓存块超时。只计成功请求，平均到全部八张卡的输出吞吐提高了 19%。

这个对照显示，原配置的瓶颈落在解码端能同时容纳多少请求。数据来自指定模型、连接器和分片组合，其他模型或不同请求长度需要重新测。部署类似服务时，除了看每秒词元数，还可以比较缓存不足时有多少请求没能跑完。

[MoRIIO 合入记录与测试](https://github.com/vllm-project/vllm/pull/64722) · [上游提交](https://github.com/vllm-project/vllm/commit/6d779a4ff1f8d1e5dd4c7990bb8c314f40b9cba5)

## 🗂️ Antigravity 开始清理本地会话文件的重复记录
<!-- source-id: antigravity-disk-compact -->

**Agent / 会话存储 · 8/10 · 持续观察**

Google Antigravity CLI 1.5.20 加了一个本地归档命令。它从闲置的已保存会话里去掉重复的轮次元数据，原文件留作备份，可以预览压缩影响，也能撤销。平时在对话里用的 /compact 会生成摘要，为模型腾出上下文空间。磁盘文件能省多少，取决于这些会话里有多少重复记录，以及压缩后是否清理备份。

这版也修了无界面调用的一个细节。以前脚本给出找不到的会话 ID，命令可能悄悄新建会话并成功退出。现在它会先返回错误。自动任务可以据此停下，避免在缺少上次分析和决策的空会话里继续做同一项工作。

[Antigravity CLI 1.5.20](https://github.com/google-antigravity/antigravity-cli/releases/tag/1.5.20) · [对话上下文压缩说明](https://antigravity.google/docs/commands/compact)

## 今日主线

推理部署可以沿着状态交接逐段验收。一套引擎能加载模型，换引擎还要检查权重和算子。预填充跑通后，长请求能不能跑完，还要看缓存是否送到了负责解码的卡。到了会话恢复，脚本同样需要确认接上的究竟是哪段历史。验收时可以主动换一次后端、切一次分片布局、再传一个不存在的会话 ID，观察系统在哪一步继续，在哪一步停下。

## 推荐阅读

先看 vLLM 的 MoRIIO 提交测试，重点对照缓存容量、超时数和每卡输出。想部署 MiniCPM5 的读者，可以并排看两套后端的验证记录，分别记录权重格式和测试硬件。

点击文末“阅读原文”，查看本期全部原始资料和项目链接。

Juju Radar · AI 辅助整理
