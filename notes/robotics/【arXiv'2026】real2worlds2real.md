# 【arXiv'2026】Real2Worlds2Real: Scaling Self-Improving Agentic Real2Sim2Real for Robot Manipulation

## Metadata

- Title: Real2Worlds2Real: Scaling Self-Improving Agentic Real2Sim2Real for Robot Manipulation
- Authors: Jinzhong Gu\*, Jiakai Chen\*, Xinyi Cao\*, Yan Shen\*, Hangke Sui\*, Shutian Zheng, Xiang Xiao†, Haoran Lu, Fan Xu, Lu Shi, Daochen Shi, Ruihua Zhang, Wei Zhan, Masayoshi Tomizuka, Ruihai Wu(UC Berkeley / NVIDIA / UIUC / CMU;\* 共同一作,† NVIDIA 侧 lead)
- Venue / Year: arXiv preprint, 2026(arXiv:2611.31098v2,2026-11-26;正式发表 venue 未知,TBD)
- Note Name: 【arXiv'2026】real2worlds2real
- Paper: https://arxiv.org/abs/2611.31098 (本地阅读副本:`~/Safeworld/papers/2611.31098v2.pdf`,正文 9 页 + 参考文献 + 附录共 18 页,全文已读)
- Code: Unknown(论文只给了项目页 https://real2worlds2real.github.io ,正文未声明开源代码 / harness / skill 库)
- Dataset / Artifact: 无自建公开数据集。评测用到 Fruits(SimFoundry)、HOPE-Video、ARKitScenes(世界质量);EV-RealPhys、GAUGE、IRIS(物理标定);LIBERO-Pro Long(技能库);LeHome(叠衣服)
- Scope / Subfield: 仿真到现实 (Sim2Real) / Agentic Real2Sim2Real 世界构建
- Tags: Sim2Real, Real2Sim, Digital Twin, Digital Cousin, Agentic, Skill Library, Gaussian Splatting, Manipulation, Dexterous, Imitation Learning, Reinforcement Learning, Physics Calibration
- Status: DONE

## TL;DR

论文把「一个通用 coding agent(GPT-6 Astra)+ 工具编排 harness + 三层 skill 文档」同时用在 Real2Sim2Real 的两端:前端从 RGB 图像 / 视频重建 digital twin、扩成 digital cousins、并用真实视频回放标定物理参数;后端由 agent 自己选 code-as-policy、RL、MPC、IL、DAgger、RL decorator 来开发策略,两端的成功经验都蒸馏成可复用的 skill。真机(Dexmate + Sharpa 灵巧手,每任务 30 次)上,在其重建的 twin 里做 RL-decorator 精修,5 个精密任务拿到 70%–100%,不低于同数据预算的真机精修;仿真里 Stack Cups 的 unseen 成功率随训练世界数从 10 涨到 1000 由 17% 升到 71%;skill 库让一次世界构建的 token 从 28.1M 降到 13.9M,LIBERO-Pro Long 成功率从 52.9% 升到 82.2%。对当前研究线的价值在于:它是目前把「开放式 agent 编排 + 真实观测回放标定 + 跨场景 skill 复用」拼得最全的一个系统,并给出了一组可以对标的数字。

## 毒舌评论

- **"faithful digital twin" 是标题党,Table 2 自己就拆了台。** 自家最好成绩:Visible-surface F-score@1cm = 0.108,Position quality = 0.062,Depth quality = 0.063,Surface occupancy IoU = 0.16。赢是赢了(PolaRiS 是 0.037 / 0.033 / 0.033 / 0.07),但这是「在一群不及格里考了最高分」,不是「忠实复现」。视觉指标还是 reference-view(附录 D.1 自己承认参考视角可能就在重建输入里),连 novel view 都不是。而同一篇论文里 peg insertion 真机 100%——这两件事只能说明真机任务的世界和 benchmark 上的世界根本不是同一个输入条件下建出来的(方法部分那句 "calibrated multiview / known-size references when available" 大概率在真机实验里全用上了),论文没有交代。
- **真机结论和论文三大卖点几乎全部脱钩。** Table 1(a) 明确写 "construct only digital twins"——cousins 没上真机;scaling law(Fig. 4)全在仿真里的一个 Stack Cups 任务上,所谓 unseen 场景也是同一个生成器吐出来的两个 held-out cousin;物理标定只在滑块 / 单摆 / 弹跳这类教科书视频上验证,没有一个实验说明标定过的摩擦让哪个真机任务多成功了一次;self-improvement 的大头证据(LIBERO-Pro)连 Real2Sim 都不沾边。真机部分真正证明的只是:「60 条真机示教训的 ACT + 在我们的 twin 里训残差 RL」比在别人的 twin 里训好。这是个不错的结果,但不是摘要讲的那个故事。
- **"自我进化" = 把成功经验写成 markdown 存进 coding client 的 skill 目录。** 论文原话是 personal skills "can be saved and loaded through the coding client's native capabilities"。世界构建端的证据是**一个** held-out 任务(切柠檬)、每档跑**一次**、没有方差,而且加进去的 skill 一路从「水果处理」加到「完整的交互式切割 skill」——最后一档基本等于把答案递给它,token 减半一点都不意外。更扎心的是绝对值:省完之后建一个场景还要 1390 万 token。标题里的 "Scaling" 是有账单的,论文一个字没提钱和时间。
- **整个系统的发动机是一个闭源模型。** 没有换模型的消融,没有开源 harness / skill 的承诺。Table 2 里 "w/o agent" 掉到 PSNR 12.3、stability 0.10,恰好说明功劳主要是 Astra 的,不是 harness 的——那这篇论文能被别人复现的部分还剩多少,不确定,但肯定不多。

## Research Question

- 研究对象:面向机器人操纵的 Real2Sim2Real 全流程——从少量真实视觉观测构建可交互仿真世界,并在其中开发可迁移回真机的策略。
- 小领域范围:Agentic Real2Sim(LLM/VLM agent 驱动的场景重建与物理建模)+ digital cousin 生成 + agent 编排的策略开发。
- 具体问题:(1) 固定 pipeline 的 Real2Sim 无法回头修正上游错误(尺度、支撑几何、关节结构),怎么让构建过程按反馈自适应?(2) 物理参数靠默认值或 VLM 先验,怎么用真实观测约束?(3) 策略开发流程因任务而异,怎么不写死?(4) 上述经验能不能跨场景 / 跨任务累积?
- 为什么重要:真机数据采集(遥操、复位、布景)是 VLA / WAM 类基础模型的瓶颈;Real2Sim2Real 若能在「世界多样性」和「交互数据量」两个轴上廉价扩展,就是一条替代路线。
- 论文边界:只做桌面 / 实验室尺度的操纵;真机只有一个平台(Dexmate + Sharpa 灵巧手 + Orbbec RGB-D);cousins 与 scaling 结论仅在仿真中验证;物理标定只验证了刚体的摩擦 / 恢复系数 / 摆长,未验证可变形体的标定。

## Motivation and Basic Idea

- Motivation:作者的表层动机是「真机数据贵」。更根本的痛点是:现有 Real2Sim 系统是**固定 stage graph**,每个阶段只在指定位置问一次 VLM;一旦上游(尺度、物体几何、支撑面)错了,下游的几何检查或 settling test 只能发现失败,不能回去改原因。同理,策略开发也是每个任务手工挑一条固定流水线。于是「场景多一个种类,人就得多介入一次」,scale 不起来。
- Basic idea:把 pipeline 换成「一个通用 coding agent + 共享工作区 + 工具集 + 验收标准」。harness 不规定工具调用顺序,只规定**要满足什么证据**(渲染对比、仿真任务检查、真实运动回放);agent 自己选工具、自己回头改;通过验收的做法写成 skill,下次直接读。
- 这个 idea 如何回应 motivation:固定流程的问题是「不能回溯 + 不能迁移经验」。开放式编排解决回溯(agent 可以重做任何上游决定),skill 蒸馏解决迁移(经验以自然语言程序的形式跨场景存在)。
- 作者给出的证据:Table 2 的两个消融(去掉 agent 改固定 pipeline;去掉自适应 refinement)在全部 11 个指标上都显著变差;Fig. 5(a) skill 越多 token 越少;Table S2 的能力对照表显示它是唯一同时打勾 Twin / Cousins / Rig./Art./Def. / Calibrated / Open-ended / G V S R 反馈 / Self-improvement / Human-free 的方法。
- 我的判断:motivation 是真的,idea 也顺。但这个 idea 的新颖度主要在**集成与规模**,而不是机制——「agent + skill 库」来自 Voyager / Eureka 一系,「agentic Real2Sim + stage critic」已有 Agentic Real2Sim [5]、ARSTAG [30]。本文的真实增量是三点:(a) 从 staged agents 放开到 open-ended 编排;(b) 加了「对真实观测回放」这一类反馈(R);(c) skill 跨场景持久化。其中只有 (a) 被 Table 2 的消融直接检验过;(b) 只在独立的物理 benchmark 上验证;(c) 的世界构建端证据是 n=1。另外,Table S2 是作者自己填的对照表("Entries follow the original papers and our reproductions"),对竞品的 △ / ✗ 需要打折看。

## Background

- 背景:基于 mesh / 3DGS 的重建式 digital twin(RialTo、RE3Sim、GSWorld、PolaRiS、SplatSim)能给出照片级场景,但常依赖 marker / 标定板做度量对齐,或需要人工分割、关节标注、装配,物理参数用默认值或手调。PhysTwin 一类用标定的多视角 RGB-D 做可变形体系统辨识,但只管单个物体。digital cousin 方法(ACDC、WorldComposer、SimFoundry)通过检索 / 生成资产扩多样性。
- 问题:上述方法大多是固定 pipeline,只有几何检查或 settling 检查,无法回溯修正上游的尺度 / 支撑几何错误;物理参数基本不来自真实观测。已有的 agentic 方法(Agentic Real2Sim、ARSTAG)仍保留固定 stage graph 和固定工具集,且不从真实观测辨识刚体物理。
- Gap:缺一个**不写死流程**、能用「视觉 + 仿真执行 + 真实回放」三类证据闭环修正、并且能把经验跨场景复用的 Real2Sim2Real 系统;同时缺少「世界多样性 vs. 交互数据量」各自如何影响策略泛化的受控研究。

## Assumptions / Setup (Optional)

- 观测空间 / 动作空间:世界构建的输入是 RGB 图像或视频 + 语言任务描述;「有条件时」可额外使用物体 mask、深度估计、标定的多视角观测(做轮廓拟合)、已知尺寸参照物(定度量尺度)。策略端:code-as-policy 与 RL 用仿真特权状态;视觉运动策略为 ACT / Diffusion Policy(RGB)和 DP3(点云,Fold Cloth)。
- 机器人平台、传感器、执行器:Dexmate 机器人 + Sharpa 灵巧手 + Orbbec RGB-D 相机。仿真为 PhysX(刚体 / 铰接)与 Newton(可变形体),渲染用 Omniverse RTX,支持 mesh + Gaussian-splat 背景的混合渲染。
- 物体集合、场景、任务范围:真机 8 个任务(Peg / Cup / Gear / Wipe / Cap / Lift / PickPlace / Nut);仿真 Stack Cups 与 Fold Cloth(LeHome,4 类衣物,40 件 seen + 8 件 unseen)。
- 仿真 / 真机假设,标定、重置、人工干预:
  - Table 1 两组真机实验都**提供 60 条真机遥操示教**,先训 ACT 作为共同初始化。所以真机结果不是「零真机数据」的 sim2real,而是「真机 IL + 仿真残差精修」。
  - Table 1(a) 所有 Real2Sim 方法(含本文)**只建 digital twin**,不用 cousins。
  - 论文声称 "without scene-specific human intervention",但真机实验用了哪些额外几何线索(多视角标定?尺寸参照?)正文未说明。
  - 物理标定需要「真实交互录像」,且 agent 要能判断哪些参数可被该运动约束。
- 不覆盖的情况:移动操纵 / 大场景;流体、颗粒;可变形体参数的真实标定验证;cousins 的真机迁移验证;跨本体。

## Method

- 核心思路:一个 **tool-orchestration harness** 给通用 coding agent 提供(1)共享工作区(持续演化的场景 + 历史操作结果),(2)按需调用的工具(SAM3、COLMAP、VGGT、Blender、3DGS、PhysX、Newton 等),(3)三层 skill 文档,(4)基于证据的验收检查。agent 负责决定「下一步做什么、要不要回头改」。同一套机制复用到策略开发。
- 核心思路是怎么想到的(推断):固定 pipeline 失败的案例几乎都是「下游发现问题、但问题出在上游」。通用 coding agent 已经能在长程任务里自己读写文件、跑工具、看结果——那就把 Real2Sim 当成一个「带验收标准的软件工程任务」交给它。skill 机制则直接来自 coding client 的原生能力(论文原文:personal skills "can be saved and loaded through the coding client's native capabilities")。
- 从 motivation 到 method 的逻辑链:固定流程不能回溯 → 去掉固定顺序,只保留约束与验收 → 需要足够强的反馈信号 → 三类证据:渲染 vs. 真实图像(V)、任务相关的仿真交互检查(S)、仿真 rollout vs. 真实运动(R),加上几何 / 规则检查(G) → 每次都从头试错太贵 → 把通过验收的修正过程蒸馏成 skill。
- 关键设计取舍:
  - **Skill 分三层**:L1 Core Principles(任务优先、区分「观测到的」与「推断的」属性、对照证据验证);L2 Task Workflows(twin 重建 / cousin 生成等阶段的高层步骤、约束、验收要求);L3 Specialized Skills(几何重建、铰接建模、物理仿真等具体操作)。初始化时只给 L1 + 相关 L2,L3 按需查阅。另有与 built-in 分开维护的 **Personal Skills**(agent 自己蒸馏的)。
  - **物体用代码建模而非直接生成 mesh**:agent 写并迭代 Blender 脚本(`body = shell(); lid = cap(); thread = helix()` 这种参数化程序),因此几何是可编辑的、能精确表达螺纹 / 齿 / 配合间隙等 task-critical 结构。这是它在 Gear / Cap / Nut 任务上赢 SimFoundry(把齿轮重建成没有齿)的直接原因。代价是不追求像素级忠实——与 Table 2 的低几何分数是一致的(我的推断)。
  - **物体与背景分开表示**:可操纵物体是 mesh;背景用 mesh、Gaussian splats 或混合。3DGS 保外观,mesh 给桌面 / 障碍物的碰撞几何。若 3DGS 背景里含可操纵物体,harness 把原位置附近的 splats 删掉,agent 再检查渲染残影并调整删除区域。
  - **Cousins 保不变量**:物体级变化几何 / 外观 / 材质,但保留关节类型、link 连接、控制角色、可变形体的附着关系;场景级再变布局、背景、光照,要求稳定支撑、留出操作空间、保持功能关系。每个候选场景要过渲染 + 任务相关仿真交互检查才被接受。也可以从现成资产库(LeHome、GarmentLab)检索。
- 为什么不是更直接 / 更简单的方案:image-to-3D 生成(如 SAM 3D)拿不到 task-critical 的配合几何和关节;固定 pipeline 在 Table 2 里(Ours w/o agent)stability 只有 0.10、PSNR 12.3;纯 VLM 猜物理参数(Table 3,Claude Opus 5.5 单次推断)参数误差 25.4%,和「LLM 查手册值」的 25.0% 基本没差别。
- 系统流程、策略 / 模型结构或算法步骤:
  1. **分析与分离**:识别物体,分离可操纵物体与背景。
  2. **物体建模**:写 Blender 脚本 → mesh → 与真实图像做视觉对齐,迭代。
  3. **物体精修与测试**:材质 / 纹理烘焙;在 PhysX 里做接触 / 运动功能检查(例如螺纹间隙:Poor fit / Blocked → Matched / Opens)。
  4. **场景构建**:相机位姿与尺度、表面与布局,组装进同一个 USD 场景。
  5. **Cousins**:识别不变量 → 物体级变体 → 场景级变体(布局、光照)→ 验收。
  6. **物理标定**(有交互视频时):恢复真实运动 → 设计仿真试验(初速度 $v_0$、角速度 $\omega_0$、摩擦 $\mu$ 的候选范围)→ 对每个候选重置仿真、施加并**核实实际生效的参数值**、记录轨迹 → 与真实观测对齐算偏差 → 迭代。
  7. **策略开发**:agent 在以下工具里选并组合——
     - code-as-policy 控制程序:视觉分割定位 + BODex 式抓取优化 + cuRobo 运动规划,或 MPC 做闭环;
     - 状态型 RL,奖励由 agent 根据任务目标与仿真状态设计并迭代(Eureka 式);
     - 以上两者可直接当策略,也可当示教生成器,在多个 cousins + 随机初始条件下产数据;
     - ACT / Diffusion Policy 做视觉运动策略;
     - 精修:有兼容 expert 时做 DAgger(在策略访问到的状态上取纠正动作);或训 RL decorator(冻结 base policy,学残差动作)。
  8. 仿真 rollout 评估 → 失败反馈决定是补数据还是继续训 → 验证过的开发流程蒸馏成 skill → 选出的策略上真机。
- 关键定义 / 公式 / 不变量:方法本身没有公式,公式都在附录的评测指标里(见 Key Artifacts)。方法层面的「不变量」是 cousin 生成必须保留的 task-relevant interaction structure(关节类型、连接关系、支撑、间隙、配合轮廓)。
- 实现细节(训练数据、网络、损失、控制频率等):
  - Agent:GPT-6 Astra(LLM Usage Statement)。
  - 物理参数初始化:由几何与材质估计,例如质量 = 体积 × 假定密度。
  - 可变形体:布料用粒子表面、绳用 rod 模型、软体用体网格;高精度视觉表面由低分辨率物理仿真的形变驱动。
  - 真机 base policy:每任务 60 条真机示教训 ACT;精修统一用 RL decorator,各方法数据量相同。
  - 论文**未给出**:harness / skill 的具体文本、工具接口、每个场景的 agent 运行时长与费用、RL 训练步数、控制频率、域随机化范围、相机标定方式。

## Evaluation

- 实验思路:四个问题,从下游往上游倒推——(1) 仿真里开发的策略能否迁移到真机;(2) 策略性能随交互数据量、世界多样性如何变化;(3) 构建的世界在外观 / 几何 / 物理上有多忠实;(4) skill 复用能否提升新任务上的世界构建与策略开发。
- 评估指标(成功率、完成时间、泛化、鲁棒性等):真机成功率(每任务每方法 30 次);仿真成功率(Twin / Seen / Unseen 各 100 例,每例 1 次 rollout);世界质量 11 项(PSNR / SSIM / LPIPS;Depth quality、Object F1、Position quality、Visible-surface F-score@1cm;Stability、Penetration quality;Support recall、Surface occupancy IoU);物理标定的参数误差、预测误差、约束违反率;token 消耗。
- 任务集 / 平台 / 仿真 vs 真机:真机 8 任务在 Dexmate + Sharpa 上;scaling 与泛化在仿真的 Stack Cups / Fold Cloth 上;技能库实验在 LIBERO-Pro Long(仿真,20 个长程任务 × 50 个 held-out 初始状态)。
- 主要结果:
  - **真机,世界构建对比(Table 1a,同一 ACT 初始化 + 同一 RL-decorator 精修)**

    | Method | Peg | Cup | Gear | Wipe | Cap |
    |---|---|---|---|---|---|
    | ACT (IL, 60 demos) | 66.7% | 53.3% | 43.3% | 46.7% | 53.3% |
    | Real-World Training | 86.7% | 96.7% | 86.7% | 60.0% | 93.3% |
    | PolaRiS | 83.3% | 66.7% | 60.0% | 50.0% | 63.3% |
    | SimFoundry | 73.3% | 83.3% | 40.0% | 46.7% | 56.7% |
    | Real2Worlds2Real | **100.0%** | **100.0%** | **93.3%** | **70.0%** | **93.3%** |

    30 次试验下 1 次成败 = 3.3 个百分点。相对 Real-World Training 的优势是 4 / 1 / 2 / 3 / 0 次试验,在这个样本量下大多落在噪声内(我的判断;论文没有给置信区间)。相对 PolaRiS / SimFoundry 的差距(Gear 上 28 次 vs. 18 / 12 次)则是实打实的。
  - **真机,策略开发对比(Table 1b,都用本文的仿真环境)**

    | Method | Lift | PickPlace | Nut | Cup |
    |---|---|---|---|---|
    | ACT (IL) | 56.7% | 50.0% | 40.0% | 53.3% |
    | ENPIRE | 76.7% | 83.3% | 53.3% | 80.0% |
    | ASPIRE | 90.0% | 86.7% | 63.3% | 80.0% |
    | Real2Worlds2Real | **100.0%** | **90.0%** | **73.3%** | **100.0%** |

    作者解释 Nut:ASPIRE / ENPIRE 用对螺母位置敏感的脚本化旋拧,本文在脚本之上叠了闭环策略。PickPlace 上只比 ASPIRE 多成功 1 次。
  - **Scaling(Fig. 4,仿真 Stack Cups,Diffusion Policy)**
    - (a) 固定世界集合,增加示教数:Seen 约 4% → 54% → 66%(N=1000)→ 76%(2000)→ 76%(3000);Unseen 约 3% → 43% → 52%(1000)→ 49%(2000)→ 58%(3000)。平台明显,Unseen 在 1000→2000 还掉了 3 个点。加 DAgger 精修后 Seen 87%、Unseen 73%。
    - (b) 固定 1000 条示教,训练世界数 10 → 1000:Unseen 17% → 46% → 57% → 64% → 71%。
  - **泛化对比(Table S1,仿真)**

    | Method | Stack Twin | Stack Seen | Stack Unseen | Fold Seen | Fold Unseen |
    |---|---|---|---|---|---|
    | MimicGen | 67.0% | 59.0% | 46.0% | 65.0% | 42.5% |
    | ACDC | 10.0% | 1.0% | 0.0% | – | – |
    | SimFoundry | 32.0% | 11.0% | 4.0% | – | – |
    | Real2Worlds2Real | 93.0% | 87.0% | 73.0% | 83.0% | 55.0% |

    注意本文这一行是 **DAgger 精修后**的策略,baseline 都没有精修(作者理由:它们的生成器无法在策略访问状态上给 expert 动作)。不精修时本文 1000 条示教为 66.0% / 52.0%,对 MimicGen 的 59.0% / 46.0% 只领先 6–7 个点。
  - **世界质量(Table 2)**:本文在 11 项上全部最好——PSNR 23.8(PolaRiS 21.5)、SSIM 0.85、LPIPS 0.25、Depth quality 0.063、Object F1 0.69、Position quality 0.062、Visible-surface F-score@1cm 0.108、Stability 0.63、Penetration quality 0.55、Support recall 0.58、Surface occupancy IoU 0.16。消融:w/o agent → PSNR 12.3、Stability 0.10;w/o adaptive refinement → PSNR 15.7、Stability 0.24。
  - **物理标定(Table 3,单段 RGB 视频,7 个任务)**:本文参数误差 4.2%、预测误差 2.6%、约束违反 0.0%;最强 baseline「2D tracking + analytic」为 24.4% / 13.1%;PhysX 默认 119.4% / 83.1%;LLM 手册值 25.0% / 18.3%;Claude Opus 5.5 单次推断 25.4% / 15.4%;Garcia et al. 3702% / 515%。作者自己注明各方法的任务覆盖不同。
  - **Skill 复用(Fig. 5)**:(a) 切柠檬世界构建,skill 数 0→3,token 28.1M → 13.9M,SSIM 0.925 vs. 0.929;(b) LIBERO-Pro Long,skill 数 0→136,Overall 52.9% → 82.2%,Pos 46.8% → 78.8%,Task 59.0% → 85.6%;不做选择的候选程序均值 44.1% → 69.1%;π0.5、CaP-Agent0 ≤ 8%。

## Key Artifacts

- 关键图:
  - Fig. 1:系统总览——Astra 驱动的 harness 连接世界构建(场景理解与重建 / cousins / 仿真能力 / 物理标定)与策略开发(数据生成 / RL / IL / MPC)。只是概念图,不承载证据。
  - Fig. 2:skill 自我进化的示意(世界构建 skill 与策略 skill 通过反馈改进、复用、组合)。示意图。
  - Fig. 3:世界构建的具体流程与三层 skill、工具集;用瓶盖螺纹(thread clearance,Blocked → Opens)和旋转 / 滑动标定做例子。这是理解方法的主图。
  - Fig. 4:两条 scaling 曲线,是「数据量会平台、世界多样性持续有效、DAgger 能破平台」这三句话的全部证据——只有一个任务。
  - Fig. 5:skill 库规模 vs. token / 成功率,是 self-improvement 的全部定量证据。
  - Fig. S1:8 个真机任务的照片。
- 关键表:
  - Table 1:真机成功率(a 世界构建对比,b 策略开发对比)——支撑 "successful real-world policy transfer"。
  - Table 2:世界质量 + 两个核心消融——支撑 "improved world fidelity" 与「agent 编排和自适应 refinement 都必要」。
  - Table 3:物理参数估计——支撑 "physics calibration against the input video" 有效。
  - Table S1:仿真泛化对比——支撑 cousins 与数据质量的优势。
  - Table S2:与 10 个 Real-to-Sim 方法的能力对照(作者自填)。
- 关键公式 / 定义 / 算法(均在附录 D,评测指标定义):
  - 完整性感知的场景级归一化(用于 depth / position / stability / penetration):
    $$Q = \frac{\sum_{i=1}^{N_{GT}} q_i}{N_{GT} + N_{FP}}$$
    漏检或无法验证的物体 $q_i = 0$,误检增大分母。物体匹配用可见轮廓 IoU ≥ 0.5 的一对一匹配。
  - 深度质量:$q_i^{depth} = \frac{1}{|\Omega_i|}\sum_{u \in A_i} \exp\left(-\frac{|\hat{D}(u) - D(u)|}{0.05\,\text{m}}\right)$,$\Omega_i$ 为物体 mask 内有效参考深度像素,$A_i \subseteq \Omega_i$ 为最前渲染表面属于匹配物体的像素。
  - 位置质量:$q_i^{pos} = \exp(-d_i / 0.05\,\text{m})$,$d_i$ 为预测与参考可见 3D 表面点坐标中位数之间的距离(相机坐标系)。
  - Visible-surface F-score:$\tau = 0.01$ m 下 $\text{Prec}_\tau$、$\text{Rec}_\tau$ 的调和平均,点集来自渲染深度与参考深度的反投影。
  - 稳定性:重力下 240 Hz 仿真 300 步(1.25 s)后位移 < 1 cm 且旋转 < 5° 记 1,否则 0。穿透质量:$q_i^{pen} = \exp(-p_i / 0.001\,\text{m})$。
  - 参数误差:$E_{param} = \frac{100}{|T|}\sum_{t \in T} \text{median}_{j \in V_t} \frac{|\theta_{t,j} - \theta^*_{t,j}|}{|\theta^*_{t,j}|}$,各方法的 $T$(计分任务集)与有效试验数可以不同。
  - 约束违反:例如倾角 $\alpha$ 的斜面上静止意味着 $\mu_s \ge \tan\alpha$;本文输出的是保守的单侧界,baseline 输出点估计,两者「按各自输出形式」检查。
  - 所有分数 "without post-hoc alignment or rescaling",即按方法交付的位姿与尺度直接打分。
- 这些证据分别支撑哪些结论:
  - Table 1(a) → 「本文的 twin 比 PolaRiS / SimFoundry 的 twin 更适合做策略精修」(强);「不输真机精修」(弱,样本量小)。
  - Table 1(b) → 「在同一仿真环境里,本文的策略开发流程优于 ASPIRE / ENPIRE」(中,差距 1–6 次试验)。
  - Fig. 4 + Table S1 → 「世界多样性提升仿真内泛化」(仅仿真、单任务)。
  - Table 2 → 「相对更忠实」成立;「忠实」不成立(绝对值低)。
  - Table 3 → 「在可解析的简单动力学上,agent 设计仿真试验做参数搜索远好于单次 VLM 猜测」。
  - Fig. 5 → 「skill 有用」的方向性证据;统计强度弱。

## Findings

- 发现 1:**task-critical 几何比照片级外观更决定残差精修能否迁移。** SimFoundry 把齿轮重建成没有齿、轴距不准,在其仿真里精修后 Gear 成功率 40.0%,反而低于未精修的 ACT(43.3%);PolaRiS 外观指标不差(PSNR 21.5)但 Gear 也只有 60.0%。本文用参数化 Blender 脚本建模,Gear 93.3%。
- 发现 2:**固定世界下堆示教数很快平台,增加世界多样性在固定示教预算下持续有效。** 1000 条示教:9 个训练场景时 Unseen 52%,1000 个训练世界时 Unseen 71%;而把示教从 1000 加到 3000(场景不变)Unseen 只到 58%。
- 发现 3:**能在「策略访问到的状态」上给纠正动作的数据生成器,比只能从初始状态回放的生成器有结构性优势。** 因为控制程序是从当前状态规划的,所以可以做 DAgger,Unseen 从 49% 拉到 73%(+24 点),这个增益比单纯的数据质量差距(对 MimicGen +6 点)大得多。
- 发现 4:**物理参数上,「让 agent 设计仿真试验并对齐真实轨迹」远好于「让 VLM 直接猜」。** 强 VLM 单次推断(25.4%)与查手册值(25.0%)等价,说明 VLM 只是在背先验,没有在用视频里的运动信息。
- 发现 5:**skill 库的收益不是线性的。** Fig. 5(b) 中不做选择的均值在 0→57 个 skill 时基本不动(约 43%–46%),到 88 之后才明显上升;而带选择的 Overall 曲线在前段就涨了。即早期的增益有相当部分来自「候选里挑最好」,后期才是程序整体变好(这是我从图里读出来的,与作者 "skills yield better programs rather than better picks" 的总括说法有出入)。

## Strengths

- 论文最有说服力的地方:Table 1(a) 的实验设计是干净的——同一批输入视频、同一个 ACT 初始化、同一个精修算法、同样的数据量,只换仿真世界的来源,并且放了「真机精修」这个上界式对照。这是全文因果最清楚的一组实验,结论(本文 twin 的 task-critical 几何更可用)可信。
- 方法、数据、实验或问题设定的优势:
  - 物体用**可编辑的参数化代码**表达,天然支持螺纹、齿、间隙这类生成式 3D 搞不定的配合结构,也天然支持 cousin 变体时保持机构不变。
  - 验收标准是「任务相关的仿真交互」而不是通用的 settling 检查——瓶盖能不能拧开、关节能不能动——这对 manipulation 才是有意义的保真度定义。
  - 物理标定里「施加并核实实际生效的参数值」这个细节很工程化也很对:仿真器里设了参数不等于生效。
  - 世界质量评测 "without post-hoc alignment or rescaling",并用完整性感知的归一化惩罚漏检 / 误检,对自己也不留情;附录明确承认 reference view 可能在输入里、各方法任务覆盖不同。这种诚实值得肯定。
  - 真机任务选了灵巧手上的精密装配(插孔、齿轮、拧盖、拧螺母),不是 pick-and-place 凑数。
- 相比已有工作的有效推进:相对 Agentic Real2Sim / ARSTAG 的 staged agents,真正放开了流程顺序并用消融证明了有用;把「对真实观测回放」作为一类反馈引入刚体物理;首次(据作者表述)在同一个系统里分别给出「数据量」与「世界多样性」两条 scaling 曲线。

## Limitations

- 假设、设定或适用范围的限制:
  - **真机结论不覆盖 cousins、scaling、物理标定、skill 复用**中的任何一个:Table 1(a) 只用 twin;真机没有「开 / 关物理标定」「有 / 无 cousins」「有 / 无 skill 库」的对照。摘要把这些能力和 "successful real-world policy transfer" 并列,但证据链并不相连。
  - **真机不是零真机数据**:每任务 60 条真机遥操示教是前提。仿真提供的是残差精修,不是策略本体。"Given limited visual observations and task descriptions" 这个输入描述对真机实验不成立。
  - "faithful" 的绝对水平很低(F-score@1cm 0.108、position quality 0.062、IoU 0.16)。position quality 0.062 若按「所有物体误差相同且无漏检」粗算对应约 14 cm 的位置偏差(我的估算,实际是漏检零分与有检出分数的混合,不能直接反推);无论如何,benchmark 场景上的度量尺度 / 位姿在没有额外线索时基本是不对的。真机实验为何没被这个问题拖垮,论文没解释。
  - "Human-free" 的定义是「无逐场景人工步骤」,但 L1–L3 built-in skills、工具集、验收标准全是人写的先验;换一类场景(如移动操纵、流体)是否还 human-free,没有证据。
- 数据集、baseline、metric、ablation 或复现性的不足:
  - **样本量**:真机每格 30 次,无置信区间;与真机精修 / ASPIRE 的多数差距在 1–4 次试验内。仿真每例只 rollout 1 次。
  - **Scaling 只有一个任务(Stack Cups)**,且 "Unseen" 是同一生成器从 2 个 held-out cousin 场景派生的 100 个场景——测的是生成器分布内泛化,不是真实世界泛化。Fig. 4(a) 的 DAgger 点(横坐标约 2600)既加了纠正数据又加了总数据量,没有等量对照。
  - **Table S1 不公平之处**:本文报告 DAgger 精修后的策略,baseline 不精修;ACDC / SimFoundry 的抓取技能是作者用自家手部 primitive 重写的,SimFoundry 用开源模型替换了其专有默认模型,二者还被塞进本文的 twin 房间和本文的盘子里。ACDC 在自己训练的 Twin 场景上只有 10%,且失败主要是「手没碰到就合上 / 把杯子碰倒」——这更像是移植出的数据生成器坏了,而不是世界构建差。作者的 "checks on the baseline settings" 只排除了杯子和干扰物,没排除这一点。
  - **Table 3 的聚合不可比**:各方法覆盖的任务数与有效试验数不同;本文输出单侧界、baseline 输出点估计,bound violation 这列先天有利于本文。7 个任务都是可解析动力学(滑动、单摆、弹跳),和接触丰富的操纵任务(插孔的卡阻、螺纹摩擦)相距甚远。
  - **Self-improvement 证据薄**:世界构建端 1 个任务、4 个点、每点 1 次运行、无方差;加入的 skill 与目标任务高度相关(最后一档就是「完整交互式切割 skill」)。质量只报了 SSIM(0.925 vs 0.929),没有报切割的物理 / 功能指标。LIBERO-Pro 端:136 个 skill 来自哪些「其他任务」、与评测任务的重合度未说明;headline 的 82.2% 是从候选程序中选最好的,选择用的是不是评测状态没交代;与 π0.5(端到端 VLA)比 ≤ 8% 是苹果比橘子——agent 写脚本时能用多少仿真特权状态,正文未说明(不确定)。
  - **消融不正交**:w/o agent 的 Object F1(0.54)、Penetration quality(0.41)、Support recall(0.47)反而高于 w/o adaptive refinement(0.37 / 0.14 / 0.23),两个消融不是嵌套关系,"both are essential" 之外看不出各自贡献。
  - **缺失的消融**:换 agent 模型;去掉 skill 层级;有 / 无物理标定对下游策略的影响;3DGS 背景 vs. 纯 mesh 对视觉迁移的影响。
  - **复现性**:依赖闭源 GPT-6 Astra;未承诺开源 harness、skill 文本、工具封装;无成本数据(每场景 token 仅在切柠檬例子里出现:13.9M–28.1M;无 wall-clock、无 GPU 时)。1000 个训练世界按这个量级算是十亿级 token 起步(我的外推,论文没说 cousins 的边际成本是否远低于 twin)。
  - **术语不一致**:真机的 "Cup" 是蓝杯叠到白杯上;仿真的 "Stack Cups" 是把杯子正放到盘子上。Fig. 4 称其为 "representative",但它和真机任务不是同一个任务。
- 在真实机器人 / 部署场景中可能失效的条件(sim-to-real gap、泛化、硬件依赖等):
  - 没有 60 条真机示教作 base policy 时(纯仿真训练视觉运动策略直接上真机),本文没有任何真机数据点。
  - 无法提供尺寸参照 / 多视角标定时,度量尺度不可靠(Table 2 的低分即是此情形),精密装配大概率失败。
  - 接触动力学复杂的任务:Wipe 只有 70%,是 5 个任务里最低,且涉及可变形体(纸巾)——恰好是物理标定没验证过的类型。
  - 硬件:结果绑定 Dexmate + Sharpa 灵巧手,baseline 的技能都需要为这只手重写。

## My Takeaways

- 对机器人 / 具身智能研究的启发:
  - **保真度应当按任务定义。** 这篇论文无意中给了个很强的反例:PSNR / F-score 差不多烂的世界,精修出来的策略成功率可以差 50 个点,决定因素是齿、螺纹、间隙这些 task-critical 结构有没有。评 Real2Sim 应该报「在该世界里精修后的真机成功率」,而不是 PSNR。
  - **世界多样性 > 示教数量**(在仿真内)这条曲线值得在别的任务和真机上复现;如果成立,Real2Sim 的投入应从「把一个 twin 建准」转向「把一族 cousins 建对(保住不变量)」。
  - **能在任意状态给 expert 动作的生成器是关键资产**:code-as-policy + 规划器这种「从当前状态重新求解」的 expert 可以直接喂 DAgger,MimicGen 式的回放做不到。选数据生成路线时应把这一点当成硬指标。
  - 对安全 / 验证方向:agent 自己写验收证据、自己判通过,本质上是「运动员兼裁判」。论文靠真机成功率兜底,但中间的 "validated" 到底有多可靠没有独立度量。
- 可复用的方法:
  - 三层 skill 结构(原则 / 工作流 / 专项)+ 与 built-in 分离的 personal skill;skill 里记录「问题如何被发现、如何解决、支持证据、适用条件」。
  - 用参数化建模脚本表达物体,cousin = 改参数但锁机构。
  - 物理标定流程:先判断哪些参数可被观测到的运动约束 → 设计试验 → 核实参数生效 → 对齐轨迹 → 输出保守界而不是硬给点估计。
  - 评测协议:Table 1(a) 的「同一 base policy + 同一精修 + 只换世界」;附录 D 的完整性感知归一化 $Q$ 和「不做事后对齐」原则。
- 可能的后续问题:
  - cousins 训练的策略**不用真机示教**直接上真机的成功率是多少?
  - 物理标定对真机成功率的边际贡献(同一 twin,标定 vs. 默认参数)?
  - skill 库会不会「带偏」:错误但通过了验收的 skill 被复用后,错误如何传播、如何淘汰?
  - 把 agent 换成开源 / 更弱的模型,系统退化到什么程度?

## Related Papers

- 前置阅读:
  - Digital cousins:ACDC(Dai et al., 2024,arXiv:2410.07408)——cousin 概念的出处。
  - RialTo(Torne et al., 2024)——Real2Sim2Real 做鲁棒操纵的代表。
  - Voyager(2023)、Eureka(ICLR 2024)——skill 库累积与 LLM 写奖励,本文 self-improvement 机制的源头。
  - Policy Decorator(Yuan et al., ICLR 2025)——真机实验用的残差精修方法。
  - MimicGen / DexMimicGen——数据生成 baseline。
- 后续阅读:
  - ASPIRE(arXiv:2607.00272)、ENPIRE(arXiv:2606.19980)——Table 1(b) 的 agentic 策略开发 baseline,需要读原文确认本文的对比设置是否公平。
  - SimFoundry(arXiv:2606.28276)、PolaRiS(arXiv:2512.16881)——世界构建 baseline;SimFoundry 在本文中被替换了专有模型,原文数字应对照看。
  - GAUGE(arXiv:2608.05948)、IRIS(ECCV 2026)——物理保真度 benchmark。
  - LIBERO-PRO(arXiv:2510.03827)、CaP-X(arXiv:2603.22435)。
- 可对比论文:Agentic Real2Sim(Chen et al., arXiv:2607.19190)、ARSTAG(arXiv:2609.24563)、DREAM(arXiv:2608.29078)、DexAgent(arXiv:2609.35318)、WorldComposer(arXiv:2604.15805)、PhysTwin(ICCV 2025)、GSWorld、RE3Sim、SplatSim、RoboGen、GenSim2、AnyTask、SkillWeaver。
- 最接近的相关工作:**Agentic Real2Sim [5]**(作者列表中有 Qianjun Xia)与 **ARSTAG [30]**。
- 关键差异(依据本文 Table S2 与 Sec. 2.1,属于本文作者的单方面表述):
  - 编排方式:二者为 staged agents(固定 stage graph + 固定工具集);本文为 open-ended(agent 选工具与顺序)。
  - 反馈:Agentic Real2Sim 为 V + S,ARSTAG 为 G + V + S;本文多了 R(与真实观测对齐)。
  - 物理来源:Agentic Real2Sim 标为 "VLM prior",ARSTAG 为 "Default";本文为 "Calibrated"。
  - Cousins:二者标为 △(部分支持);本文 ✓。
  - 物体类型:Agentic Real2Sim 标为 Rig. ✓ / Art. ✗ / Def. ✓;本文三者全 ✓。
  - Self-improvement:二者 ✗;本文 ✓。
  - 注意:Agentic Real2Sim 和 ARSTAG **只出现在这张能力对照表里,没有进入任何定量实验**(Table 1 / 2 / S1 的 baseline 是 PolaRiS、SimFoundry、ACDC、MimicGen)。也就是说,本文对最接近的两个 agentic 竞品的优势是「打勾打出来的」,不是测出来的。表中对 [5] 的刻画(尤其是 "VLM prior" 与 Art. ✗)是否准确,应对照 [5] 原文核实。

## Open Questions

- 真机实验的世界构建到底用了哪些输入(单目视频?标定多视角?尺寸参照?)?在同样的输入条件下 Table 2 的几何指标会是多少?
- Table 1 的策略是在 twin 里训的还是用了 cousins?(a) 明确只用 twin,(b) 没有说。
- 真机任务中物理标定是否启用?标定用的交互视频从哪来(60 条示教本身?)?
- 一个 twin、一个 cousin、一次策略开发各自的 token / 时间 / 美元成本?1000 个训练世界的总成本?
- personal skill 有没有淘汰 / 冲突消解机制?库增长到几百条后检索怎么做、会不会互相矛盾?
- LIBERO-Pro 的 136 个 skill 的来源任务与 20 个评测任务的重合度;"选最好的程序" 的选择集是否与评测集独立?
- Fig. 4(a) 里 Unseen 在 2000 条示教时反而比 1000 条低 3 个点,是单 seed 噪声吗?全文的仿真结果有没有多 seed?
- 开放式编排相对 staged agents 的优势,能否在与 Agentic Real2Sim / ARSTAG 的直接定量对比中复现?
