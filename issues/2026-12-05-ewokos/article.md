---
title: EwokOS 和 KUDA 为什么能跑得快？从源码看跨 GPU 推理
author: Juju Radar
summary: 从量化权重、融合算子、GPU 批量提交和进程通信，解释 EwokOS 与 KUDA 的端侧推理效率，核对跨硬件兼容的实际范围与性能测量条件。
sourceUrl: https://www.asteronline.cn/juju-radar/2026-12-05-ewokos/
sourceNote: 依据三个仓库的固定提交阅读主要推理和提交路径。板端速度均为项目记录，未独立复现 GPU 性能。另在本机尝试公开 CPU 模拟测试，具体调整与结果见正文和研究记录。图为据源码绘制的机制示意，宽度不代表实测时间。
editorialStatus: reviewed
---

# EwokOS 和 KUDA 为什么能跑得快？从源码看跨 GPU 推理

<!-- reading-stats -->约 3,900 字 · 阅读约 14 分钟<!-- /reading-stats -->

Juju Radar · 深度解读 · 2026 年 12 月 5 日

一块边缘计算板，装上自己编写的操作系统，再接上自己实现的 GPU 计算栈，能把量化大模型跑到什么程度？EwokOS 把这个问题推进到了英伟达 Jetson Orin Nano 和高通 Adreno 690 的真机测试。

最值得细看的地方是这条完整路径。模型权重怎样进入内存，一个 token 怎样分解成 GPU 任务，计算结束后 CPU 又在等什么。把这些步骤拆开，性能数字才有解释。

[EwokOS 主仓库](https://github.com/MisaZhu/ewokos/blob/7441105728dba78de9139b28c0c96dacba706ad2/README.md)列出了微内核、用户态服务、桌面和多种板卡适配。KUDA 则给应用提供一套接近 CUDA Driver API 的计算接口。应用通过它申请设备内存、加载算子、提交计算，再由各硬件后端负责执行。围绕这套接口，项目实现了原生 GGUF 推理引擎。

<!-- source-id: ewokos-code -->

## 同一套推理代码，怎样跨过 GPU 厂商

先把三个名字放到各自的位置。EwokOS 是操作系统，KUDA 是计算接口与运行时，GPU 驱动负责真正操作设备。它们一起构成从应用到硬件的链路。

CUDA Driver API 可以理解成应用给 GPU 下任务的接口。例如加载一份编译好的算子、指定线程数量、传入输入输出地址。KUDA 采用 `kuInit`、`kuModuleLoad`、`kuLaunchKernel` 等命名，并提供 CUDA 风格的类型和错误码。符合已实现子集的主机端代码，可以围绕这套接口迁移。[接口头文件](https://github.com/MisaZhu/ewokos.projects/blob/dcdca257982a4405a0c8a8b440d61fcbbbbed829/kuda/libs/kuda/include/kuda.h)明确给出了可调用的范围。

两种 GPU 后端走的路有所不同。Orin 上的 GA10B 属于英伟达 Ampere 架构，项目驱动能加载 `nvcc` 为 sm_87 编译的 cubin，也就是已经生成的机器程序。高通 Adreno 690 使用预先编译的 GLSL 计算着色器，经 Mesa 的 ir3 编译器生成算子镜像 `ops.q8b`。同一份模型可以交给相同的上层引擎，下方的算子需要各自实现和编译。[计算栈说明](https://github.com/MisaZhu/ewokos/blob/7441105728dba78de9139b28c0c96dacba706ad2/docs/wiki/28-kuda.zh.md)给出了这两条路径。

```mermaid
flowchart TD
  A[GGUF 权重与推理引擎] --> B[KUDA 计算接口]
  B --> C[Orin 硬件后端]
  B --> D[Adreno 硬件后端]
  C --> E[nvcc 生成的 cubin]
  D --> F[ir3 生成的算子镜像]
  E --> G[GA10B GPU]
  F --> H[Adreno 690 GPU]
```

图为据源码绘制的机制示意。跨平台复用发生在模型与上层调用，硬件指令和提交方式由后端承担。

这也说明了适配工作的分量。每增加一种硬件，都要处理内存、命令队列、同步、编译产物和一整套计算算子。把 `cu` 改成 `ku` 只触及接口表面。现有范围尚未覆盖 PTX 即时编译、CUDA Graphs 等功能，完整 PyTorch CUDA 程序的运行还依赖更多运行时与库。[KUDA 接口实现](https://github.com/MisaZhu/ewokos.projects/blob/dcdca257982a4405a0c8a8b440d61fcbbbbed829/kuda/libs/kuda/src/launch.c#L89-L182)解决的是这条链路中的基础任务提交。

## 一个 token 的成本，首先是一遍遍读权重

理解端侧解码，先想象一位用户正在等模型逐字输出。每生成一个 token，模型都要经过许多层计算。请求数量较少时，大量权重需要从内存重新读入，GPU 能执行多少乘法，只决定其中一部分时间。

项目的 Orin 测量记录给出了一个具体例子。Llama-3.2-1B 的 Q4_K_M 权重，每步读取量估计约 805 MB。按记录中的 102.4 GB/s 内存带宽估算，光是理想地读一遍，就需要约 7.9 毫秒，对应每秒约 127 步。这个数是忽略其他开销的理论估算，实际还要做注意力、同步和采样。

同一份记录里，短测试约 99 token/s，生成 1,000 token 的测试约 92 token/s。对应每步约 10.1 与 10.8 毫秒。时间量级与读权重的成本相符。项目逐核测量还报告，部分矩阵向量运算达到内存带宽的 85%—97%。这支持一个判断：在这组小模型、低并发解码条件下，优化应当同时盯住内存流量和 GPU 等待。[Orin 测试记录](https://github.com/MisaZhu/ewokos.projects/blob/dcdca257982a4405a0c8a8b440d61fcbbbbed829/llm/docs/handover.md)

这里用的是 Q4_K_M，权重包含 Q4_K 与 Q6_K 等混合量化格式。引擎保留量化块，在矩阵运算中进行反量化，降低常驻权重与读取流量。若先把全部权重展开为高精度浮点数，端侧的内存容量和带宽都会承受更大压力。实际布局与运算可在[量化融合核](https://github.com/MisaZhu/ewokos.projects/blob/dcdca257982a4405a0c8a8b440d61fcbbbbed829/kuda/libs/kuda/ops/gemv_an.cu)中查看。

## 融合算子，省下一次提交和一份中间结果

模型的一段前馈计算会依次做残差相加、归一化、两次投影，再做激活与逐元素乘法。每一步都单独启动 GPU 任务，会多出任务启动和中间数据的读写。

EwokOS 的引擎在维度、量化类型、对齐和算子可用性都符合条件时，将其中若干操作合并。下面是[引擎第 1377—1380 行](https://github.com/MisaZhu/ewokos.projects/blob/dcdca257982a4405a0c8a8b440d61fcbbbbed829/llm/libs/engine/src/llm.c#L1366-L1395)的连续节选，版本固定为 `dcdca257`。

```c
void *p[10] = { &wg, &wu, &dhid, &FF, &xs, &dao2, &dx2, &gn,
                &E_, &eps };
prof_cat = P_Q4K;
launch1d(ffn_an, warps * 32, warps == 128 ? 512 : 256, p);
```

这里一次 `launch1d`，传入了两组投影权重、残差输入与归一化权重。融合核在共享内存中重建归一化后的向量，直接计算 gate 和 up，并写出激活乘积。相邻源码保留了条件不满足时的分开执行路径。

融合还包含取舍。同一份归一化向量可能在不同线程块里重算，换来更少的全局中间数据和提交。收益要看省下的成本能否覆盖重复计算。项目历史消融记录中，Llama 路径每层相关启动次数由 8 次降到 5 次，对应约 2% 的短测增益。Qwen3 的归一化顺序不同，需要保留部分独立操作，测得的增益也更小。[算子实现](https://github.com/MisaZhu/ewokos.projects/blob/dcdca257982a4405a0c8a8b440d61fcbbbbed829/kuda/libs/kuda/ops/gemv_an.cu)与引擎中的条件分支一起决定适用范围。

## 小任务攒成一批，再交给 GPU

Adreno 后端的另一种优化发生在提交环节。大量小任务若每次都往返用户态驱动服务，CPU 与 GPU 之间就会出现许多短空档。

在高通后端第 552—559 行附近，可以看到一个任务先进入 `pending` 队列。任务规模较小且队列未满时，调用立即返回，等后续一起提交。下面是其中的关键条件，固定版本为 `843266fa`。

```c
if (total <= Q8B_BATCH_SMALL_GROUPS && qc->npending < G2D_CL_BATCH_MAX)
    return KUDA_SUCCESS;
```

返回成功表示任务已被运行时接收。后端还要在 CPU 读取设备内存、释放相关资源或显式同步之前，完成队列中的任务。源码的 `q8b_flush` 和 `q8b_finish` 负责这个约束。[高通批量提交实现](https://github.com/MisaZhu/ewokos.hardwares/blob/843266fad708814cf33d942c9b8a5913c54b7390/qcom/8gen3/system/libs/kuda/src/backend.c#L551-L566)

```mermaid
flowchart TD
  A[应用连续发出小任务] --> B[KUDA 暂存任务与参数]
  B --> C[批量提交到驱动服务]
  C --> D[GPU 按依赖执行]
  D --> E[同步后 CPU 读取结果]
```

图为提交机制示意。批量提交会减少往返次数，任务之间的数据依赖仍须保留。

[Adreno 优化记录](https://github.com/MisaZhu/ewokos.hardwares/blob/843266fad708814cf33d942c9b8a5913c54b7390/qcom/8gen3/docs/q8b-kuda-gemv-optimization.md)进一步分开测了命令链和排队。把一批任务组织成连续命令、减少通知与完成等待，单项收益只有几个百分点。多处优化积累后，Llama-3.2-1B Q4_K_M 在记录中达到约 50.3 token/s，Qwen3-4B Q4_K_M 约 15.6—15.9 token/s。它们属于 Adreno 690 的板测，和 Orin 的结果要分别读。

## 微内核的代价，会直接出现在出字速度里

EwokOS 把许多服务放在独立用户态进程里。GPU 客户端需要通过进程间通信，也就是 IPC，将请求交给驱动服务。这样的结构便于模块独立维护，同时把通信和调度引入了关键路径。

项目在 11 月 29 日记录过一次性能回归。干净重编后，旧增量构建中约 99 token/s 的结果无法按原样复现。追查发现，一次 IPC 重试策略变更让短等待过早进入睡眠退避，GPU 核本身的耗时没有变化，任务提交之间的间隙却变长了。历史修复后相邻测试均值从约 91.46 回到 97.43 token/s，输出保持一致。[回归调查](https://github.com/MisaZhu/ewokos.projects/blob/dcdca257982a4405a0c8a8b440d61fcbbbbed829/llm/docs/handover.md)

当前固定提交的实现又有变化。它保留 64 次快速重试，随后进入睡眠，退避初值为 500 微秒，并按条件增加。历史文档中的 `sched_yield` 阶段已经移除。下面节选自当前 `ipc.c` 第 88—91 行附近。

```c
if (++retries > IPC_CALL_SPIN_RETRIES) {
    usleep(backoff);
    if (backoff < 20000)
        backoff *= 2;
}
```

[当前 IPC 源码](https://github.com/MisaZhu/ewokos/blob/7441105728dba78de9139b28c0c96dacba706ad2/system/basic/libc/libewoksys/ewoksys/src/ipc.c#L74-L96)因此不能直接对应那次历史修复的测量结果。睡眠释放 CPU 给其他进程使用，快速重试减少短请求的等待，两者之间需要在具体负载下找平衡。这个案例揭示了一处实在的性能来源：GPU 的计算任务足够快后，操作系统如何等待，会影响它能否及时拿到下一项任务。

## 怎样判断那些“超过 TensorRT”的数字

传播最广的说法，是 KUDA 在 Orin Nano Super 上比 TensorRT Edge-LLM 更快。要把这个倍率解释清楚，需要同一块板的功耗与频率、模型文件及量化方案、输入长度、生成长度、采样方法、并发和测量范围。尤其要区分读取输入的预填充速度、逐 token 解码速度，以及整个请求的等待时间。

本次阅读的仓库提供了较细的板测、消融与失败记录，但没有据此独立复现传播表格中的全部三方对照。因此，本文采用可追溯到项目原始记录的绝对速度与局部 A/B 结果。微内核、量化布局、算子选择和提交方式同时变化，单个端到端倍率无法分出每项贡献。

| 项目记录 | 测试条件 | 能帮助理解什么 |
|---|---|---|
| Orin 的 Llama 约 99 token/s | Q4_K_M，短计数提示，64 token 生成 | 特定短解码路径的速度 |
| Orin 的 Llama 约 92 token/s | 同系列配置，强制生成 1,000 token | 更长生成下的解码变化 |
| Adreno 的 Llama 约 50.3 token/s | Q4_K_M，96 token 测试 | 另一硬件后端的实际记录 |
| IPC 历史修复约提升 6.5% | 同一 gpud 与算子，相邻 A/B | CPU 等待策略对这组请求的影响 |

上述速度均为项目自报。短计数输出的一致性，有助排查某次优化改变结果，但模型整体精度、长上下文质量和各种架构的正确性仍要分别评估。

本次也尝试了公开的 CPU 模拟自检。原脚本使用源码通配符，带入了 Makefile 已排除的三个旧 Orin 文件，发生编译错误。按正式构建清单排除它们、补入缺失的量化源文件并选择匹配的工具链后，程序完成编译，运行到 `kuModuleLoad` 返回“operation not supported”，自检仍未完成。CPU 模拟可以核对部分计算与参数打包，GPU 实际执行和性能仍要上板验证。[构建清单](https://github.com/MisaZhu/ewokos.projects/blob/dcdca257982a4405a0c8a8b440d61fcbbbbed829/kuda/libs/kuda/Makefile) · [原始测试脚本](https://github.com/MisaZhu/ewokos.projects/blob/dcdca257982a4405a0c8a8b440d61fcbbbbed829/llm/scripts/run_sim_selftest.sh)

## 它最可能先改变哪类设备

EwokOS 与 KUDA 给端侧开发者提供了一条可以研究和改造的路径。应用围绕较小的计算接口组织推理，各 GPU 后端承担硬件差异，再按少量目标模型做量化布局和调度优化。固定功能的边缘设备更容易接受这种工作方式，因为设备、模型和负载都比较明确。

代价也很具体。新模型需要补齐算子和正确性测试，新 GPU 需要驱动与编译后端，面向应用还需要线程安全、工具链和长期维护。共享物理内存的板卡能够受益于更少的数据复制，实际还要处理缓存一致性、设备映射与资源生命周期。硬件固件和第三方编译组件也属于部署依赖。[英伟达后端记录](https://github.com/MisaZhu/ewokos.hardwares/blob/843266fad708814cf33d942c9b8a5913c54b7390/nvidia/orin.nano/docs/ga10b-3d-handover.md)展示了其中的启动与设备管理工作。

这套源码最值得借鉴的是优化的顺序。先算每个 token 读多少权重，再看算子能否合并，最后查 GPU 有没有在等 CPU。沿着这条线，能解释为什么一套规模较小的计算栈可以在特定任务上取得很高效率，也能看到把它扩展到更多模型与设备还要完成哪些工作。

## 原始资料

点击文末“阅读原文”查看全部源码、固定版本及测试记录。
