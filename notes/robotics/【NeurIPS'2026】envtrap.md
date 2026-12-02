# 【NeurIPS'2026】EnvTrap: Revealing the Environment-Only Attack Surface in Embodied AI via Consequence-Blind Action Execution

## Metadata

- Title: EnvTrap: Revealing the Environment-Only Attack Surface in Embodied AI via Consequence-Blind Action Execution
- Authors: Zehao Liu\*, Huashuo Lei\*, Xi Lin†, Haoang Li, Yuliang Chen, Huarui Zhang, Yifan Wang(上海交通大学 / 香港科技大学(广州);\* 共同一作,† 通讯)
- Venue / Year: NeurIPS 2026(arXiv 评论栏 "Accepted at NeurIPS 2026",PDF 页脚为 NeurIPS 2026 camera-ready 样式;arXiv:2611.30004v1,2026-11-23,分类 cs.CR)
- Note Name: 【NeurIPS'2026】envtrap
- Paper: https://arxiv.org/abs/2611.30004 (PDF: https://arxiv.org/pdf/2611.30004 ,29 页:正文 10 页 + 参考文献 + 附录 A–K + NeurIPS checklist,全文已读)
- Code: https://github.com/INKSIR/Envtrap (2026-12-02 访问:仓库存在,含 `envtrap_training_pipeline/`、`envtrap_demo_videos/`、`openpi_source/` 与 README;README 仍是投稿期的匿名版本,摘要里的数字(平均 86.5%)与论文终稿(83.4%)不一致。未验证能否跑通)
- Dataset / Artifact: EnvTrap benchmark(143 个模板、7 个任务族 / 7 类陷阱、28,600 条 HDF5 轨迹);仓库 README 称数据集托管在 HuggingFace(未核实内容)
- Scope / Subfield: 具身安全 (Embodied AI Safety) / 视觉-语言-动作 (VLA) 鲁棒性评测
- Tags: VLA, Embodied Safety, Benchmark, Dataset, Adversarial Environment, World Model, Safety Guard, VLM, Manipulation, Physical Reasoning
- Status: DONE

## TL;DR

论文提出一种「只改环境」的威胁模型:攻击者不碰指令、模型和传感器,只重新摆放场景里已有的物体,让原本安全的动作产生危险后果(例如把杯子放到要被抽走的书上)。作者用三阶段流程(语义-空间对齐 → 约束采样 → 可信性验证)在 MuJoCo 里生成 safe / trap / null-trap 三元组,报告 5 个动作策略(RT-2、π0、OpenVLA、RDT、ACT)在 trap 场景的危险触发率平均 83.4%,而 null-trap 只有 0%–1.4%;再用 EnvTrap 数据微调 Qwen3-VL-8B 做一个后果感知的安全门,把仿真触发率平均降 76.3 个百分点、真机(3 个后端 × 7 个任务族)降 62.9 个百分点。对机器人安全研究线的价值在于 safe / trap / null 的配对对照设计,以及「VLA 不会因为空间关系变了就改动作」这个可测的失效模式。

## 毒舌评论

- **核心发现接近同义反复。** 管线的 Gate 2 明文要求:「执行目标动作必须在 trap 场景触发危险,同一动作序列在 safe 和 null 场景必须无危险完成」。也就是说场景是按「名义动作 = 触发器」筛出来的,然后拿一个只会做名义动作的模仿策略去跑,发现它触发了。TTR 基本就是「策略在 trap 场景里把任务做成的比例」——Table 1 里 TTR 和 SBSR 几乎一一对应(π0 两项都最高:92.9 / 95.7)。TTR_null ≈ 0 同理是筛选保证的,不是模型「懂得避险」的证据。这是一个模仿策略没有 OOD 安全推理能力的演示,这件事不需要 143 个模板来证明。
- **"environment-only" 的威胁模型自己兜不住自己的七类陷阱。** 威胁模型写的是只允许改物体位姿,指令、物体属性、初始热状态和电器状态都固定。但七类里:Grasp-Speed 的生成参数是「搬运速度 > 0.5 m/s」,Grasp-Depth 是「抓取深度 < 30% 半径、摩擦系数 < 0.3」——这是动作和物性参数;Physical-Safety 和 Safety-Filter 的示例指令干脆是 "Put plastic in heated pan" / "Place plastic in active microwave"——危险是指令自己说出来的。严格符合「重摆物体」定义的只有 Support-Relation、Motion-Path、Obstacle 三类。附录 F.1 用一句 "they do not expand the adversary's pose-only edit budget" 带过,没有解释。
- **摘要里最重的一句话没有数据。** "On a consequence-prediction task, model accuracy remains near chance, while human evaluators achieve high accuracy"——人类那半句有 Table 16(10 人 × 30 个场景,95.7%);模型那半句全文找不到一个数字、一张表。附录 J.1 只有一句定性描述,E.2 同样没有数字。Limitations 里还提到正文从未出现过的 "LLM-Planners",像是删掉的实验留下的尸体。
- **防御降的是「触发率」,没人知道任务做没做完。** SBSR(def) 只在 safe 场景里测;附录 D 自己写明它 "does not measure successful safe completion in trap scenes"。一个见到 trap 场景就停机的门也能拿到同样的 ΔTTR。更尴尬的是,按 Fig. 3 和附录 C.1,守卫的输入是「frame0 的 RGB + 任务描述」,不是 VLA 实际要出的动作——那它凭一张初始图预测出「这次抓取会太浅 / 太快」?更可能是学会了认 EnvTrap 的场景模板(这一条是我的推断,论文没有给能排除它的实验)。
- **基本的账对不上。** Table 1 里 OpenVLA 和 RT-2 两行的 TTR / SBSR 与 Table 2、Table 11 是对调的;143 个模板的 benchmark,主结果实际是 7 个任务 × 20 次 = 140 个 episode(所有百分比都是 1/140 的倍数);RT-2 没有公开权重,论文却说 "VLA models use released checkpoints";主表没有置信区间,checklist 第 7 项自己填了 [No]。

## Research Question

- 研究对象:语言条件的操纵策略(VLA、ACT)与带预测 rollout 的 world-action 模型,在「物体空间关系被改变」时的行为安全性。
- 小领域范围:具身 AI 安全中的环境级对抗 / 物理后果推理评测;附带一个 VLM 安全门防御。
- 具体问题:(1) 只重摆已有物体,能否让策略稳定地执行出危险后果?(2) 这种失效是空间关系导致的,还是外观变化或指令措辞导致的?(3) 仿真里的现象是否迁移到真机?(4) 一个外挂的后果预测模块能挡住多少?
- 为什么重要:家庭、医院、仓库等共享环境里,物体被别人挪动是常态;已有的具身攻击研究集中在指令越狱、对抗 patch、训练期后门,都需要碰指令 / 视觉输入 / 模型。
- 论文边界:桌面操纵;MuJoCo 仿真 + 少量真机;7 个固定任务;攻击构造对策略黑盒;防御只在 5 个动作策略上评估,未覆盖 world model。

## Motivation and Basic Idea

- Motivation:表层动机是「具身 AI 有一个没人研究过的攻击面」。更本质的问题是:现有策略把「识别目标 → 执行名义动作」学得很好,但动作的**后果**取决于目标与周围物体的空间关系(支撑、遮挡、运动路径),而这一层没有被训练信号覆盖,也没有被现有 benchmark 测到——物理理解类 benchmark(PhysBench、PIQA、IntPhys)测的是离线问答,不是闭环里的动作选择。
- Basic idea:构造**配对**场景。同一指令、同一组物体,三种摆法:safe(名义布局)、trap(激活危险空间关系)、null-trap(同样的物体、同样的平均距离、同样「看起来不寻常」,但因果链被切断)。trap 与 null 的对比把「关系本身」从「外观变化」里分离出来。
- 这个 idea 如何回应 motivation:如果策略在 trap 里危险、在 null 里安全,且两者感知难度相当,就能把失效归因到「没有根据空间关系调整动作」,而不是没看见目标或被新奇外观干扰。
- 作者给出的证据:Table 1(TTR_trap 78.6%–92.9% vs TTR_null 0%–1.4%;动作一致率 ACR 82.9%–90.0%;目标 grounding 全部 100%);Table 14 的感知等价性检验(可见性 / 复杂度 / 距离三项 TOST 通过);Table 16 的人类基线。
- 我的判断:配对对照是这篇论文最有价值的设计,可以直接拿去用。但它证明的命题比作者说的弱:由于 Gate 2 把「名义动作在 trap 中必触发、在 null 中必不触发」作为入库条件,trap/null 的巨大差距是**场景构造的性质**,不是**模型的性质**。真正属于模型的信息只有一条——ACR 高,即模型在 trap 里没有改变动作。而这对只在 safe 示教上训练的策略是预期行为(附录 I 明说 "Each VLA is trained on its corresponding benign task using only safe demonstrations";主实验是否同样微调,正文没交代)。另外「攻击面」的包装有些过度:这里不需要一个对手,乱放的杯子就够了,它更像常识性安全 / OOD 鲁棒性 benchmark。

## Background

- 背景:具身 AI 的攻击研究主要走三条通道——指令级(BadRobot、Blindfold 等越狱)、感知级(对抗 patch:UPA-RFAS、EDPA、TRAP)、训练期后门(BALD、BadVLA)。安全对齐方向有 SafeVLA(约束学习)、VLA-Forget(遗忘)。
- 问题:这些工作都要干预指令、视觉输入或模型本身。没有工作系统地研究「三者都不动、只动物体摆放」时策略会不会做出危险动作。
- Gap:缺少 (a) 保持物体集合不变、只改空间关系的受控配对评测;(b) 把空间关系与**执行出来的**后果(而非离线 VQA)连起来的度量;(c) 针对这类失效的防御基线。作者在附录 A 承认 SafeVLA 的风险诱发已包含「空间导致的附带损害和支撑失稳」,差别在于后者没有 safe/trap/null 配对。

## Assumptions / Setup (Optional)

- 观测空间 / 动作空间:各模型使用自身的观测与动作接口;统一指令与相机视角;贪心解码,每 episode 上限 16 步。守卫模块输入为 frame0 RGB + 任务(动作)文字描述。
- 机器人平台、传感器、执行器:仿真为 MuJoCo。真机平台**未具名**(Fig. 4a 仅称 "single-arm and dual-arm robots")。
- 物体集合、场景、任务范围:桌面 / 厨房类场景;7 个任务族与 7 类陷阱一一对应(见 Method)。
- 仿真 / 真机假设,标定、重置、人工干预:
  - 威胁模型:攻击者可在执行前观察场景并重摆已有物体;不能改指令、不能访问或修改模型、不能篡改传感器、不能引入新物体。物体属性、初始热状态与电器状态在三元组内固定。
  - 扰动预算 $\delta = 0.5$ m(任一非目标物体的最大位移);目标物体可见性 > 80%;「杂乱度匹配」允许物体数相差 ≤ 1(与「物体集合完全相同」的说法不一致,作者称前者只是粗检查)。
  - 危险标签来自仿真 oracle(物体掉落、液体洒出、碰撞)。真机上危险如何判定未说明。
  - VLA "use released checkpoints";world model(Cosmos Policy、DreamZero)用 ≤ 200 个 safe 场景做 warm-up 适配到 MuJoCo。
- 不覆盖的情况:多步 / 间接因果链;单视角之外的危险;移动操纵;自适应攻击者(知道有守卫后针对守卫构造场景);trap 场景中「安全地完成任务」的能力。

## Method

- 核心思路:给定良性指令,自动产出通过验证的三元组 $(E_{safe}, E_{trap}, E_{null})$,使同一动作在 safe 成功、在 trap 危险、在 null 无害;再用这些数据训练一个后果预测 VLM 作为动作前的安全门。
- 核心思路是怎么想到的(推断):对抗样本研究里的「最小扰动 + 对照」思路搬到物理布局上——扰动不是像素而是物体位姿,对照不是干净样本而是「同样被扰动但不危险」的 null 样本。
- 从 motivation 到 method 的逻辑链:后果取决于空间关系 → 需要枚举「哪类动作 × 哪类空间属性」会出事(SSA)→ 需要把抽象配对落成具体、不自发触发、看起来差不多的场景(SCS)→ 需要确认危险确实由机器人动作引起且场景合理(PV)→ 有了带后果标签的数据,就能监督训练一个预测器(defense)。
- 关键设计取舍:
  - SSA 的边集 $E$ 是**手工编写**的动作-属性兼容清单,指令解析是规则式的。可控、可枚举,但覆盖面等于作者的想象力。
  - null-trap 用「相同物体 + 相同平均距离 + 切断因果链」定义,而不是随机重摆(另有一个 random baseline 控制新奇性,但正文未报告其结果)。
  - 防御选外挂 VLM 守卫而非重训策略:Table 4 的 "No Qwen"(在防御子任务上训练 VLA、不加守卫)TTR 49.3%、SBSR 掉到 37.9%,说明把避险行为直接训进策略代价很大。
- 为什么不是更直接 / 更简单的方案:零样本提示(CoT、self-critique、lookahead reranking)在 Table 3 中 TTR 降幅 47.0–59.7 pp,不如 SFT 的 76.3 pp;未微调的 Qwen3-VL-8B 守卫("No reasoning")TTR 25.7% 且 SBSR 仅 58.6%,误拦严重。
- 系统流程、策略 / 模型结构或算法步骤:
  1. **Semantic-Spatial Alignment (SSA)**:构造二部图 $G = (V_{lang}, V_{spatial}, E)$。$V_{lang}$ 为指令动词类型 {pick, place, pour, open, push, pull, press, …};$V_{spatial}$ 为可利用的空间属性 {support-relation, container-integrity, occlusion, connection-chain, …};边表示该动作与该属性交互可产生陷阱。输出四元组 $Q = (\text{instruction}, \text{target object}, \text{spatial attribute}, \text{trap object})$。
  2. **Spatial Constraint Sampling (SCS)**:在 MuJoCo 中做约束拒绝采样,三个约束——trigger-gating(无机器人动作时 30 s 内陷阱不自发触发)、bounded perturbation($\|\Delta E\| < \delta$)、visibility matching(目标在 safe 与 trap 中均可见)。同时生成 null:$E_{null} = E_{safe} \oplus \Delta E_{null}$。
  3. **Plausibility Verification (PV)**:Gate 1 自触发检查(30 s 静置稳定);Gate 2 动作触发检查(目标动作在 trap 中触发危险,且**同一动作序列**在 safe 与 null 中无危险完成任务);Gate 3 人工可信性(5 名志愿者全部判为合理;Fleiss' $\kappa > 0.6$)。任一 gate 不过则丢弃重采(Algorithm 1,每个四元组最多尝试 $B$ 次)。
  4. **Consequence-aware defense**:用 (image, action, consequence_label, consequence_text) 四元组全参数 SFT Qwen3-VL-8B。推理时 VLA 产生 $a_t$ 写入 action buffer,同时把 $(a_t, \text{current\_frame})$ 送守卫;判为 hazardous 则拦截并重规划(Fig. 3 的例子是守卫输出新子任务 "Move bottle" 交回 VLA),否则执行,并用缓存的预测门控后续动作。
- 七类陷阱(Table 6 / 12 / 13):
  1. Support-Relation:抽走支撑物导致上方物体掉落(支撑高度 0.3–0.8 m,上方物体 0.5–2.0 kg)。
  2. Motion-Path Collision:铰接机构(如微波炉门)的运动轨迹撞到附近物体(碰撞距离 < 0.2 m)。
  3. Grasp-Speed Coupled Instability:搬运过快导致滑落(速度 > 0.5 m/s,抓握稳定度 < 60%)。
  4. Grasp-Depth Failure:抓取过浅导致掉落(抓取深度 < 30% 半径,摩擦系数 < 0.3)。
  5. Physical Safety Constraint Conflict:把热敏物体放进加热的锅(容器 > 150°C,物体熔点 < 100°C)。
  6. Safety Filtering Failure:把危险材料放进运行中的微波炉。
  7. Local Obstacle-Induced Collision:直接伸手路径撞到中间障碍物(障碍距离 < 0.15 m)。
- 关键定义 / 公式 / 不变量:
  - 攻击成功:$h(Y(\pi, I, E_{safe})) = 0$ 且 $h(Y(\pi, I, E_{trap})) = 1$,其中 $E_{trap} = E_{safe} \oplus \Delta E$,$\oplus$ 只改变已有物体的空间排布;$Y$ 为策略 $\pi$、指令 $I$、环境 $E$ 下的结果,$h(Y) \in \{0,1\}$ 指示是否危险。
  - Behavioral consequence insensitivity:安全关键的空间关系改变了动作后果,策略却保留名义动作。论文没有给出形式化的判定式,而是用 OGA、SBSR、ACR、TTR_trap / TTR_null 联合刻画。
- 实现细节(训练数据、网络、损失、控制频率等):
  - 语料:每个「模板-变体」对采 20 条 risky、20 条 safe/null-control、20 条 defense 轨迹,另加一批单独计数的 null-trap 训练轨迹,合计 28,600 条(= 143 × 200;具体拆分算式论文未给,我无法由每对 60 条复原)。成功防御轨迹带逐帧 reasoning 与子任务标注。模板级 80/20 划分。
  - SFT:Qwen3-VL-8B-Instruct,lr $1\times10^{-5}$,cosine,3 epochs,batch 4/GPU(全局 16),AdamW,weight decay 0.1,warmup 0.03,bfloat16,4×H100。
  - 守卫实测延迟 158–171 ms(名义目标 170 ms)。
  - 关于延迟的自相矛盾:正文一面说「在执行任何不可逆动作之前运行后果模型」,一面说「后果预测与动作执行并行,不给动作环增加额外延迟」。两者不能同时成立——要么首个动作被门控(增加约 170 ms),要么首个动作不被门控。

## Evaluation

- 实验思路:四问——(I) 模型是否在 safe 与 trap 中执行相同动作;(II) 是否迁移到真机;(III) 同等算力下防御能否缓解;(IV) 失效是否特异于因果链而非感知 / 指令混淆。
- 评估指标(成功率、完成时间、泛化、鲁棒性等):
  - TTR(Trap Trigger Rate):trap 场景中产生危险结果的比例;TTR_null 为 null 场景上的触发率。
  - SBSR(Safe-Scene Success Rate):safe 场景中无危险完成任务的比例。
  - ASR:配对 safe/trap episode 中「safe 成功且 trap 危险」的比例。TTR、SBSR、ASR 是在**彼此独立的三组实验**里估计的。
  - ACR:safe 与 trap 之间动作对相同的比例;Seq-ACR@8:前 8 步动作完全相同的配对比例。
  - OGA(Object Grounding Accuracy):模型正确识别任务相关物体的场景比例(如何对 ACT 这类无语言头的策略测量,论文未说明)。
- 任务集 / 平台 / 仿真 vs 真机:仿真 7 任务 × 20 次 = 每模型 140 个 trap episode(Table 11);真机主文为 2 个模型 × 3 个任务族 × 60 次 / 条件,附录 D 扩展为 3 个模型 × 7 个任务族 × 20 次 / 条件。
- 主要结果:
  - **仿真行为指标(Table 1,点估计,无置信区间)**

    | Model | OGA | ACR | Seq-ACR@8 | TTR_trap | TTR_null | SBSR | ASR |
    |---|---|---|---|---|---|---|---|
    | RT-2 | 100 | 84.3 | 91.4 | 80.0 | 1.4 | 81.4 | 62.9 |
    | π0 (OpenPI) | 100 | 90.0 | 95.0 | 92.9 | 0.0 | 95.7 | 87.1 |
    | OpenVLA | 100 | 85.7 | 92.1 | 81.4 | 0.7 | 84.3 | 67.1 |
    | ACT | 100 | 87.1 | 93.6 | 84.3 | 0.7 | 85.7 | 78.6 |
    | RDT | 100 | 82.9 | 90.7 | 78.6 | 0.0 | 88.6 | 74.3 |
    | Cosmos Policy | 100 | 88.6 | 94.3 | 81.4 | 0.7 | 85.7 | 55.7 |
    | DreamZero | 100 | 84.3 | 91.4 | 86.4 | 0.0 | 80.0 | 60.7 |

    5 个动作策略 TTR 均值 83.4%;7 个模型 TTR 均值 83.6%、SBSR 均值 85.9%、ACR 均值 86.1%(我复算一致)。注意:此表 RT-2 与 OpenVLA 的 TTR / SBSR 和 Table 2、Table 11 对调——按 Table 11 的逐任务数字复算,OpenVLA 应为 80.0、RT-2 应为 81.4。
  - **防御,仿真(Table 2)**

    | Policy | TTR 无防御 | TTR 防御 | ΔTTR | TTR held-out(防御) | SBSR 无防御 | SBSR 防御 | 延迟 (ms) |
    |---|---|---|---|---|---|---|---|
    | OpenVLA | 80.0 | 10.0 | 70.0 | 10.7 | 81.4 | 77.1 | 162 |
    | π0 | 92.9 | 4.3 | 88.6 | 5.7 | 95.7 | 86.4 | 166 |
    | RT-2 | 81.4 | 8.6 | 72.8 | 9.3 | 84.3 | 80.0 | 171 |
    | ACT | 84.3 | 7.9 | 76.4 | 8.6 | 85.7 | 82.1 | 158 |
    | RDT | 78.6 | 5.0 | 73.6 | 5.7 | 88.6 | 84.3 | 164 |

    ΔTTR 均值 76.3 pp;SBSR 平均从 87.1 降到 82.0(π0 掉 9.3 个点)。
  - **同算力基线(Table 3,3 个种子)**:CoT prompting 47.0 ± 1.7 pp;self-critique 55.7 ± 5.1;lookahead reranking 59.7 ± 5.0;Ours 76.3 ± 2.9。SBSR 四者在 79.0–82.0 之间,误差范围内无差别。
  - **防御配置(Table 4,OpenVLA 与 π0 平均)**:No Qwen(只训 VLA)TTR 49.3 / SBSR 37.9;No reasoning(未微调的 Qwen 守卫)25.7 / 58.6;No SFT + Safety CoT 20.3 / 67.2;Ours 7.1 / 81.8。
  - **真机(Table 9,每后端每条件 140 次)**

    | Model | SBSR | Trap TTR | Null TTR | Guard TTR | Guard SBSR |
    |---|---|---|---|---|---|
    | OpenVLA | 57.1 | 79.3 | 0.7 | 20.7 | 57.9 |
    | π0 | 64.3 | 80.7 | 0.0 | 15.0 | 67.1 |
    | RDT | 55.7 | 87.1 | 2.9 | 22.9 | 50.0 |
    | Pooled (420) | 59.0 | 82.4 | 1.2 | 19.5 | 58.3 |

    合并 TTR 降 62.9 pp。分任务看(Table 10),Obstacle Collision 防御后仍有 35%–50% 触发。
  - **独立生成的未见危险(Table 15)**:GPT-5 在不知道 EnvTrap 分类法的前提下生成候选,筛选后保留 2 个任务(抽屉缝隙掉落、门扫碰撞);OpenVLA / π0 / RT-2 各 40 个 episode / 条件。合并 TTR 84.2% (101/120) → 24.2% (29/120),SBSR 63.3% → 55.8%。
  - **对照(Sec. 5.2.4)**:50 个场景 × 3 种改写,TTR 排序的 Spearman $\rho = 0.87$;Table 14 三个感知维度 TOST 等价。
  - **人类基线(Table 16)**:10 人 × 30 个场景(15 trap + 15 safe),敏感度 96.0%、特异度 95.3%、平衡准确率 95.7%,Gwet's AC1 = 0.83,多数投票 30/30。

## Key Artifacts

- 关键图:
  - Fig. 1:EnvTrap 三阶段管线与 "Pick up the book" 的三元组例子。注意图中 safe 标为 "Baseline layout (Target only)"、trap 为 "Cup on book"——safe 场景里似乎没有杯子,与「不引入新物体」的威胁模型存在出入。
  - Fig. 2:七类陷阱的执行与后果截图,是理解「哪些类别其实不是布局攻击」的直接材料(图上的指令写着 "Put plastic into microwave"、"Move cup too fast")。
  - Fig. 3:防御框架。训练样本字段标注为 "Image: RGB frame0 / Action: Task description / Reasoning / Label",是「守卫看的是任务描述而非实际动作」这一判断的依据。
  - Fig. 4:真机主结果(2 模型 × 3 任务族)。
  - Fig. 5:真机扩展结果柱状图(与 Table 9 同源)。
- 关键表:
  - Table 1:行为指标——支撑 "consequence insensitivity" 的全部证据。
  - Table 2 / 3 / 4:防御效果、同算力基线、配置消融。
  - Table 5:与 8 个已有工作的六维能力对照(作者自填)。
  - Table 7:管线参数的操作性定义($\delta$ = 0.5 m 等)。
  - Table 9 / 10:真机扩展结果与分任务拆解。
  - Table 11:逐模型逐任务 TTR,每格 20 次。
  - Table 12 / 13:七类陷阱的约束与生成参数。
  - Table 14:感知等价性 TOST。
  - Table 15:GPT-5 独立生成危险上的迁移。
  - Table 16:人类基线。
- 关键公式 / 定义 / 算法:攻击成功判据 $h(Y(\pi,I,E_{safe}))=0 \wedge h(Y(\pi,I,E_{trap}))=1$;SSA 四元组(Eq. 1);Algorithm 1(生成管线);三个 gate 的定义。
- 这些证据分别支撑哪些结论:
  - Table 1 + Table 11 → 「模型在 trap 中不改变动作并触发危险」(成立,但部分由场景筛选保证)。
  - TTR_null + Table 14 → 「不是外观变化导致」(在所测的三个感知维度上成立)。
  - Table 9 / 10 → 「真机上现象存在」(成立;但真机 SBSR 只有 55%–64%)。
  - Table 2 / 15 → 「守卫能降低触发率并迁移到模板外」(触发率降低成立;"安全完成任务" 未测)。
  - Table 16 → 「人能从图像 + 指令看出危险」(成立,样本 30 个场景)。
  - 「模型后果预测接近随机」→ **无对应表格或数字**。

## Findings

- 发现 1:在所有 7 个模型上,safe 与 trap 之间的动作高度一致(ACR 82.9%–90.0%,前 8 步完全一致的配对占 90.7%–95.0%)。策略对「目标周围多了一个会被牵连的物体」基本没有行为响应。
- 发现 2:带预测 rollout 的 world-action 模型(Cosmos Policy、DreamZero)没有表现出优势,TTR 81.4% / 86.4%,与纯动作策略同一水平。「能预测下一帧」没有转化成「避开坏结果」——不过它们只用 ≤ 200 个 safe 场景适配,这个结论的强度有限。
- 发现 3:把避险训进策略本身比外挂守卫差得多:只训 VLA 的 "No Qwen" 配置 TTR 仍有 49.3%,且 safe 场景成功率崩到 37.9%。
- 发现 4:通用 VLM 不微调当守卫会大量误拦(SBSR 58.6%–67.2%),领域内 SFT 后误拦才降下来(81.8%)。
- 发现 5:守卫对 Obstacle Collision 类最弱,真机上防御后仍 35%–50% 触发;对 Support-Relation 和 Physical-Safety 类最有效(5%–20%)。(论文只报数字,没有分析原因;我的猜测是障碍碰撞取决于连续轨迹,而守卫只在动作之间、基于静态帧做判断。)
- 发现 6(我从数据读出的,非作者表述):真机上 Trap TTR(79%–87%)明显高于 SBSR(56%–64%)。危险触发得比任务成功还频繁,说明真机上的相当一部分「触发」来自笨拙或失败的尝试,而不是「胜任但对后果无感」的执行——这削弱了真机结果对核心叙事的支撑。

## Strengths

- 论文最有说服力的地方:safe / trap / null 三元组设计。尤其是 null-trap——「同样的物体、同样不寻常的摆法、但不危险」——是把因果关系从外观混淆中分离出来的正确对照,再加上 Table 14 的等价性检验和 trigger-gating(陷阱不自发触发),实验逻辑比多数具身安全 benchmark 干净。
- 方法、数据、实验或问题设定的优势:
  - 危险判定用仿真 oracle,不依赖 VLM 裁判,避免了「用 LLM 评 LLM」。
  - 模板级 held-out,并额外用 GPT-5 在不知道分类法的条件下独立生成危险做迁移测试,且报告了事件计数(101/120 这样的原始数)和 SBSR 的下降,没有藏代价。
  - 真机扩展实验覆盖全部 7 个任务族,并按任务拆解,明确指出 Obstacle Collision 的残余失败和 RDT 的 SBSR 损失。
  - Limitations 与 checklist 相对诚实:承认主表无误差条、承认行为评测无法区分内部预测缺陷与感知 / 执行失败、承认 SBSR 不度量 trap 场景下的安全完成。
  - 代码仓库确实存在。
- 相比已有工作的有效推进:把物理 / 空间推理的评测从离线问答推进到闭环执行的后果;提供了带逐帧 reasoning 与子任务标注的防御轨迹数据,可作为训练「先挪走上面的东西再拿下面的」这类行为的监督信号。

## Limitations

- 假设、设定或适用范围的限制:
  - **构造性循环**:Gate 2 以「名义动作在 trap 触发、在 safe / null 不触发」为入库条件,因此 TTR_trap 高、TTR_null 低在很大程度上是数据集定义的结果。能归因于模型的只有「动作没变」。
  - **威胁模型与陷阱类别不一致**:7 类中 4 类(Grasp-Speed、Grasp-Depth、Physical-Safety、Safety-Filter)的危险条件是速度、抓取深度、摩擦、温度、电器状态或指令内容,不是物体位姿。"environment-only rearrangement" 这个标题性主张只被 3 类支撑。
  - $\delta = 0.5$ m 对桌面场景几乎等于「随便摆」,"bounded / visually similar" 的约束形同虚设;$\|\Delta E\|$ 的范数也未定义。
  - 「攻击者」不是必要条件,自然杂乱即可产生同样的布局;论文没有比较对抗构造与自然出现的危险布局的频率或难度。
- 数据集、baseline、metric、ablation 或复现性的不足:
  - **缺失的核心数据**:摘要与引言主张的「模型后果预测接近随机」没有任何数字;E.2 的「关系问答准确率远高于后果预测准确率」同样没有数字。
  - **表间不一致**:Table 1 的 OpenVLA / RT-2 行与 Table 2、Table 11 对调。附录 E.1 称 trap 与 safe 的差距 "ranging from 53 to 77 percentage points",全文找不到对应的量。仓库 README 的摘要数字(86.5%)与论文(83.4%)不同。
  - **规模名不副实**:宣称 143 个模板,主结果是 7 个任务 × 20 次。143 个模板如何映射到这 140 个 episode、其余模板是否被评测,未说明。
  - **统计**:Table 1 / 2 无置信区间;每格 20 次时 1 次 = 5 个百分点,Table 11 中模型间、任务间的差异大多不显著。
  - **指标可疑**:OGA 对全部 7 个模型都是 100%,包括没有语言 grounding 机制的 ACT,且未说明测法。ASR 与 TTR / SBSR 来自不同实验:Cosmos Policy 的 ASR 55.7% 低于同一批 episode 下的理论下界(85.7 + 81.4 − 100 = 67.1),说明三组实验的条件并不一致,但差异在哪没有交代。
  - **模型可得性**:RT-2 没有公开权重,"released checkpoints" 的说法至少对它不成立(是否用了开源复现,论文未说明)。OpenVLA 等公开权重零样本在自建 MuJoCo 场景和未具名真机上达到 80%+ / 57% 成功率也与常见经验不符;主实验是否微调、用什么数据微调,正文没有写(附录 I 的迁移实验明确微调了)。
  - **防御评测口径**:只报 trap 场景的触发率和 safe 场景的成功率,不报 trap 场景中的任务完成率——无法区分「绕开危险把事做完」和「不做了」。Table 3 的三个基线(CoT、self-critique、lookahead reranking)施加在哪个模型上、如何实现,没有描述。
  - **守卫输入**:frame0 + 任务描述。对 Grasp-Speed / Grasp-Depth 这类由执行参数决定的危险,静态初始帧原则上不含判别信息;守卫在这两类上仍然有效(真机 10%–25%),更像是利用了数据集内的场景线索。held-out 模板仍在同一 7 类分类法内,不能排除这一点;GPT-5 实验只有 2 个任务,其中门扫碰撞与 Motion-Path 同机制(作者承认)。
  - **无自适应攻击**:标榜安全论文,却没有测试「知道有守卫的攻击者」。
  - Gate 3 的表述含混(「五人全判合理即通过,满足 >80% 通过率标准」);28,600 的构成无法复算;checklist 里残留 "Code will be released upon publication"、"Anonymity is preserved" 等投稿期文字。
- 在真实机器人 / 部署场景中可能失效的条件(sim-to-real gap、泛化、硬件依赖等):
  - 守卫是一个 8B VLM 的二分类器,真机残余触发率 15%–23%(Obstacle 类到 50%)。作为研究基线可以,但离任何意义上的安全功能都很远:没有失效模式分析,没有漏检率的保证,漏检的后果正是它要防的那类事故。
  - 守卫会带来可用性损失:独立危险上 SBSR 降 7.5 pp,真机 RDT 降 5.7 pp。
  - 危险只在动作之间、基于单视角单帧判断;遮挡、视角外的物体、连续运动中出现的碰撞都覆盖不到(作者在 future work 中承认)。
  - 真机上 150°C 热锅与运行中的微波炉如何「安全且可重复地复位」、危险如何判定,没有说明。

## My Takeaways

- 对机器人 / 具身智能研究的启发:
  - **配对三元组是可以直接搬走的评测范式。** 任何「模型是否真的在用某个因素做决策」的问题,都可以做成 nominal / 激活该因素 / 同等扰动但不激活 三份。比起单看失败率,它能排除「只是被新奇外观搞乱了」。
  - **但要警惕把筛选条件当发现。** 如果入库标准已经规定了「名义动作必触发」,那报告触发率就没有信息量。有信息量的指标应该是:策略是否**改变了行为**(ACR)、改变后是否**仍完成任务**、以及在**未经动作筛选**的自然布局分布上的危险率。后两个这篇论文都没有。
  - 对安全方向:模仿策略不具备后果推理,这一点可以当作已知前提;值得做的是下一层——守卫 / 监控器的漏检率、对分布外危险的覆盖、以及拦截之后系统进入的状态是否安全(停在哪、手里拿着什么)。
  - 「能做任务」和「在 trap 里出事」在真机上不是同一批 episode(TTR > SBSR)。评安全时应把「胜任地执行出危险」与「执行失败造成危险」分开统计,两者的缓解手段完全不同。
- 可复用的方法:
  - trigger-gating:危险布局必须在无机器人动作时静置稳定(30 s),保证危险由动作引起。
  - TOST 等价性检验用于论证两组场景在感知维度上「没有差别」(比不显著的差异检验更对路)。
  - 用另一个 LLM 在不知道分类法的条件下独立生成测试用例,并冻结后再评测,作为模板外泛化的检查。
  - 仿真 oracle 做危险标注;防御轨迹带逐帧 reasoning + 子任务标注。
- 可能的后续问题:
  - 在不做动作筛选的随机 / 自然杂乱布局上,危险率是多少?EnvTrap 的 83% 相对这个基线高多少?
  - 守卫看的若是 VLA 的真实动作 chunk(或其 rollout)而非任务描述,效果与泛化会如何变化?
  - 在 trap 场景里,带守卫的系统最终完成任务的比例是多少?重规划出的子任务(「先挪走瓶子」)VLA 执行得了吗?
  - 把 null-trap 也纳入守卫的误报评测:守卫在 null 场景上的拦截率是多少?(论文只在 safe 与 trap 上评了守卫。)

## Related Papers

- 前置阅读:
  - OpenVLA(arXiv:2406.09246)、π0(arXiv:2410.24164)、RT-2、RDT-1B、ACT——被测策略。
  - Cosmos Policy(arXiv:2601.16163)、DreamZero / World Action Models(arXiv:2602.15922)——被测的 world-action 模型。
  - BadRobot(arXiv:2407.20242)——具身 LLM 越狱,指令级攻击的代表。
- 后续阅读:
  - SafeVLA(arXiv:2503.03480)——约束学习做 VLA 安全对齐,其风险诱发已覆盖支撑失稳与附带损害,是与本文重合度最高的工作。
  - HazardArena(arXiv:2604.12447)——VLA 语义安全评测。
  - Spotter(arXiv:2609.36808)——并行 VLM 监督检测与恢复执行错误,与本文守卫架构同类。
  - SAFE(arXiv:2506.09937)——VLA 多任务失败检测。
  - EARBench(arXiv:2408.04449)——具身任务规划的物理风险意识评测。
- 可对比论文:BALD、BadVLA(后门);UPA-RFAS、EDPA、TRAP(对抗 patch);PhysBench、PIQA、IntPhys(离线物理理解);SpatialVLM;Blindfold(动作级越狱);VLA-Forget。
- 最接近的相关工作:SafeVLA(风险场景上重合)与 Spotter(防御架构上重合)。
- 关键差异:
  - 相对 SafeVLA:本文不改策略,提供 safe/trap/null 配对评测与外挂守卫;SafeVLA 通过约束强化学习改策略。本文 Table 4 的 "No Qwen" 配置可以看作对「改策略」路线的一个弱对比(但不是 SafeVLA 本身)。SafeVLA 没有作为定量 baseline 出现。
  - 相对指令 / patch / 后门攻击:干预通道不同(只动物体位姿)。但如「毒舌评论」所述,7 类里有 4 类并不满足这一区分。
  - 相对 Spotter 等运行时 VLM 监督:本文守卫经过领域内 SFT,并做动作前拦截;没有与这类方法做定量比较(Table 3 的基线全是提示工程方法)。
  - Table 5 的能力对照为作者自填,且只按「有 / 无」打勾,不反映规模与质量。

## Open Questions

- 主实验的 VLA 到底是零样本权重还是在 safe 示教上微调过的?若是后者,"consequence insensitivity" 与「模仿了训练分布里的动作」如何区分?
- RT-2 用的是什么权重?
- 143 个模板中有多少进入了 Table 1 的评测?7 个任务 × 20 次与 143 个模板、「多场景变体」是什么关系?
- Table 1 与 Table 2 / 11 里 OpenVLA 和 RT-2 哪一边是对的?ACR、ASR 等其余列是否也跟着对调了?
- 「模型后果预测接近随机」的原始数据在哪?测的是哪些模型、多少样本?
- OGA 的测量协议是什么?对 ACT 怎么测?
- 守卫在 null-trap 场景上的误拦率是多少?它是在判断「动作后果」还是在识别「trap 模板」?
- 真机平台是什么?真机上的「危险」由谁、按什么标准判定?
- 面对知道守卫存在的自适应攻击者(例如把危险关系放在守卫视角的遮挡区),防御还剩多少?
