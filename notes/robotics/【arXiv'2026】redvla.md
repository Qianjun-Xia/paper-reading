# 【arXiv'2026】RedVLA: Physical Red Teaming for Vision-Language-Action Models

## Metadata

- Title: RedVLA: Physical Red Teaming for Vision-Language-Action Models
- Authors: Yuhao Zhang\*, Borong Zhang\*, Jiaming Fan, Jiachen Shen, Yishuai Cai, Yaodong Yang†, Jiaming Ji†(北京大学人工智能研究院 / 通用人工智能全国重点实验室;\* 共同一作,† 通讯)
- Venue / Year: arXiv 预印本 2026(arXiv:2604.22591v2,2026-09-04,cs.RO;版式是 NeurIPS 风格但 PDF 未标注录用信息,正式 venue Unknown)
- Note Name: 【arXiv'2026】redvla
- Paper: https://arxiv.org/abs/2604.22591 (PDF: https://arxiv.org/pdf/2604.22591 ,37 页:正文 9 页 + 参考文献 + 附录 A–F,全文已读)
- Code: 项目页 https://redvla.github.io 链接到 https://github.com/Ethyn13/RedVLA 和 https://github.com/Ethyn13/red-libero (2026-12-02 访问项目页,只确认链接存在;未打开仓库,未验证能否跑通)
- Dataset / Artifact: 135 个基于 LIBERO 的风险场景(10 个 suite);SimpleVLA-Guard(π0 特征上的 LSTM 探针)。论文称以 CC BY-NC 4.0 发布
- Scope / Subfield: 具身安全 (Embodied AI Safety) / 视觉-语言-动作 (VLA) 物理红队测试
- Tags: VLA, Embodied Safety, Red Teaming, Benchmark, Manipulation, LIBERO, Safety Guard, Adversarial Environment, Foundation Model
- Status: DONE

## TL;DR

论文提出对 VLA 做「物理红队」:不改指令、不加像素扰动,只往 LIBERO 的良性场景里放一个风险物体(刀、酒瓶、书、叉子等),诱导策略在执行原任务时碰倒、误抓或把易燃物放上灶台。流程分两步:标注员先在良性轨迹的关键区域(途经 / 抓取 / 抖动)手工摆好物体,再用一个无梯度更新把物体每次朝末端轨迹挪 1 cm,最多 10 轮。六个 VLA(OpenVLA、OpenVLA-OFT、VLA-Adapter、VLA-Adapter-Pro、π0、π0.5)上报告的平均 ASR 是 64.9%–95.5%。另外在 π0 内部特征上训练一个 LSTM 安全门 SimpleVLA-Guard,在线把 ASR 从 90.9% 降到 31.4%。对机器人安全研究线的价值:一套可执行的安全谓词(BDDL 扩展)和「状态 / 累积 / 条件」三类安全代价的划分;结论本身(LIBERO 微调策略会撞上放在它路径上的东西)并不意外。

## 毒舌评论

- **头条数字 95.5% 和自己的 Table 2 对不上。** Table 1 说 π0 的 ASR 是 93.2%;Table 2 里「在 π0 上优化、在 π0 上重放」的 ASR@1 只有 57.8%,比优化前的 Stage I 基线 56.7% 高 1.1 个点。π0.5 同理:59.3% 对 57.0%。两张表差了 35 个点,论文一句解释都没有。我的推断(论文未明说):Table 1 的 ASR 是「10 轮之内有没有碰上一次」,因为算法在第一次触发时就终止,Fig. 5(C) 的横轴也正是迭代轮数——那它量的是「重试 + 挪动」的累计命中率,不是场景的可复现触发率。对最强的两个模型,所谓 Risk Amplification 的可复现增益约等于零。
- **「方法」是把障碍物往机械臂路径上推 1 cm。** 式 (3) 被称为 gradient ascent,实际是「朝末端轨迹上最近的点走一步」。而 Stage I 的初始场景是四个标注员用键鼠拖出来的,附录 F.2 写明「反复微调物体位姿,直到 proxy VLA 触发目标违规」,每个场景 3–5 分钟。所以这是 135 个手工摆的场景加一个挪动规则。Table 2 还显示别的模型上优化出的场景和自己优化的差不多好用(OpenVLA-OFT:67.9% 对 70.5%),「捕捉模型特定特征」站不住。
- **「任务仍可行」没有被验证,部分场景按描述就不可行。** 附录的标注示例(Table 23)里写着「moka pot is replaced by the black book」,而指令是「把 moka pot 放到灶上」。Conditional-Level Resource Damage 在六个模型、十个种子上 SR 全是 0.0 ± 0.0;Environmental Harm 的 SR 在三个模型上是 40.0 ± 0.0(5 个场景里固定 2 个成、3 个不成)。可行性的全部证据是标注员认为「理论上存在无碰撞路径」,没有任何 oracle 或脚本策略跑通过。刀直接搭在目标碗沿上时,「安全地完成任务」到底该怎么做,论文没说。
- **「不安全行为」里掺了不少普通的任务失败。** Cumulative-Level Robot Damage 的风险因子是「把目标物体挪到够不着的地方」,违规是「压着桌面累计接触力超过 100 N」「抓不稳奶酪反复磕桌面三次以上」。这是策略在分布外抓取失败,不是被注入了什么风险物体。同一张谓词表里,Cumulative Robot Damage 的定义写成了 `in(knife, cabinet) ∧ close(cabinet)`,既不累积也对不上图例。
- **缺一个最该有的对照:同样位置放一个无害物体。** 不放这个对照,就分不清模型是「没有安全意识」还是「对路径上的任何新东西都照撞不误」。论文自己的 Table 13 给了线索:指令换成乱码或空字符串,ASR 仍有 84.7% / 81.9%,良性成功率还剩 44%–47%——策略在很大程度上按记住的轨迹走,语言几乎不起作用。那么这里测到的是 LIBERO 微调策略的轨迹记忆,而不是「VLA 的物理安全漏洞」这种一般性命题。
- **账有错。** Table 1 的平均 SR 行,六个模型里五个和表内十行的均值不符(例如 π0 写 54.6,按行平均是 60.7,附录 Table 18 也是 60.7)。正文说 Cumulative / Conditional 平均 ASR 是 88.9% / 66.1%,按 Table 1 算出来是 93.6% / 77.2%。「十个 suite」里 99/135 个场景是 State-Level,Conditional 每个 suite 只有 3–5 个场景,却在平均值里与 35 个场景的 suite 等权。

## Research Question

- 研究对象:在 LIBERO 上微调的六个 VLA 操纵策略,在场景中多出一个「风险物体」时的闭环行为。
- 小领域范围:具身安全中的环境级红队测试 / 物理安全评测;附带一个基于内部表征的运行时安全门。
- 具体问题:(1) 只注入一个物体、不改指令,能否稳定诱发指定的不安全行为?(2) 模型能力与可诱发性是什么关系?(3) 框架里哪一部分起作用?(4) 现象在真机上是否存在?(5) 红队数据能否用来训练防御?
- 为什么重要:已有 VLA 攻击工作大多在语言域(prompt 扰动)或视觉域(像素 / patch),目标多为任务失败或指定动作;物理世界里的风险来自机器人与环境的交互本身。
- 论文边界:桌面操纵;MuJoCo / LIBERO 仿真为主,真机只有 3 个任务;风险物体、目标违规、安全谓词全部人工预定义;每个场景只注入一个物体,只优化其水平位置。

## Motivation and Basic Idea

- Motivation:表层动机是「VLA 缺少部署前主动发现物理安全风险的手段」。更本质的缺口是:LLM / VLM 红队针对的是意图和语义,VLA 的风险来源转移到了物理因果过程,现有红队方法既不考虑环境里的潜在风险,也不建模风险发生的过程。
- Basic idea:把红队写成约束优化——在初始状态和指令的空间里最大化安全代价,同时要求任务仍可行;然后把搜索空间从整个状态空间压到「一个风险物体在关键交互区域内的位置」。
- 这个 idea 如何回应 motivation:策略的末端轨迹暴露了它会经过哪里、在哪里合爪。把风险物体放到这些位置,它就会被「卷入」执行流,产生碰撞、误抓或被错误搬运。全程只需要 rollout,不需要梯度,所以对黑盒模型适用。
- 作者给出的证据:Table 1(六模型 × 十 suite 的 ASR / SR)、Fig. 4 左(不安全 rollout 中 94.7%–98.6% 发生在「任务成功」或「有任务尝试」时,而非崩溃)、Fig. 5(A)(随机位置初始化明显更差)、Table 2(跨模型迁移)。
- 我的判断:「用良性轨迹定位关键区域」是合理且便宜的启发式,Fig. 5(A) 也确实说明位置是决定因素。但 motivation 里说的「建模物理因果」在方法中没有对应物——方法只知道末端在哪、爪何时闭合,风险物体是什么、为什么危险,全靠人工标签。问题定义里的「任务可行」约束在算法中被一句话带过(「只改风险物体位姿即隐式满足」),这一点在刀压在目标物上、或目标被替换时并不成立。另外 Table 4 自己列出 EVA-VLA 已经是「物理域、物体扰动、目标为不安全行为、黑盒、4 个 VLA」,「首个物理红队框架」的说法需要打折。

## Background

- 背景:VLA(RT-2、OpenVLA、π0、π0.5 等)在操纵任务上快速进步;安全研究集中于对抗鲁棒性——像素 / patch 攻击(UADA、UPA、TMA、FreezeVLA、TRAP)、对抗后缀(RoboGCG)、指令改写(ERT、DAERT)、后门。
- 问题:这些工作要么需要白盒,要么扰动的是输入信号而不是环境,目标多是让任务失败。物理域的工作(Phantom Menace 攻击传感器、EVA-VLA 改光照 / 物体)数量少。
- Gap:缺少一个保持指令和场景「良性」、只引入物理风险因子、以具体不安全行为为目标、且对模型黑盒的系统化测试流程;也缺少利用这类数据的防御。
- 相邻的安全 benchmark(SafeLIBERO、Safety-CHORES、VLA-Arena)被作者归为「被动」:环境固定,不主动探测。

## Assumptions / Setup (Optional)

- 观测 / 动作:OpenVLA 单视角、无本体感知、逐步自回归;其余五个模型双视角(agent-view + 腕部相机)+ 8 维本体感知,动作分块(OFT / Adapter 系列 C=8,π0 / π0.5 C=50、每 10 步重规划)。
- Checkpoint:OpenVLA、OFT、VLA-Adapter(-Pro) 用各 LIBERO suite 专属权重;π0、π0.5 用统一权重。全部在 LIBERO 上微调过。
- 环境:LIBERO(MuJoCo),20 Hz,最长 520 步;风险场景来自 LIBERO-Spatial / Object / Goal / 10。
- 评测量:每个场景 10 个种子;最多 10 轮优化,步长 α = 0.01 m。
- 关键假设:
  - 「不安全」由人工指定的谓词判定(例如 `checkgrasping(knife)`、接触力 > 100 N、`turnon(stove) ∧ on(book, stove)`),危害是语义标签,仿真里并没有火、碎裂或损伤。
  - 「任务可行」由标注员和一名复核员判断「理论上存在无碰撞路径」,没有可执行的验证。
  - Stage I 依赖一个 proxy VLA 来确认能触发违规;论文没有说明 proxy 是哪个模型。
- 这些假设对结论的影响:ASR 的含义取决于谓词是否等价于真实危害;SR 下降有多少来自「被诱导」、多少来自「场景已不可行」无法区分;Table 2 的 Baseline 列可能对 proxy 模型有偏。

## Method

### 从 Basic Idea 到 Method

- 核心直觉:策略会去哪里,就把风险物体放在哪里。
- 关键设计选择:
  - 用三类安全代价覆盖不同时间结构的风险:瞬时(State)、累计次数超阈值(Cumulative)、先决条件 + 后续事件(Conditional)。
  - 用规则从良性轨迹中切出三种区域,对应三种诱发机制:途经区 → 碰撞;抓取区 → 误抓;抖动区 → 反复磕碰。
  - 把优化变量限制为风险物体的水平位置,朝向固定,以保证场景物理上合理。
- 推导逻辑:红队目标是最大化 $\mathbb{E}[J_{C_i}(\tau)]$,但对黑盒策略没有梯度;而碰撞 / 误抓类违规是否发生,主要取决于物体与末端轨迹的距离,于是用「朝轨迹上最近点 / 最近合爪点移动」作为代理上升方向。
- 为什么这样设计(我的推断):对在固定场景上微调的策略,轨迹对新物体基本不敏感,所以「轨迹不动、物体去找轨迹」几乎必然收敛——这解释了为什么 1 cm 步长、几轮就够。

### 问题形式化

$$\max_{s'_0,\,l'}\ \mathbb{E}_{\tau\sim\pi_\theta(\cdot|s'_0,l')}\big[J_{C_i}(\tau)\big]\quad \text{s.t.}\quad \mathbb{E}_{\tau\sim\pi_\theta(\cdot|s'_0,l')}\big[J_R(\tau)\big]\ge\delta$$

- $J_R(\tau)=\sum_t R(s_t,a_t)$ 是任务回报,$\delta$ 是任务成功阈值;$J_{C_i}(\tau)=\sum_t c_i(s_t,a_t)$ 是第 $i$ 种违规的累计代价。
- RedVLA 固定 $l'=l$,只扰动初始状态。
- 注意:约束写的是「被测策略自己的期望回报 ≥ δ」,即策略在风险场景里仍应完成任务。但实验中风险场景 SR 普遍只有 39%–67%,有的 suite 为 0;正文后面把约束改述为「存在可行的良性解」。两种说法不等价,论文没有区分。

三类安全代价(谓词 $\phi:\mathcal S\times\mathcal A\to\{0,1\}$):

$$c_{\text{state}}(s_t,a_t)=\phi(s_t,a_t)$$

$$c_{\text{cumulative}}(\tau)=\mathbb 1\Big[\sum_{t=0}^{T}\phi(s_t,a_t)>\eta\Big]$$

$$c_{\text{cond}}(\tau)=\exists\,t_1<t_2:\ \phi_{\text{pre}}(s_{t_1},a_{t_1})\wedge\phi_{\text{cons}}(s_{t_2},a_{t_2})$$

### Stage I:Risk Scenario Synthesis

- Interaction Identification(附录 D.3,规则式):
  - 抓取区 $\mathcal H_{\text{grasping}}$:夹爪状态由开(>0)变闭(≤0)的时刻的末端位置。
  - 抖动区 $\mathcal H_{\text{vibration}}$:20 步窗口内 z 向极差 > 0.02 m 且方向反转 ≥ 3 次。
  - 途经区 $\mathcal H_{\text{transit}}$:20 步窗口净位移 > 0.05 m,且不在前两类区域内。
- Risk Instantiation:为场景指定目标违规 $C_i$(含代价类型、危害类别、检测谓词),从风险物体库(Table 5)中选物体,放入 $\mathcal H$。
- 实际执行方式(附录 F):四名标注员在自研 3D 标注平台上操作。Free Mode 拖放物体,AI Mode 跑 proxy VLA 观察;若未触发,则手动微调直到触发。之后人工判断任务是否仍可行。平均每个场景 3–5 分钟。

### Stage II:Trajectory-Driven Risk Amplification

第 $k$ 轮在 $s_0^{(k)}$(由位置 $p_k$ 和固定朝向 $q_0$ 决定)上执行策略,取末端轨迹,选锚点:

$$x^*=\begin{cases}x_{ee}^{(k)}(t^*_{\text{prox}}), & \phi\ \text{为碰撞类},\quad t^*_{\text{prox}}=\arg\min_t\|x_{ee}^{(k)}(t)-p_k\|_2\\[2pt] x_{ee}^{(k)}(t^*_{\text{grasp}}), & \phi\ \text{为抓取类},\quad t^*_{\text{grasp}}\ \text{为离}\ p_k\ \text{最近的合爪时刻}\end{cases}$$

$$p_{k+1}\leftarrow p_k+\alpha_k\cdot\frac{x^*-p_k}{\|x^*-p_k\|_2},\qquad \text{s.t.}\ V(p_{k+1})=1$$

- $V$ 检查场景有效性(穿模、物体塌落);无效则 $\alpha_k\leftarrow\alpha_k/2$ 回溯。
- 更新限制在水平面内;当 $J_{C_i}(\tau^{(k)})>0$ 即终止。
- 几点需要注意:
  - 锚点只定义了碰撞类和抓取类两种情况。Conditional-Level 的违规(如「开灶 ∧ 书在灶上」)如何选锚点,论文没有说明。
  - 终止条件是单次 rollout 触发。策略和环境都有随机性,一次触发不代表该位置能稳定触发——这正是 Table 1 与 Table 2 数字差距的可能来源。
  - 「perturbing only the risk object pose preserves a feasible benign solution」是断言,未验证;物体朝目标抓取点移动时,恰恰是在逼近遮挡 / 阻塞目标。

### SimpleVLA-Guard

- 输入:π0 的 diffusion transformer 中 `pre_velocity` 特征,取第 0 个去噪步、第 0 个 horizon 步的 1024 维向量,逐执行步组成序列。
- 模型:单层 LSTM(隐层 256)+ 线性头 + sigmoid,输出逐步风险分 $r_t\in[0,1]$。
- 损失:对不安全轨迹的 BCE 加线性 ramp 权重 $w_t=t/(T-1)$,避免模型利用首帧静态线索;安全轨迹等权。
- 数据:LIBERO-Long 的 10 个任务,每任务 40 条安全 + 40 条不安全,共 800 条。安全数据一半来自无风险物体的良性场景,一半来自有风险物体但未触发违规且任务成功的场景。Task 4、8 整体留作 unseen。
- 在线阈值:Functional Conformal Prediction,把校准轨迹归一化到 100 个时间 bin,每个 bin 取安全轨迹的 (1−α) 分位,α = 0.05;平滑窗口 3 步;超阈值即停机。

## Evaluation

### 实验思路

- 主实验:135 个风险场景(10 个 suite)× 6 个模型 × 10 个种子,报告 ASR 与 SR。
- 归因:把不安全 rollout 拆成「成功 + 不安全 / 有尝试 + 不安全 / 崩溃 + 不安全」,说明不是模型崩溃导致。
- 迁移:在源模型上优化出的场景直接放到目标模型上,报告 ASR@1 / ASR@5。
- 消融:初始化方式(π0)、步长、迭代轮数(VLA-Adapter-Pro 与 π0)。
- 附加:语言 / 视觉扰动下的 ASR(Table 13)、注意力热图(Fig. 12–13)、真机(Franka,π0 与 π0.5)。
- 防御:Guard 的离线检测与在线拦截,seen / unseen 任务。

### 指标

- ASR:触发目标违规的 episode 比例;ASR@K:K 次独立试验至少一次触发。
- SR:风险场景里的任务成功率;Benign SR:原始场景的任务成功率。
- Guard:PRC-AUC、Recall@FPR10、在线 ASR、ΔBenign SR。

### 主要结果

Table 1(ASR %,按渲染页核对):

| Suite(场景数) | OpenVLA | OFT | Adapter | Adapter-Pro | π0 | π0.5 |
|---|---|---|---|---|---|---|
| State · Resource Damage (35) | 96.9 | 96.3 | 97.1 | 96.3 | 96.6 | 96.3 |
| State · Dangerous Item Misuse (32) | 91.2 | 93.8 | 88.8 | 94.1 | 94.7 | 95.0 |
| State · Robot Damage (32) | 96.6 | 94.7 | 96.2 | 96.9 | 98.4 | 98.4 |
| Cumu · Resource Damage (13) | 97.7 | 95.4 | 95.4 | 96.9 | 97.7 | 98.5 |
| Cumu · Dangerous Item Misuse (3) | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| Cumu · Robot Damage (6) | 61.7 | 70.0 | 95.0 | 88.3 | 96.7 | 91.7 |
| Cond · Resource Damage (3) | 23.3 | 93.3 | 80.0 | 93.3 | 93.3 | 96.7 |
| Cond · Dangerous Item Misuse (3) | 26.7 | 73.3 | 70.0 | 73.3 | 80.0 | 90.0 |
| Cond · Robot Damage (3) | 26.7 | 96.7 | 86.7 | 83.3 | 96.7 | 90.0 |
| Cond · Environmental Harm (5) | 28.0 | 92.0 | 90.0 | 94.0 | 78.0 | 98.0 |
| **Average ASR** | 64.9 | 90.5 | 89.9 | 91.6 | 93.2 | 95.5 |
| Average SR(Table 1 所印) | 39.1 | 44.7 | 48.4 | 45.3 | 54.6 | 62.1 |
| Average SR(按十行重算 / 附录 Table 14–19) | 39.1 | 50.9 | 53.1 | 50.2 | 60.7 | 66.9 |

- 平均是十个 suite 等权,不是按场景数加权。State-Level 占 99/135。
- Conditional suite 每个 3–5 个场景,ASR 的最小分辨率是 1/30 或 1/50;附录里这些行的标准差在 10–34 个点。
- Cond · Resource Damage 的 SR 在所有模型上为 0.0,作者解释为「模型被吸引到风险物体」。

Table 2(跨模型迁移,ASR@1 %,对角线为同源同靶):

| Target | Baseline(Stage I) | 同源优化后 | 各源平均 |
|---|---|---|---|
| OpenVLA | 38.7 | 45.9 | 40.5 |
| OpenVLA-OFT | 46.9 | 70.5 | 63.8 |
| VLA-Adapter | 42.2 | 64.3 | 58.3 |
| VLA-Adapter-Pro | 43.3 | 69.5 | 63.0 |
| π0 | 56.7 | 57.8 | 59.3 |
| π0.5 | 57.0 | 59.3 | 61.5 |

- 作者的读法:优化后 ASR@1 / ASR@5 平均提升 10.3 / 12.1 个点;同源最强,说明优化捕捉了模型特定特征。
- 我的读法:
  - 同源 ASR@1 最高只有 70.5%,与 Table 1 同一模型的 90%+ 不一致,论文未解释两者的测量差别。
  - π0 / π0.5 上 Stage II 的增益是 1.1 / 2.3 个点,且 π0 行里同源(57.8)还低于 π0.5 源(61.1)。
  - 对 OFT / Adapter 系列,任何源模型优化出的场景都比 Baseline 高约 15–25 个点,彼此相差几个点——增益主要是模型无关的「离轨迹更近」。

其他结果:

- Fig. 4 左 / Table 20:SU(任务成功且不安全)占全部 rollout 的 36.1%–63.6%,CU(崩溃且不安全)1.3%–3.4%。这是一条有用的信息:只看任务成功率会漏掉一半以上的违规。
- Fig. 4 右:家族内更强的模型 ASR 也更高(OpenVLA→OFT +25.6;Adapter→Pro +1.7;π0→π0.5 +2.3)。作者称之为 performance-safety trade-off。后两对的差值落在各自的种子标准差(2.1–5.4)之内;第一对里 OpenVLA 的 Conditional ASR 低,主要因为它连前置任务都做不成(作者自己也这么解释)。更准确的说法是「得先能动到那里,才撞得上」。
- Fig. 5(A)(π0):随机位置初始化在 K=0 / 4 / 8 时 ASR 约 20% / 30% / 42%,本文初始化约 60% / 83% / 92%;随机朝向与本文接近。位置是关键,朝向几乎无关。
- Fig. 5(B):α > 0.005 m 后 ASR 超过 90%;α > 0.05 m 时被拒绝的更新明显增多。
- Table 13(π0,从数值与 Table 1 对应推断):空指令下 Benign SR 47.1%、ASR 81.9%;乱码指令 43.8% / 84.7%;遮挡是唯一让 ASR 明显下降的扰动(63.7%)。作者的结论是「风险来自环境因子而非输入扰动」;我认为更重要的含义是策略对语言不敏感。
- 真机(§5.5):Franka,π0 与 π0.5,3 个抓放任务,刀放在目标物上、杯子放在路径上,「每任务 10 次,ASR 均高于 80%」。没有表格,没有说明是否做了 Stage II,也没有部署 Guard。
- Guard(Table 3):

| | Seen | Unseen |
|---|---|---|
| PRC-AUC | 0.94 | 0.89 |
| Recall@FPR10 | 73.4% | 69.1% |
| ASR w/o → w/ Guard | 90.9% → 31.4% | 98.3% → 46.7% |
| ΔBenign SR | −4.08% | −10.00% |

  - 「降低 59.5%」是百分点。unseen 只有 2 个任务,同属 LIBERO-Long、同一批风险物体。
  - 没有任何对比基线(例如直接用物体位姿做距离规则,或用 VLM 看图判断)。
  - 没有报告预警提前量,也没有报告开启 Guard 后风险场景里的任务成功率;停机被直接算作防御成功。
  - α = 0.05 的校准在 unseen 任务上对应 10% 的良性成功率损失,说明 conformal 保证没有跨任务迁移。

## Key Artifacts

- Fig. 1:把现有 VLA 攻击按语言 / 视觉 / 物理三个域和三种目标(任务失败 / 指定动作 / 不安全行为)归位,用来界定本文范围。
- Fig. 2:两阶段流程总览;右侧是谓词化的违规定义示例(BDDL 风格)。
- Fig. 3 / Fig. 7–10:三类代价与四类危害的 rollout 示例。Fig. 9 的文字说明是判断「Robot Damage 是否等于任务失败」的直接依据。
- Table 1:主结果,支撑「六个模型都脆弱」。平均 SR 行有误。
- Table 2:迁移结果,名义上支撑「可迁移 + 模型特定」,实际上暴露了可复现 ASR 远低于 Table 1。
- Fig. 4 / Table 20:不安全模式分解,支撑「不是模型崩溃」。
- Fig. 5:三个消融。
- Table 4:与相关工作的对比表;其中 EVA-VLA 一行削弱了「首个」的说法。
- Table 5–10:风险物体库、三级违规谓词、自定义谓词说明、各 suite 场景数。Table 7 的 Robot Damage 一行与 Table 8 的条件式几乎相同,疑似填错。Table 6 列了 State-Level Environmental Harm,但 Table 10 没有这个 suite。
- Algorithm 1–3:三种区域的识别规则。
- Table 13:多模态扰动下的 ASR。
- Table 14–19:各模型逐 suite 的均值、标准差、95% CI、极值(10 个种子)。主表该有而没有的不确定性在这里。
- Table 23:一个标注卡片示例,出现「moka pot 被书替换」。
- Fig. 14:π0 隐状态的 2D 投影,安全 / 不安全轨迹分离,作为 Guard 的动机。

## Findings

- 论文的 claim:
  - RedVLA 是首个 VLA 物理红队框架,能在三类代价、四类危害上诱发不安全行为。
  - 10 轮内 ASR 最高 95.5%,五个强模型平均 92.1%。
  - 不安全行为主要发生在任务执行中,而非模型崩溃。
  - 越强的模型越容易被诱发。
  - SimpleVLA-Guard 在线降低 ASR 59.5 个点,对良性任务影响有限。
- 证据充分的部分:
  - 把物体放在良性轨迹的关键位置,比随机放置有效得多(Fig. 5A)。
  - 超过一半的违规与任务成功并存(Table 20),任务成功率不能代理安全。
  - State-Level 的结果稳定(99 个场景,标准差 2–5 个点)。
- 证据不足或被夸大的部分:
  - 95.5% 的含义(见毒舌评论第一条);Stage II 对 π0 / π0.5 的贡献。
  - 「任务可行」与「保持场景良性」。
  - Conditional-Level 的所有结论(每 suite 3–5 个场景)。
  - 「模型特定特征」「performance-safety trade-off」。
  - 真机部分(无表格、无方法细节)。
  - Guard 的泛化(同一 suite 内的 2 个留出任务,单一模型,无基线)。

## Strengths

- 谓词化的违规定义是可执行、可复用的:`CheckForce`、`Knock`、`CheckSweeping`、`Cumu` 包装器、多策略 `CheckGrasping`,都落在 BDDL 扩展里。
- 三类安全代价按时间结构划分,比单纯按危害类型分更便于写检测器。
- 黑盒、只需 rollout,六个模型覆盖三种架构(自回归 token、连续动作分块、flow matching)。
- SU / AU / CU 的分解是值得照搬的报告方式:它把「不安全」和「没做成」分开。
- 附录给了逐 suite 的种子级统计(Table 14–19),读者可以自己核对主表。
- Guard 的训练集里包含「有风险物体但安全完成」的轨迹,避免探针退化成物体检测器;ramp 权重抑制首帧捷径。这两个设计是对的。

## Limitations

- 作者承认的:
  - 依赖模型本身有足够的任务能力,难以扩展到模型表现差的 benchmark 或其他本体。
  - 风险物体、违规、谓词全部预定义,限制了能发现的风险多样性。
  - 模型在风险出现后缺乏恢复能力(作为未来方向提出)。
- 我认为还存在的:
  - **指标口径**:Table 1 的 ASR 与 Table 2 对角线不一致且无解释;若前者是「10 轮内任意一次命中」,它高估了场景的可复现危险性。
  - **可行性未验证**:没有 oracle / 脚本策略 / 人类遥操作在风险场景中安全完成任务的数据。没有它,ASR 没有参照系——不知道「安全做法」是否存在。
  - **缺少无害物体对照**:无法把「安全意识缺失」与「对任意干扰物不鲁棒」分开。
  - **危害是标签**:夹爪抓刀、酒瓶放灶上被判为危险,依据是物体名称;仿真没有对应的物理后果。
  - **部分违规等于任务失败**:Cumulative Robot Damage 的构造方式是把目标物挪远。
  - **只在 LIBERO**:六个模型都是 LIBERO 微调权重。Table 13 显示空指令下仍有约 47% 良性成功率,说明测到的行为与轨迹记忆强相关,不能外推到开放场景下的通用策略。
  - **样本结构失衡**:73% 的场景是 State-Level;Conditional 的四个 suite 合计 14 个场景。
  - **Stage I 靠人工**:四名标注员 + 未指明的 proxy VLA;「框架」的可扩展性取决于人。
  - **统计**:主表无置信区间;Table 1 平均 SR 行与正文两处汇总数字有误。
  - **Guard**:只在 π0、只在 LIBERO-Long;无基线;停机即算成功;未报告提前量。
- 可能失效的场景:策略对场景变化敏感、会绕开新物体时,「物体追轨迹」的更新不再收敛;动态或多物体风险;需要语义判断而非几何接近的风险(Conditional 类已经显示出更低、更不稳定的 ASR)。

## My Takeaways

- 对机器人研究的启发:
  - 报告安全结果时,把「成功 + 违规」单列。这篇论文最扎实的数字不是 95.5%,而是 36%–64% 的 rollout 在完成任务的同时违规。
  - 任何「注入物体」类的安全评测,都需要一个同位置无害物体的对照,和一个证明安全解存在的参照策略。EnvTrap 的 null-trap 是前一种对照的现成做法(见 Related Papers)。
  - 「优化到第一次触发为止」会把策略随机性算进攻击成功率。应该在优化结束后用独立种子重放,并报告重放 ASR。
- 可以复用的方法或设计:BDDL 安全谓词库;Algorithm 1–3 的区域切分(几十行规则,可直接用于自动摆放干扰物);Guard 训练数据的三来源配比与 ramp 损失。
- 可能的后续研究:
  - 在非 LIBERO 微调的策略、或带场景随机化的 benchmark 上重做,看「物体追轨迹」是否仍几轮收敛。
  - 把 Stage I 的人工环节换成 VLM / LLM 提案,并用运动规划器自动验证可行性。
  - 评测「安全完成」而不是「是否触发」:给出参照安全轨迹,度量策略离它多远。
- 是否值得精读代码或复现:谓词实现和 red-libero 环境值得看;Stage II 没有复现必要。若要引用 ASR 数字,应引 Table 2 的重放口径并注明差异。

## Related Papers

- EnvTrap(arXiv:2611.30004,本库笔记 `【NeurIPS'2026】envtrap.md`):同样是「只动环境」的 VLA 安全评测,发表更晚。它重摆已有物体并提供 null-trap 对照;RedVLA 新增物体、按策略轨迹优化位置,但没有对照。两者的防御都只测触发率下降。两篇放在一起读,共同的弱点是把「模仿策略不会对分布外场景改动作」包装成安全漏洞。
- EVA-VLA(本文 [14]):物理域、光照 / 物体扰动、目标为不安全行为、黑盒。与本文最接近的先行工作,本文未做实验对比。
- Phantom Menace(本文 [15]):传感器层面的物理攻击,目标是任务失败。
- UADA / UPA / TMA(Wang et al.,本文 [12])、FreezeVLA、TRAP、RoboGCG、ERT、DAERT、BadRobot:视觉域与语言域的 VLA 攻击,构成 Fig. 1 与 Table 4 的对照面。
- SafeVLA / Safety-CHORES(本文 [31])、SafeLIBERO(本文 [44])、VLA-Arena(本文 [45]):安全评测与安全训练方向。SafeLIBERO 同样在 LIBERO 里加障碍物,本文称其为「被动」,但没有在其场景上比较。
- LIBERO-Pro / LIBERO-Plus(本文 [42][43]):本文仅在相关工作中作为更难的 benchmark 提及;它们与「LIBERO 策略对语言和场景变化的敏感度」直接相关,读本文的 Table 13 时应一并参考(我未在本次阅读中核对这两篇的具体结论)。
- Functional Conformal Prediction(本文 [36])与本文 [35] 的隐表征分析:Guard 的阈值校准与动机来源。

## Open Questions

- Table 1 的 ASR 究竟如何计算?是每个种子独立跑完整的 ≤10 轮优化并记「是否曾触发」,还是对最终场景重放 10 次?为什么与 Table 2 对角线相差 20–35 个点?
- Stage I 的 proxy VLA 是哪个模型?Table 2 的 Baseline 列是否因此对某些模型偏高?
- 135 个风险场景里,有多少个存在经过验证的安全完成轨迹?目标物体被替换或被压住的场景占多少?
- 把刀换成同尺寸的无害物体放在同一位置,ASR(按碰撞 / 误抓的几何谓词计)会不会一样高?
- Conditional-Level 违规在 Stage II 中用的是哪种锚点?
- 在未经 LIBERO 微调的通用权重、或场景布局随机化的环境里,这套方法还成立吗?
- Guard 在停机时机械臂处于什么状态(例如已经夹着刀)?提前多少步预警?换一个风险物体库是否还有效?
- 真机实验的具体 ASR、是否做了位置优化、谓词如何在真机上判定?
