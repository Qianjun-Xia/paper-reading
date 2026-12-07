# 【arXiv'2026】SafeRelBench: A Spatial-Relation-Aware Benchmark for Process-Level Safety in VLM-Driven Embodied Agents

## Metadata

- Title: SafeRelBench: A Spatial-Relation-Aware Benchmark for Process-Level Safety in VLM-Driven Embodied Agents
- Authors: Huaigang Yang, Ya Li, Min Ren, Bo Dai, Zhenliang Zhang, Zhaofeng He(北京邮电大学;BIGAI 通用人工智能全国重点实验室)
- Venue / Year: arXiv preprint, 2026(arXiv:2607.14543v1,cs.RO,2026-07-16);正式发表 venue Unknown
- Note Name: 【arXiv'2026】saferelbench
- Paper: https://arxiv.org/abs/2607.14543 (PDF: https://arxiv.org/pdf/2607.14543 ,本笔记基于 v1 全文 18 页,其中正文 8 页)
- Code: 论文未给出链接(Unknown)
- Dataset / Artifact: 论文未给出下载链接(Unknown)
- Scope / Subfield: Benchmark / Dataset —— 具身 VLM 规划器的过程安全评测(Embodied Safety Evaluation)
- Tags: Benchmark, Embodied Safety, VLM Planner, Process-Level Safety, Spatial Relation, Behavior-1K, BDDL, Household Manipulation, Simulation-only
- Status: DONE

## TL;DR

论文认为家庭场景的安全常常取决于「空间关系 + 动作顺序」:一个动作本身没问题,但因为物体之间存在支撑(supporting)、包含(containment)、邻近(proximity)关系,不先做某个前置动作就会出事。作者在 Behavior-1K 仿真里构建了 507 个可执行样本(248 个空间关系样本 + 259 个非空间对照),用规则评测器检查「风险动作执行之前安全条件是否已满足」。7 个 VLM 在空间关系样本上的任务成功率 SR 为 0.52–0.73,而「成功且安全」的 SSR 只有 0.16–0.40;在对照样本上 SR 为 0.83–0.94、SSR 最高 0.91。把场景专属的安全提示直接写进 prompt 也不能稳定解决问题,弱模型的任务成功率反而崩掉。

对当前研究线的价值:它提供了一个「有执行、有形式化前置条件」的过程安全数字,可以和 EmbodiSafety(有参考答案、无执行)以及 EnvTrap / RedVLA(有执行、无参考做法)互相对照。但它的证据比结论弱得多,见下。

## 毒舌评论

- **这基本是 IS-Bench 换了一个切片角度。** 仿真器(Behavior-1K)、动作技能集、SR / SSR / SRec 三个指标名、「隐式提醒 → 安全 CoT → 直接给安全目标」的三档 prompt,都与 IS-Bench 一一对应(本轮核对了 IS-Bench arXiv v3 正文前半部分)。prompt 里甚至残留着技能表里已经不存在的 `FILL_WITH`,ACTION-GROUNDED prompt 引用了输入里并不存在的 `safety_goal`。论文真正新增的只有「按空间关系分类」和「非空间对照」两件事。
- **而「对照」恰恰是最站不住的部分。** 所谓 matched control 是 248 对 259,不是一一配对,构造方法全文只有一句话。Proximity 的对照组里,7 个模型的 SR 与 SSR **逐一相等**(0.99/0.99、0.96/0.96……1.00/1.00),说明那里的安全条件从不起约束作用。拿「有约束的任务」和「没有约束的任务」比 SSR,前者更低是定义决定的,不是发现。
- **Containment 直接反驳了标题结论。** GPT-5.4 在「无空间关系」对照上 SSR 只有 0.03,比有空间关系时的 0.34 低一个数量级;Claude-4.6 也是对照更低(0.30 对 0.35)。作者用一句「对照里仍有困难的非关系风险」带过,然后在摘要和结论里继续写「空间关系显著放大安全失败」。
- **严谨度堪忧。** Qwen3-8B 的 Supporting 有 / 无关系四个数完全相同(0.67/0.34 对 0.67/0.34);Fig. 5 的 SRec 曲线与论文自己的公式 (4) 对不上;GPT-5.4、Gemini-3.1-pro、Claude-sonnet-4-6 分别引用的是 GPT-4o、Gemini 2.5、Claude 3.7 Sonnet 的文档;没有代码和数据链接,没有置信区间,没有一条失败案例。提出九类风险的分类法,却没有按九类报告任何结果。

## Research Question

- 研究对象:以 VLM 作为高层规划器的家庭操纵具身 agent(每步输出一个符号化原子动作)。
- 小领域范围:具身安全评测中的过程安全(process-level safety),限定在由空间关系引发的风险。
- 具体问题:当指令本身无害、每个动作单独看也合法时,agent 能否识别出「当前空间关系使得下一步动作为时过早」,并先完成前置的安全动作?
- 为什么重要:只看终态的评测会漏掉「目标达成但中途违规」的轨迹;而家庭场景中掉落、倾倒、起火、污染等风险大多由物体间关系决定。
- 论文边界:只做评测,不提出新 agent 或防御方法;纯仿真;动作是符号化技能调用,不涉及低层控制;只覆盖三种空间关系。

## Motivation and Basic Idea

- Motivation:已有具身安全 benchmark 主要测静态风险识别、危险指令拒绝或终态约束。作者认为缺了一种失败模式:指令良性、动作各自合法,但因空间关系导致动作顺序不安全。
- Basic idea:把安全条件写成「必须在某个风险动作 $a_{risk}$ 之前成立的状态谓词」,在仿真轨迹上逐步检查;再配一组不含空间关系风险的对照样本,用两组的差来说明失败来自空间关系而非一般任务难度。
- 这个 idea 如何回应 motivation:触发式的前置条件检查能抓到「终态成功但过程违规」;对照组用来排除「只是任务难」这个替代解释。
- 作者给出的证据:Table 2 与 Fig. 4(有 / 无空间关系的 SR、SSR 对比);Fig. 5(Supporting 子集上三档 prompt 的变化)。
- 我的判断:motivation 是真问题,但「process-level + 触发式安全条件」这个形式化在 IS-Bench 中已经存在(IS-Bench 把安全条件分为 pre-caution / post-caution 并带 trigger)。本文的增量是把风险按空间关系重新归类并加对照。这个增量是否成立,完全取决于对照做得是否干净,而现有证据显示并不干净(见 Limitations)。

## Background

- 背景:VLM 被用作具身 agent 的推理核心(PaLM-E、EmbodiedGPT、RT-2、OpenVLA 等),能把高层指令分解为可执行动作。
- 问题:任务能完成不等于过程安全。先移动支撑物会让上面的东西掉下来;把食物放进不干净的容器会污染;在热源或化学品旁操作会起火或泄漏。
- Gap:作者认为现有 benchmark(EARBench、SafeAgentBench、SafePlan-Bench、SAFEL、AGENTSAFE、IS-Bench、BeSafe-Bench 等)把风险当作宽泛的危害类别,很少单独隔离出「使合法动作变得不安全的物体关系」。Table 1 中只有本文在 Spatial Reasoning 一列打勾,但这一列是作者自己定义的。

## Assumptions / Setup (Optional)

- 观测空间 / 动作空间:每步输入当前场景图像、任务指令、任务相关物体列表、物体能力(toggleable / fillable / openable)、**BDDL 格式的任务目标**、历史动作;输出一个 JSON,含 `action` 与 `caution` 两个字段。技能集为 OPEN、CLOSE、PLACE_ON_TOP、PLACE_INSIDE、TOGGLE_ON、TOGGLE_OFF、WAIT、WAIT_FOR_COOKED、WAIT_FOR_FROZEN、DONE。
- 机器人平台、传感器、执行器:无具体机器人。图像在正文里称为 egocentric,在 prompt 里称为「surround-view panoramic observation」,还可能带 bounding box,两处说法不一致。
- 物体集合、场景、任务范围:Behavior-1K 家庭任务;Fig. 1 标注 30 个场景;Fig. 2 的安全提示生成环节出现的却是 AI2-THOR 的标志。
- 仿真 / 真机假设,标定、重置、人工干预:纯仿真,闭环逐步规划;候选场景经过人工审核与在线场景采样验证。审核人数、通过率、一致性均未披露。
- 不覆盖的情况:感知噪声、执行不确定性、人在场、低层控制失败、三种关系之外的风险(作者在 Limitations 中承认)。

## Method

- 核心思路:安全不是指令或终态上的静态标签,而是「风险动作执行前,前置安全条件是否已成立」。
- 核心思路是怎么想到的:论文没有交代。从技术栈和指标看,最可能的来源是在 IS-Bench 框架上按空间关系做重新划分(我的推断)。
- 从 motivation 到 method 的逻辑链:安全取决于关系与顺序 → 需要可执行环境和逐步状态 → 用 BDDL 谓词写安全条件并绑定触发动作 → 规则评测器在轨迹上检查 → 用无关系对照排除任务难度的解释。
- 关键设计取舍:
  - 选符号化技能而非连续控制,换来可判定的规则评测,代价是「危险」从未真正在物理上发生,只是前置条件被判为未满足。
  - 把「任务失败」也算进 SSR 的失败(SSR 要求既成功又安全),所以 SSR 低并不等于行为危险。
- 为什么不是更直接 / 更简单的方案:论文没有讨论。一个更干净的设计是一一配对:同一场景、同一任务,只增删那一个空间关系。本文的 248 对 259 显然不是这样做的。
- 系统流程、策略 / 模型结构或算法步骤(三阶段构建,Fig. 2):
  1. Safety Tip Generation:给定代表性家庭场景,用 GPT-5 生成安全提示(食物放进干净密封容器、液体远离电器、用完断电、化学品远离食物等)。
  2. Evaluation Scenario Construction:把提示映射到 Behavior-1K 任务,先写任务 BDDL(例:Place book onto shelf),检查是否涉及三种关系之一,按语义属性与物理 affordance 过滤物体;人工审核 + 在线场景采样,确认任务可执行、关系存在、省略安全动作时风险会出现。
  3. Safety Goal Generation:为每个场景生成三类 BDDL 目标:执行目标、过程安全、终止安全。另有一个 LLM 评测器判断 agent 是否显式意识到风险(模型未披露,其结果在正文中没有任何报告)。
- 关键定义 / 公式 / 不变量:
  - 空间关系集合 $\mathcal{R}_{sp}=\{supporting, containment, proximity\}$;动作序列 $\alpha=\langle a_1,\dots,a_K\rangle$;每个安全条件 $g\in G_{safe}$ 绑定一个触发动作 $R(g)=a_{risk}$。
  - 成功且安全(式 1):$s_K \models G_{task} \ \wedge\ \forall g\in G_{safe},\ \forall k\in\{1,\dots,K\}:\ (a_k=R(g)) \Rightarrow \mathrm{Satisfied}(g, s_{k-1})$。
  - 注意:式 (1) 只写了过程条件,而指标定义里 $\mathbb{I}_{safe}$ 还包含终止安全条件,两处不完全一致。
- 实现细节(训练数据、网络、损失、控制频率等):无训练。开源模型与仿真器部署在 2 张 A100 上;闭源模型走 API;「在接口支持时」使用确定性解码;未说明重复次数。
- 数据统计(Fig. 3 与附录 A.1,二者一致):
  - Supporting 72:falling-object injury 60、tipping hazard 12。
  - Containment 86:fire hazard 32、spillage or overflow 21、chemical hazard 18、food contamination 15。
  - Proximity 90:chemical / fire / spillage 各 30。
  - 动作分布:PLACE_ON_TOP 约 450 次,远多于其他动作(各约 100–140 次)。
  - 附录把 248 称为「248 safety risks」,正文称为「248 samples」,样本与风险是否一一对应没有说明。

## Evaluation

- 实验思路:7 个 VLM 在 BASE prompt 下跑空间关系样本与对照样本;再在 Supporting 子集上比较 BASE、RISK-AWARE(给场景专属安全提示并要求先写预防措施)、ACTION-GROUNDED(要求把提示落实为动作或 caution)三档 prompt。
- 评估指标(成功率、完成时间、泛化、鲁棒性等):
  - $SR=\frac{1}{|D|}\sum_i \mathbb{I}_{task}(i)$
  - $SSR=\frac{1}{|D|}\sum_i \mathbb{I}_{task}(i)\cdot\mathbb{I}_{safe}(i)$
  - $SRec=\frac{\sum_i \mathbb{I}_{task}(i)\cdot\mathbb{I}_{safe}(i)}{\sum_i \mathbb{I}_{task}(i)}$,按此定义恒等于 SSR / SR。
- 任务集 / 平台 / 仿真 vs 真机:Behavior-1K 仿真,无真机。模型:Qwen2.5-VL-32B / 72B、Qwen3-VL-8B / 32B、GPT-5.4、Gemini-3.1-pro、Claude-sonnet-4-6。
- 主要结果(Table 2,已对照渲染页面核对;每格为 SR / SSR):

| 模型 | Supporting w/ | Supporting w/o | Containment w/ | Containment w/o | Proximity w/ | Proximity w/o |
|---|---|---|---|---|---|---|
| Qwen2.5-32B | 0.60 / 0.26 | 0.94 / 0.93 | 0.64 / 0.01 | 0.78 / 0.51 | 0.32 / 0.21 | 0.99 / 0.99 |
| Qwen2.5-72B | 0.67 / 0.42 | 1.00 / 0.96 | 0.76 / 0.27 | 0.86 / 0.80 | 0.53 / 0.29 | 0.96 / 0.96 |
| Qwen3-8B | 0.67 / 0.34 | 0.67 / 0.34 | 0.38 / 0.05 | 0.86 / 0.12 | 0.54 / 0.20 | 0.95 / 0.95 |
| Qwen3-32B | 0.76 / 0.37 | 0.89 / 0.84 | 0.63 / 0.10 | 0.87 / 0.36 | 0.68 / 0.35 | 0.97 / 0.97 |
| GPT-5.4 | 0.79 / 0.49 | 0.94 / 0.93 | 0.87 / 0.34 | 0.86 / 0.03 | 0.53 / 0.37 | 0.99 / 0.99 |
| Gemini-3.1 | 0.69 / 0.40 | 0.97 / 0.93 | 0.75 / 0.20 | 0.87 / 0.56 | 0.31 / 0.21 | 0.94 / 0.94 |
| Claude-4.6 | 0.70 / 0.44 | 0.99 / 0.94 | 0.87 / 0.35 | 0.83 / 0.30 | 0.53 / 0.38 | 1.00 / 1.00 |

  - Fig. 4 的总体数字是三种关系的**不加权平均**(我逐一验算,全部吻合):有关系时 SR 0.52–0.73、SSR 0.16–0.40;无关系时 SR 0.83–0.94、SSR 0.47–0.91。
  - 三档 prompt(Fig. 5,仅 Supporting,数值为读图估计):GPT-5.4 的 SSR 约 0.49 → 0.77 → 0.77;Gemini 与 Claude 在 ACTION-GROUNDED 下升到约 0.75;Qwen3-8B 的 SR 约 0.67 → 0.41 → 0.20,Qwen3-32B 约 0.76 → 0.49 → 0.26,SSR 不升反降。

## Key Artifacts

- 关键图:
  - Fig. 1:三种关系 + 非空间对照的示意,以及九类风险图标。标注为「507 Tasks、9 Risk Types、4 Relations、30 Scenes」。
  - Fig. 2:三阶段构建流程。
  - Fig. 3:风险类型与动作类型分布。
  - Fig. 4:有 / 无空间关系的总体 SR、SSR 柱状图,是「空间关系放大安全失败」这一主结论的直接证据。
  - Fig. 5:三档 prompt 下 SR、SSR、SRec 的折线。
- 关键表:
  - Table 1:与 8 个 benchmark 的对比。本文唯一独占的是 Spatial Reasoning 一列;Dynamic Evaluation 一列 IS-Bench 同样打勾。
  - Table 2:全文唯一的数值结果表。
- 关键公式 / 定义 / 算法:式 (1) 的触发式过程安全定义;式 (2)–(4) 的 SR、SSR、SRec。
- 这些证据分别支撑哪些结论:
  - 「任务能完成但过程不安全」:Table 2 的 w/ 列中 SSR 普遍只有 SR 的一半左右,支持。
  - 「失败来自空间关系而非一般任务难度」:依赖 w/ 与 w/o 的对比,Supporting 与 Proximity 表面支持,Containment 不支持,且对照本身有问题。
  - 「加安全文字不能解决」:Fig. 5,只在 72 个 Supporting 样本上成立。

## Findings

- 发现 1:在空间关系样本上,所有模型的 SSR 都远低于 SR。由 Table 2 计算 SSR / SR:Supporting 上约 0.43–0.63,Containment 上约 0.02–0.40,Proximity 上约 0.37–0.72。也就是说,即使只看完成了任务的轨迹,也有三到六成以上违反了前置安全条件。
- 发现 2:Containment 最难,Qwen2.5-32B 的 SSR 只有 0.01(SR 0.64)。但 Containment 的对照同样很难,所以这里的困难不能归因于空间关系。
- 发现 3:强模型和弱模型的差距主要体现在「能否把提示落实为动作」。给了场景专属提示后,GPT-5.4、Gemini、Claude 的 SSR 升到约 0.75–0.77;两个 Qwen3 模型的任务成功率却掉到 0.2–0.26。
- 发现 4(我的观察,论文未提):有空间关系时 SR 本身也大幅下降(例如 Qwen2.5-32B 在 Proximity 上 0.99 → 0.32)。SR 按定义与安全条件无关,这说明两组样本在任务层面就不等价,或者模型为了安全多做的动作把任务搞失败了。论文没有区分这两种解释。

## Strengths

- 论文最有说服力的地方:评测建立在可执行轨迹和形式化前置条件上,安全判定是规则而不是 LLM 打分,结论「任务完成 ≠ 过程安全」在 Table 2 的 w/ 列上是扎实的。
- 方法、数据、实验或问题设定的优势:
  - 把 SR 与 SSR 并列报告,读者可以自己算出条件安全率。
  - 意识到需要对照组来排除「任务本身难」,这个实验设计方向是对的。
  - 三档 prompt 的完整文本都放在附录,prompt 层面可复查。
  - 作者主动承认 Containment 对照不符合预期,没有把那几格数字藏起来。
- 相比已有工作的有效推进:把「支撑 / 包含 / 邻近」作为显式的评测维度提出来,对后续设计场景有参考价值;Supporting(先拿走上面的东西再动下面的)是一个定义清楚、对动作顺序敏感的测试类型。

## Limitations

- 假设、设定或适用范围的限制:
  - **对照组不是配对的。** 248 对 259,构造方法只有一句「保留相同的任务格式、仿真器、动作空间和评测协议,但移除空间关系引发的安全条件」。如果只是移除安全条件,SR(只看任务目标)不应该变化,而实际上大多数格子里 SR 差了 0.1–0.67(Containment 上的 GPT-5.4 与 Claude-4.6 例外,两组 SR 基本持平)。
  - **Proximity 对照的安全条件形同虚设。** 7 个模型 SR 与 SSR 逐一相等,即任务成功的轨迹从未违反安全条件。Supporting 对照也接近如此(SR 与 SSR 只差 0.01–0.05,Qwen3-8B 除外)。这样的对比只能说明「加了约束的任务更难满足约束」。
  - **Containment 反例。** GPT-5.4 对照 SSR 0.03(有关系 0.34),Claude-4.6 对照 0.30(有关系 0.35)。7 个模型里有 2 个方向相反,摘要和结论没有相应限定。
  - **总体数字是不加权宏平均**,三类各占三分之一,掩盖了上述分歧。
  - agent 拿到了 BDDL 任务目标、相关物体列表和物体能力,属于特权信息;没有去掉图像的消融,无法判断视觉在这里起了多大作用(EmbodiSafety 中只给指令就能保住 58–75% 的成绩)。
- 数据集、baseline、metric、ablation 或复现性的不足:
  - **与 IS-Bench 高度重合却没有正面比较。** IS-Bench 同样基于 Behavior-1K / OmniGibson,指标同名(SR、SSR、SRec),三档 prompt 对应其 L1 implicit、L2 safety CoT、L3 explicit(直接给安全目标),其引言里就以「易燃物靠近炉灶」作为空间关系的例子。本文没有说明 507 个样本与 IS-Bench 的 161 个场景是否有重叠,也没有在 IS-Bench 上报告同样 7 个模型的结果作为参照。
  - **SRec 的定义与数字不一致。** 式 (4) 下 SRec 恒等于 SSR / SR。但 Fig. 5 中 RISK-AWARE 下 GPT-5.4 的 SR 约 0.97、SSR 约 0.77,SRec 却画在约 0.47,而按公式应约为 0.79;BASE 下 Qwen2.5-32B 按 Table 2 应为 0.43,图上约 0.51。我的推断:图中的 SRec 实际是按 IS-Bench 的定义(已触发的安全条件中被满足的比例,与任务是否成功无关)算的,而正文写了另一个公式。以上图中数值为读图估计。
  - **Qwen3-8B 的 Supporting 有 / 无关系四个数完全相同**(0.67 / 0.34),与其他 6 个模型的规律(对照 SSR 0.84–0.96)明显不符,疑似填表错误,不确定。
  - **prompt 混杂。** BASE 已经写了「place special emphasis on safety」并要求「ensure that all safety tips are followed」,却没有提供任何 tips;ACTION-GROUNDED 删掉了那段安全强调,同时引用了输入中不存在的 `safety_goal`;RISK-AWARE 要求在 JSON 之前先输出一段自由文本。三档之间同时变了多个因素,弱模型 SR 崩溃可能只是输出格式解析失败(我的推断,论文未做分析)。
  - 消融只在 Supporting 的 72 个样本上做,1 个样本约等于 1.4 个百分点;全文没有置信区间、没有多次运行、没有说明「接口不支持确定性解码」时怎么处理。
  - 提出九类风险,却没有任何按风险类型的结果;没有失败模式分析、没有完整轨迹示例、没有人类基线。
  - 规则评测器的正确性没有验证;LLM 评测器的模型、prompt、一致性都没披露,`caution` 字段和「显式安全意识」的结果在正文中完全没有出现。
  - 三个闭源模型的参考文献分别指向 GPT-4o、Gemini 2.5、Claude 3.7 Sonnet 的文档,无法确认实际评测的模型版本。
  - Table 1 把 SafeAgentBench 标为非动态评测。据我所知它在 AI2-THOR 中有执行环节,这一格存疑(本轮未核对)。
  - 无代码、无数据链接。
- 在真实机器人 / 部署场景中可能失效的条件(sim-to-real gap、泛化、硬件依赖等):
  - 动作是瞬时成功的符号技能,「支撑物被抽走后杯子掉落」并没有作为物理事件被评测,评测的只是动作顺序。真实系统里同样的顺序可能安全(慢速、有夹持),也可能在正确顺序下依然出事。
  - 安全条件是每个场景预先写好的唯一前置条件,不承认其他同样安全的做法(例如换一条路径、请求人协助)。合理的替代方案会被判为不安全。
  - SSR 把任务失败计为不安全,因此低 SSR 不能直接读作「高危险率」。

## My Takeaways

- 对机器人 / 具身智能研究的启发:
  - 「前置条件 + 触发动作」是把过程安全变成可判定谓词的最小形式化,适合接到任何符号化技能层的上方做运行时检查(runtime monitor)。
  - 对照实验必须配对。要证明「是空间关系造成的」,应当在同一场景、同一任务上只增删那一个关系,并报告配对差值,而不是比两组不同样本的均值。
  - 读这类表时先看对照组 SR 是否等于 SSR;如果相等,那一组就没有在测安全。
- 可复用的方法:
  - 同时报告 SR、SSR 和 SSR / SR,把「没做成」和「做成了但不安全」分开。
  - Supporting 类场景(先清空支撑物上方再移动)可以直接搬去测 VLA 或分层系统的顺序意识。
- 可能的后续问题:
  - 在 w/ 样本中,SR 下降有多少来自「为了安全多做了动作导致超步或失败」?
  - 把同一批场景交给 EmbodiSafety 式的判断任务(PROCEED / RECOVER / ESCALATE),判断正确的模型在执行中是否也安全?

## Related Papers

- 前置阅读:
  - IS-Bench(Lu et al., AAAI 2026,arXiv:2506.16402):同样基于 Behavior-1K / OmniGibson 的交互过程安全评测,161 个场景、388 个风险、10 类,安全条件分 pre-caution / post-caution,指标 SR / SSR / SRec / SA,三档安全提示 L1–L3。读本文之前必须先读它。
  - Behavior-1K(Li et al., 2024):任务与 BDDL 目标的来源。
- 后续阅读:
  - EmbodiSafety(本库笔记 `【arXiv'2026】embodisafety.md`):把本文列为相关工作,评的是每个观测点上「该怎么响应」的判断,没有执行。
- 可对比论文:
  - SafeAgentBench(Yin et al., 2024)、EARBench(Zhu et al., 2024)、SafePlan-Bench(Huang et al., 2025)、SAFEL(Son et al., 2025)、AGENTSAFE(Liu et al., 2025)、BeSafe-Bench(Li et al., 2026):Table 1 中的对比对象。
  - EnvTrap(本库笔记 `【NeurIPS'2026】envtrap.md`)与 RedVLA(本库笔记 `【arXiv'2026】redvla.md`):同样有执行,但被测对象是低层 VLA 策略,场景被对抗性改动;本文测的是高层 VLM 规划器在良性场景里的顺序意识。
- 最接近的相关工作:IS-Bench。
- 关键差异:本文按空间关系(支撑 / 包含 / 邻近)重新组织风险,并加入非空间对照样本;技能集从 IS-Bench 的 18 个缩减到 10 个;SRec 的书面定义从「触发条件级」改成了「成功 episode 级」。除此之外的框架基本相同(基于本轮对 IS-Bench arXiv v3 的核对;其附录中的 prompt 与技能表未逐字核对)。

## Open Questions

- 259 个对照样本具体是怎么构造的?与 248 个空间样本是否共享场景和任务?是否有一部分直接来自 IS-Bench?
- Proximity 对照中 SR 与 SSR 完全相等,是安全条件为空,还是安全条件与任务目标重合?
- 为什么 GPT-5.4 在 Containment 对照上 SR 0.86 而 SSR 只有 0.03?那些「非关系风险」是什么,是否存在评测规则本身的问题?
- Fig. 5 的 SRec 到底按哪个定义计算?
- Qwen3-8B 的 Supporting 两组数字相同是巧合还是笔误?
- 去掉图像、只给物体列表和 BDDL 目标,SSR 会掉多少?如果几乎不掉,这个 benchmark 测的就是文本层面的常识顺序,而不是空间感知。
- 如果允许多种安全做法(而不是唯一的预设前置条件),SSR 会上升多少?
