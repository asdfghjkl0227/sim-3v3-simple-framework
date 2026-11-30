# 稳定基线代码导览与新对话接手说明

> 2026-11-30 受压解围纠偏：仅NORMAL本方半场已有受压解围任务，球退后或逼近门口0.35m时提前刷新、重选现有出球方向，并仅在纠偏当帧把交接优势由0.6m降为0.2m；连续恶化刷新间隔0.75秒。只有向前/安全向边路的移动才重置解围窗口，规则真实活动计时不变。受压解围第二人先封线，压力解除立即恢复前插；对方半场与无压迫行为保持。283项容器内隔离测试通过；与修改前对照360个场景（每场景5帧），前场、无压迫本方半场和定位球输出全部一致。未构建部署或仿真，物理效果待验证。见 [大脚响应记录](docs/contact-reaction.md)。

> 2026-11-28 近身压迫响应：以用户回退的11.27.0为基线，2.5m压迫范围内且距球1m内先进入出脚分派，避免旧脱困排除；我方受压迫追球1m交接，其他仍0.9m。球无进展SDK首次刷新由4秒等待提前到2秒（绕球不清零），同帧补请求，4秒换位/8秒规则保护保留；请求不重置真实活动计时。269项容器内测试通过，核心流程已实测约2.02秒重试；最终补充测试/构建通过，未另开比赛；实际摆腿/触球反应尚未证明减半。见 [大脚响应记录](docs/contact-reaction.md)。

> 2026-11-27 按压迫切换射门：对手距球或出脚球员不超过2.5m时立即请求射门；无人逼抢且慢球时，首脚最多调整0.45秒，站到球后并将朝向对准门内既定目标（15°容差）。有人进入当帧结束调整；已开始的SDK任务/连续补射不重新准备。防守追球与解围保持原流程。259项隔离测试通过，真实出脚效果未仿真验证。见 [射门记录](docs/shot-priority.md)。

> 2026-11-27 防守专属追球更新：正常比赛我方半场远球锁定一名defend:chase球员。追赶绕过普通近身、侧退、转弯、加速度整形及站位/绕行/普通脱困，保留原最高指令上限2.0和规则几何；不在2m处提前启动SDK，0.9m内再接大脚。其余人守门/封线，旧传球与其他人的旧解围事件不抢占追球。受罚/倒地/失去状态可换人；无活动规则留8秒余量触发换位。252项隔离测试通过，实速和稳定性未仿真验证。见 [防守专属追球](docs/defensive-chase.md)。

> 2026-11-27 防守侧前方直接衔接更新：移除45°朝向等待与进入动作时取消旧SDK的步骤。侧前方0.9m内直接启动/更新踢球任务，由同一SDK任务调整方向并出脚；防守远处接近时不再额外偏到球后0.35m。保留1.0m迟滞、我方半场9.5大脚、对方半场脚下射门优先及连续补踢。239项隔离测试通过，真实转向出脚时序尚未仿真验证。见 [侧前方衔接记录](docs/recovery-side-shot.md)。

> 2026-11-27 已按用户要求撤销上一轮身体对抗，恢复射门优先版：盯球抢断、我方半场大脚及连续解围，对方半场脚下球优先射门和补射。接触避障例外、顶位分支和相关参数已移除，恢复普通机器人避障。238项隔离测试通过。

> 2026-11-27 射门优先更新：对方半场0.8m脚下球直接射门，已有射门请求后1.2m内保留补射；高于侧前方停步转身、绕球准备和未离脚传球。有效在途传球只允许接球人到脚下后转射门，避免旧传球人追回。原SDK任务连续更新，不因转身分支取消；长时间无进展仍换位。238项隔离测试通过，实际原地踏步与补射效果待仿真确认。见 [射门冲突与优先级](docs/shot-priority.md)。

> 2026-11-27 连续解围更新：解围请求后保留未完成状态，球仍在 2.5 m 内且未超过对方半场 0.5 m 时可立即衔接下一次 9.5 大脚；任务短暂结束也不退回普通 2 m 接近流程。队友更近仍可交接，停止/罚下/走位释放踢球时清除状态。230 项隔离测试通过，物理出脚和解围成功率待仿真确认。见 [解围记录](docs/clearance-priority.md)。

> 2026-11-27 当前优先策略：正常比赛球在我方半场时，门线/门将救险之后优先 9.5 大脚解围；取消旧传球锁定，不进入侧前方停步转身，已有 SDK 任务持续更新。接应者按实际安全出球方向及主罚接近线避让，挡线时先就近向侧面让开约 1.2 m，并约束后续走位不穿回通道。此前分区开球力度和我方半场接应距离倍率保留。224 项隔离测试通过；真实反应速度和出脚效果待仿真确认。见 [大脚优先与开球让路](docs/clearance-priority.md)。

> 2026-11-27 当前更新：我方半场边线球力度 4.0，对方半场及中线边线球 1.5，与对方禁区纵深横向对齐的边线球 1.3，中场开球 1.5。半场接应距离 1.6 倍保留。非我方控球（对方或无人控球）时侧前方 0.9 m 内停步转身，1.0 m 保持；同一处理者可退出旧 SDK 追球任务后原地转身一次，避免旧任务锁住底盘。216 项隔离测试通过，真实兜射动作待仿真确认。以下旧更新条目保留历史参数，以本条及当前索引为准。

> 2026-11-27 最新边线球接应更新：我方半场边线球的接应目标，以主罚当前位置为基准沿原接应方向拉远到 1.6 倍，力度保持 5.0；目标仍钳制在场内。按本次摆球点判断半场，对方半场、中线和其他重启的接应目标不变。211 项隔离测试及 16 个专项人工场景检查通过；实际接球效果待仿真确认。

> 2026-11-27 最新回防更新：球员来到球的左/右侧前方 1.3 m 内即可停步转身，朝向进入 45° 后请求兜射，无需横向完全对正；任务开始后保留 1.6 m 位置迟滞及处理者连续性。当前 211 项隔离测试通过，Studio 已构建新版；真实出脚尚未仿真验证。见 [回防兜射记录](docs/recovery-side-shot.md)。

> 2026-11-27 最新开球力度更新：门球最终出球路线畅通时 9.5、队友挡线或位置未知时 2.5；我方半场边线球 5.0（对方半场及中线 2.5）、角球 3.0、中场开球 2.0。对应类型跨 NORMAL 保留，READY 等新一轮准备时清除。该轮 202 项隔离测试通过；实现及验证见 [开球力度记录](docs/restart-power.md)。当前指纹与索引见附录 A～D。
>
> 此前的行走控制更新只修改 `utils/motion_control.py` 和参数说明，保留当时的战术及数值，当时 189 项隔离测试通过。证据见 [行走速度验证记录](docs/walk-speed-validation.md)。其余未注明更新的战术段落保留 2026-11-25 的历史描述，磁盘代码优先。

> 编写日期：2026-11-25（Asia/Shanghai）。本文依据本次实际读取的磁盘代码编写。
> 适用对象：Booster Champion 3V3 仿真足球项目 `sim-3v3-simple-framework`。
> 目的：恢复这一版本后，新对话先通过本文了解结构和当前行为，再只读本轮需要修改的函数。
> 本文记录实现，不承诺胜率，也不是完整赛事规则审查。本次没有运行策略、离线测试、构建、部署或仿真。

## 0. 新对话先读这里

### 0.1 阅读顺序

1. 先读项目根目录 `AGENTS.md`，按要求加载当前可用的 3v3 技能。
2. 读本文第 1～4 节，建立当前版本的整体认识。
3. 根据第 12 节的修改索引，只读对应章节和目标代码。
4. 需要查全部参数、函数位置或测试名称时，再展开文末附录。
5. 修改前核对版本；文档与代码不一致时，以当前磁盘代码为准，并更新受影响的文档。

**本文用于省去每次逐文件摸底；真正修改某个函数前，仍要读它的当前实现及必要调用点。** 不应根据文档直接覆盖尚未核对的代码。

### 0.2 本次版本范围

最初基线覆盖 23 个源码文件、15 个测试文件、158 个测试方法、292 个参数赋值。2026-11-30 当前清单已更新为 23 个源码文件、26 个测试文件、283 个测试方法、336 个参数定义；当前指纹和索引见附录。

记录时 Git HEAD 为 `5651a383f0ef2209b430a9b8c1a58a44e0277de4`，提交说明 `11.21.0`。开始整理前，Git 仅报告 `.booster-studio/project.json` 有本地改动，`src/` 和 `tests/` 未显示改动。本次保留原有 Studio 改动。

完整源码指纹、逐文件 SHA-256 与复核方法见附录 A。Git 提交号、`agent.toml` 的 `version=1.1.0` 和文档中的历史 V1/V7 等编号是不同概念，不要混用。

### 0.3 交给新对话的提示词

```text
当前项目恢复到了“稳定基线-2026-11-25”，请先读取 AGENTS.md，
再读取 CODEBASE_GUIDE.md 的第 0～4 节及与本轮目标有关的章节。
先核对当前版本，不沿用旧实验对话中的修改和战术结论。
按文档索引只查看相关代码；修改前核对目标函数和调用点。
本轮目标：……
每次修改后同步更新受影响的导览内容和版本指纹。
```

## 1. 当前版本速览

### 1.1 项目做什么

一个 Python Agent 集中控制本队三台机器人，在 Booster Studio 的 `football3v3` 场景运行。框架约 30 Hz 构造比赛快照并调用 `SoccerSimAgent.play(context, players, store)`。

分工可概括为：`main.py` 决定当前阶段及动作入口，`tactics.py` 决定正常比赛的全队意图，`player.py` 把意图变成行走或持续踢球命令，`utils/` 提供规则几何、预测、避障和速度整形，`framework/` 对接平台。

### 1.2 这一版实际生效的打法

- 正常比赛统一使用 `TeamTactics.plan()`；不是原始模板里简单的“最近者 attack，其余 guard/support”。
- 保留一个球门保护者，从其余球员中选择处理球的人；门将明显更适合近门解围时可以出击，由别人补球门。
- 处理者按预测拦截成本和迟滞选出；接近球或已启动踢球任务时，尽量维持 SDK 持续任务。
- 正常打法不因比分领先、球进入本方半场或旧反抢计时结束而全队退守。`plan()` 将 `mode` 设为 `possession`。
- 对方控制球时，一人主动争抢，另一名非门将球员压迫预计出球点；我方推进时，第三人向前侧翼接应。本方半场受压解围未完成时第二人先封线，压力解除立即恢复侧翼前插。
- 门线救险和本方禁区解围优先于普通传球、射门和前插。
- 我方半场正常活球优先 9.5 大脚解围，不先停步转身；对方半场非我方控球时保留0.9m侧前方直接踢球，不先完成原地转身。保持门将保护及独占出脚权。
- 有传球计划、离脚观测、接球专用动作和接球确认；这些是位置估计，不是官方触球记录。
- 我方开球采用低力度前斜推，接应者在己方半场、中圈外准备，另一人保护后场；当前等待接应者的参数为 0 秒。
- READY 目标是 `(-5.8,0)`、`(-2.3,0)`、`(-3.8,0)`，通过最小总走位分配，不依赖本轮主罚方字段。
- 我方角球有单独的主罚通道让路逻辑；对方开球在中路布置纵深两层。
- SET、暂停、罚下、缺失裁判信息等闸门优先于战术；近门救险也不能绕过这些闸门。

### 1.3 最容易被旧注释误导的地方

| 看到的内容 | 当前实际含义 |
| --- | --- |
| `main.py` 顶部或 `_act_normal()` 注释写最近者进攻 | 正常比赛已经调用 `TeamTactics.plan()`，最近距离选择主要仍用于重启主罚候选 |
| `Player.attack/guard/support/take_kickoff` 还在 | 方法保留，但当前主比赛流程不按这组原始接口分工 |
| 历史文档写领先两球收缩、失球 0.8 秒后回撤 | 当前 `plan()` 已改为持续主动争球，不能把历史描述当当前行为 |
| `_restart_pressure()`、`_loose_ball_race()` 有实现 | 当前 `plan()` 未调用它们；不能仅靠修改它们改变正常比赛 |
| `_marking()` 每帧被调用 | 当前保存了盯人归属，但返回的盯人意图没有并入最终结果 |
| 存在 `GLOBAL_PATH_LOOKAHEAD_M` | 当前 `_path_waypoint()` 选择最远可直达路径点，没有使用这个参数 |
| 存在“射门资格”距离闸门 | 当前只跟踪重启原点和距离，没有记录已触球机器人的人数 |
| `src/__init__.py` 提到 `src/soccer/` | 旧说明残留；当前平台代码在 `src/framework/` |

## 2. 文件地图与可修改边界

```text
项目根目录
├─ AGENTS.md                         AI 修改项目的约束与工作方式
├─ CODEBASE_GUIDE.md                 本文：当前版本导览、修改索引与指纹
├─ README.md                        Studio 使用步骤，内容较简略
├─ agent.toml                       Agent 身份与 src/main.py:SoccerSimAgent 入口
├─ build.toml                       打包依赖及目标平台
├─ .booster-studio/project.json      场景和虚拟机器人选择
├─ src/
│  ├─ __init__.py                    包标记
│  ├─ main.py                        比赛阶段、跨帧总状态、重启及 READY 行为
│  ├─ tactics.py                     正常比赛全队规划，输出 Intent
│  ├─ player.py                      单机器人状态、动作、导航和安全出口
│  ├─ param.py                       336 个集中参数
│  ├─ evaluation.py                  事件和奖励账本
│  ├─ utils/
│  │  ├─ __init__.py                 几何和障碍工具的导出
│  │  ├─ geom.py                     距离、角度、球门和场地坐标
│  │  ├─ rules.py                    目标/路径/速度约束和安全轻推方向
│  │  ├─ obstacles.py                圆形障碍、球门结构及旧单障碍绕行
│  │  ├─ path_planner.py             八邻域 A* 栅格寻路
│  │  ├─ ball_motion.py              球速、阻力、预测、拦截和力度估算
│  │  └─ motion_control.py           行走速度包络与加速度整形
│  └─ framework/                    平台层，只读了解，不修改
│     ├─ __init__.py                 不主动导入 SDK/ROS
│     ├─ types.py                    Context、裁判状态、机器人等数据契约
│     ├─ config.py                   队伍身份、机器人名称、刷新率与过期阈值
│     ├─ agent.py                    Agent 生命周期和平台注入
│     ├─ runtime.py                  主循环、Context 构造和异常停车
│     ├─ ros_source.py               平台广播接收、WorldSnapshot 和时间戳
│     ├─ robot_backend.py            SDK 控制、持续踢球及异步慢操作
│     ├─ game_codec.py               裁判 JSON 解码
│     ├─ debugdraw.py                调试图形发布
│     └─ log_publisher.py            Python 日志发布
├─ tests/                           26 个假后端测试文件，见第 11 节
├─ docs/                            平台接口文档及历史调试记录
├─ res/logo.png                     Agent 图标
└─ build/*.agent                    现有构建产物，不是策略源码
```

策略、个人技能、参数和工具层可以按需修改。保持 `class SoccerSimAgent(SoccerAgentMixin, AgentBase)`、`player_class`、`init_store`、`play` 入口形式；不修改 `src/framework/`，不让策略自行连接开发管理接口或新增非公开观测源。

## 3. 一帧的调用链与数据

```mermaid
flowchart TD
    A[平台广播与机器人 SDK 状态] --> B[RosContextSource / RobotBackend]
    B --> C[SoccerRuntime 构造 Context 并过滤过期数据]
    C --> D[更新每个 Player.context]
    D --> E[SoccerSimAgent.play]
    E --> F[阶段判定、球路/事件更新、规则配置]
    F --> G[停止/罚下/缺位姿/倒地/脱困过滤]
    G --> H{比赛阶段}
    H -->|NORMAL| I[TeamTactics.plan 输出每人 Intent]
    H -->|READY / 开球 / 定位球| J[main 中对应阶段动作]
    H -->|STOPPED| K[所有人停止]
    I --> L[Player 执行动作]
    J --> L
    L --> M[规则检查 / 导航 / 行走整形 / 坐标转换]
    M --> N[RobotBackend 下发速度或持续踢球]
```

### 3.1 数据的三个生命周期

| 对象 | 生命周期 | 内容和使用方式 |
| --- | --- | --- |
| `Context` | 每帧重新构造 | 比赛、球、双方机器人、场地、`now/dt/team_id`；按只读快照使用 |
| `store` | `init_store()` 初始化后跨帧保留 | `SimpleNamespace`，用属性读写；保存阶段、重启、全队规划和观测模型 |
| `Player` | 运行时长期复用 | 每人自己的踢球、起身、速度、路径、卡住、解围瞄准等状态；每帧更换 `context` |

`now` 来自框架单调时钟，用于采样和动作连续性，不是裁判放行依据。罚下是否结束、重启是否开放、比赛是否开始，都看 `context.game`。

### 3.2 坐标、空值和新鲜度

- 策略和工具使用本队场地视角：`+x` 指向对方，`-x` 指向己方，中心为 `(0,0)`。平台输入已经转换，不再手动镜像。
- `Player.walk_to()` 等接受场地坐标；`Player.set_velocity(vx,vy,vyaw)` 接受机体坐标速度。
- `Player.kick()` 接受场地方向，内部转换为机体方向，并把球相对位置转换后交给后端。
- 当前默认场地长 14 m、宽 9 m、球门宽 2.6 m，中圈半径 1.5 m。
- 球超过 1.5 s 未更新会变成 `None`；机器人位置超过 2 s 未更新，保留 `RobotState` 但 `pose=None`；裁判信息超过 2 s 未更新会变成 `None`。
- `is_kicking` 表示本地持续任务标记，不代表已经触球或已经射门；动作标签也不是物理完成反馈。

## 4. `src/main.py`：比赛总控

### 4.1 阶段判定

`Phase` 是策略阶段，和裁判的 `GameState` 不同。

| 顺序 | `get_phase()` 条件 | 输出 |
| --- | --- | --- |
| 1 | 没有裁判状态，或 `game.stopped=True` | `STOPPED` |
| 2 | 裁判是 READY | `READY` |
| 3 | PLAYING，定位球类型非 NONE，但主罚方未知 255 | `STOPPED` |
| 4 | PLAYING，定位球类型非 NONE 且主罚方已知 | `OUR_SET_PLAY` / `OPP_SET_PLAY` |
| 5 | PLAYING，`secondary_time>0` 且主罚方已知 | `OUR_KICKOFF` / `OPP_KICKOFF` |
| 6 | 其余 PLAYING | `NORMAL` |
| 7 | INITIAL / SET / FINISHED 等其余状态 | `STOPPED` |

`get_set_play_type()` 只读定位球类型，不判断哪方主罚。直接/间接任意球、点球、界外球、球门球和角球均有枚举；当前只有我方角球有专用战术分支，其他我方定位球走通用重启。

### 4.2 `init_store()` 保存的状态

| 字段组 | 字段 | 作用 |
| --- | --- | --- |
| 阶段 | `prev_phase`, `cur_phase` | 检测阶段切换 |
| 重启原点 | `restart_key`, `restart_origin`, `shot_origin`, `shot_set_play` | 识别一次重启，保留摆球点、己方重启类型及后续距离限制 |
| 主罚与接应 | `kickoff_taker`, `kickoff_receiver`, `kickoff_side` | 锁定人选和出球侧，减少每帧互换 |
| 开球动作 | `kickoff_prepare_at`, `kickoff_committed` | 接应准备和轻推启动状态 |
| 开球日志 | `kickoff_audit_until`, `kickoff_audit_at` | 记录放行后的球运动和距离，不作为裁判证据 |
| 角球 | `corner_robot1_locked` | 角球通道被挡后锁定可用的 1 号主罚候选 |
| 总体模型 | `ball_motion`, `tactics`, `evaluation` | 三个跨帧对象；账本注入战术和 Player |
| 可用球员 | `penalized_ids`, `active_ids` | 识别返场和可行动集合变化，清理旧任务 |
| READY | `ready_targets` | 锁定准备站位 |
| 其他 | `last_audit`, `normal_attacker` | 周期日志；`normal_attacker` 是保留字段，当前正常处理者由战术层记录 |

### 4.3 `play()` 的实际执行顺序

1. 更新阶段、事件账本和球路模型。
2. `_update_restart()` 记录或清理重启原点，`_configure_rules()` 配置每个人本帧的权限和禁圈。
3. 识别罚下解除、阶段变化；需要时取消持续踢球、清理导航和传球计划。
4. 特例：我方开球刚切到 NORMAL，主罚仍可用且正在踢球时，保留其连续任务。
5. 绘制球、距离和阶段信息。
6. 先按STOPPED/罚下/缺位姿/起身/模式过滤就绪球员，再锁定防守追球人。追球人只执行8秒无活动规则保护；其他人沿用普通脱困。
7. 可用集合变化时清理传球计划和处理者；需要时重新选择可用主罚并重配规则。
8. 调用当前阶段动作，给可用球员分配动作。
9. 最后统一绘制所有人的状态，并按间隔输出 `AUDIT` 和开球飞行日志。

`recover_inactivity()` 对普通活球和我方重启使用主动换位模式；NORMAL 中的 `cover:goal` 等球门保护动作跳过普通脱困，由 `defend_goal()` 管理门线横移。

### 4.4 阶段动作与辅助函数

| 函数 | 当前实现与修改入口 |
| --- | --- |
| `_act_normal()` | 调用 `tactics.plan()`；把接球、踢球、侧前方直接衔接兜射、守门、回撤、普通站位意图分别交给 Player |
| `_restart_receive_target()` | 复用安全出球方向，接应者避开球、主罚接近线和向场边延伸的出球线；挡线时优先局部侧移 1.2 m，给行走增加通道禁圈 |
| `_act_our_kickoff()` | 根据队友到接应点的距离和对手到预计落点的距离选择接应者及侧别；锁定后低力度前斜推 |
| `_act_our_restart()` | 唯一主罚直接请求 SDK 踢球；非门将队友侧前方接应，我方半场边线球保持 1.6 倍距离，再避开实际出球及主罚接近通道；其余球员保护球门。力度与最终方向仍由 `Player.kick()` 处理 |
| `_act_our_set_play()` | 角球去 `_act_our_corner()`，其余定位球去通用重启 |
| `_restart_taker()` | 尽量保留可用主罚；角球通道被队友挡住时尝试锁定可用 1 号；不可用时仍由其他人接替 |
| `_act_our_corner()` | 主罚持续接近；其余人避开主罚到球的整条通道、球旁和已分配的支援点，阻挡者短距离侧向让路 |
| `_act_opp_kickoff()` / `_act_opp_set_play()` | 都调用 `_wait_restart()` |
| `_wait_restart()` | 一人保护球门，另外两人选择封线点；对方开球固定中路前后两层，其他定位球按球门方向生成前后封线 |
| `_act_ready()` | 初次按总路程最小化分配三个准备点并锁定；后加入者补合法空位；直接寻路到最终点，远途朝路线走 |
| `_update_restart()` | INITIAL/READY/FINISHED 清除重启记忆；重启身份变化或从 STOPPED 进入重启时重建；NORMAL 保留射门原点 |
| `_configure_rules()` | 配置 `rule_can_kick/rule_own_half/rule_discs/rule_shot_origin/rule_restart_type`，同时注入球路和账本 |
| `_select_closest_attacker()` | 距球排序加偏好迟滞；当前主要是重启选人工具，不是 NORMAL 的完整分工 |
| `_player_dist_to_ball()` / `_fallen_time_cost()` | 算带倒地惩罚的距离；主流程已经先过滤不可行动球员 |
| `_clear_normal_sticky()` | 清空保留的 `normal_attacker` 字段 |
| `_draw_teammate_marker()` | 红色标记；踢球时画方块并追加 `[KICK]`，其他时候画球体 |
| `_analyze_and_draw()` | 画球当前位置，以及双方各机器人到球的距离 |

### 4.5 规则配置的具体含义

- 默认每帧清空旧禁圈、`ball_access` 和 `kickoff_pass_direction`。
- READY 和双方开球要求己方半场；READY 全员中圈外，我方开球只放主罚进入中圈。
- 对方重启同时对本次摆球点和当前球位添加半径 1.9 m 的禁圈。
- NORMAL 可以踢球；我方重启仅已知摆球点的唯一主罚可以踢球。
- `shot_origin` 和己方重启的 `shot_set_play` 不因阶段变成 NORMAL 就清除；INITIAL、READY、FINISHED 或新一次重启时重置。
- 从对方重启进入 NORMAL 时设置战术压迫状态，但当前 `plan()` 没有调用旧的专门压迫分派函数，详见第 5 节。

## 5. `src/tactics.py`：正常比赛的全队规划

### 5.1 输入输出

`TeamTactics.plan(context, players, motion)` 接收已过滤的可行动球员和球路模型，返回 `{球员id: Intent}`。它不直接下发SDK命令。防守追球先由prepare_defensive_chase锁定，并可直接返回专属追球/守门/封线分工，后续普通传射与角色逻辑不会覆盖。

`Intent` 是不可变的数据对象：`role` 是标签，`target` 是走位/拦截点，`kick_target` 有值代表处理球意图，`power` 是请求力度，`receive=True` 代表接应或拦截动作。

`PassPlan` 记录 `passer/receiver/target/power/origin/launched/until/boundary`。它是跨帧传球计划，不是已经发生传球的官方记录。

### 5.2 当前 `plan()` 的优先顺序

1. 更新队友速度与球权估计。若存在专属防守追球，先返回追球人加其余守门/封线意图；否则按脚下射门、近球解围、连续补踢及普通流程处理。
2. 保留上帧可用的球门保护者，否则选离己方球门最近的人。
3. 判断高速来球是否会经过己方门前，以及门将是否适合近身出击。
4. 默认从非门将球员选处理者；允许近门出击或只有一人时，把门将纳入候选。
5. 对方半场脚下射门、门线危险或我方半场解围时按距离带迟滞选处理者；其他时候按球路拦截成本选择。
6. 门将明显更近且满足出击条件时接管，另一个剩余球员补保护位。
7. 仅在对方半场、没有脚下射门/补射机会且非我方控球时检查非门将侧前方机会；同一处理者直接更新旧SDK任务的方向和力度，不取消任务、不先等待转向；已进入的侧前方动作继续保持。不同球员接管仍保护近球 SDK 任务及脚边处理者，新人须近超过 0.6 m。再更新盯人归属；当前不使用 `_marking()` 返回的动作。
8. 决定处理者动作：门线解围 → 门将禁区解围 → 我方半场大脚解围 → 对方半场脚下射门/补射 → 侧前方直接衔接兜射 → 已离脚传球迎接 → 开球跟进 → 对方控球争抢 → 普通处理球。
9. 给保护者分配 `cover:goal`；其他人危险或本方半场处理者受压解围时封线，即使球权估计为ours/loose也不提前前插；压力解除即恢复原侧翼接应。
10. 有效传球计划最后覆盖指定接球人的站位，保持唯一的接球责任。

### 5.3 当前生效的主要函数

| 函数 | 实现 |
| --- | --- |
| `distance()` / `point_of()` | 二维距离、从 Player 取坐标的小工具 |
| `lane_clearance()` | 求机器人到起终点线段范围内球路的最小垂距；不等于完整动态碰撞预测 |
| `reset()` | 清理阶段相关角色、传球、瞄准、球权、开球、速度和盯人记忆 |
| `_update_possession()` | 按双方距球最近距离和 0.35 m 优势估计 ours/theirs/loose，短期模糊时保持；失球清传球但保留处理者候选 |
| `start_kickoff_followup()` | 官方切回 NORMAL 后设置 4 秒连续跟进状态，记录主罚和接应者；当前不强制远处接应者接管 |
| `start_opponent_restart_pressure()` | 官方解除重启后设置压迫截止时间与对方开球标记；不负责放开规则 |
| `_choose_attacker()` | 对预测球位估计到达成本，加绕路惩罚；用 0.45 秒成本余量和短角色保持减少互换；传球离脚前锁传球人、离脚后锁接球人 |
| `_update_teammate_velocity()` | 位置差分估队友速度、限幅并滤波，为传球提前量提供输入 |
| `_update_pass()` | 超时、队员不可用、对方控球、球路被堵/偏离/越过时取消；按位移、球速、方向判离脚并延长接应窗口 |
| `_goal_target()` | 距对方门中心至少 4 m 时瞄中央；更近时在中央和左右空侧中选更空路线，并保持短期瞄准 |
| `_pass_option()` | 检查接应到位、边线向内、对手间距、传距、静态球路、禁区风险及对手动态截球；用收益、推进、距离等评分 |
| `_start_pass()` | 建立未离脚计划并输出 `TACTIC pass_plan` |
| `_receive_target()` | 使用运动球拦截点；快球在速度方向下游偏置 0.25 m 后投影为合法点 |
| `_ball_intent()` | 本方禁区先解围；延续未离脚传球；边线优先可靠内场传球，否则短斜送；近球优先射门，远处考虑传球或推进 |
| `_marking()` | 最小化总盯人走位并加换人代价，处理者对应持球对手；保存 `mark_assignments`，返回值当前未分派 |
| `_keeper_target()` | 门线前默认 0.5 m；慢球近门可前移到 0.8 m 封角；优先按来球轨迹预测 y，再退化为球门连线 |
| `_cover_target()` | 根据球和对手生成第二保护点，与门将保持纵深和横向间距；当前用于门线危险时第三人的补位 |
| `_tackle_intent()` | 2 m 内或仍在持续任务的退出距离内请求踢球争抢；远处去预测点迎球 |
| `_choose_tackler()` | 按距球选择并保持原人选，普通交接优势0.6m；仅本方半场受压解围恶化/停滞纠偏当帧降为0.2m，候选资格及门将出击闸门不变 |

### 5.4 保留但未接入当前主分派的方法

| 方法或字段 | 已有能力 | 当前状态 |
| --- | --- | --- |
| `_loose_ball_race()` | 比较双方运动球到达时间，要求比对手早 0.15 秒 | `plan()` 不调用；个别测试直接调用 |
| `_loose_clear_target()` | 按空旷程度选向前/侧向解围目标 | `plan()` 不调用 |
| `_restart_pressure()` | 对方重启放行后的专用一压一补 | `plan()` 不调用 |
| `_kickoff_central_defense()` | 专门处理对方开球直球穿透 | 仅旧 `_restart_pressure()` 调用，当前正常主链没有进入 |
| `score_margin()` | 计算本队比分差 | 当前规划不使用 |
| `_protect_lead()` | 当前直接返回 False | 当前规划也不使用 |
| `counterpress_until/transition_active` | 失球状态仍更新 | `plan()` 不据旧反抢截止时间强制回撤 |
| `opponent_restart_press_until/opponent_kickoff_defense` | 官方阶段切换时仍设置 | 当前主分派不按这些字段进入专用压迫函数 |
| `kickoff_receiver_id` | 记录开球接应人 | 当前未据此强制指定正常处理者 |
| `last_passer/run_until` | 传球后更新 | `last_passer` 影响回传评分，`run_until` 当前不控制专门跑动分支 |

以后想恢复某项旧战术，先决定是否接入 `plan()`，再调整函数和参数。仅修改这些保留函数可能不会改变实赛动作。

### 5.5 传球的状态链

```text
选出可靠接应者
  → 建立 pass_plan，传球人保持处理权，接球人 receive:ready
  → 观测球沿计划方向移动且速度足够
  → launched=True，处理权转给接球人，receive:intercept
  → 接球人形成稳定位置控制估计，距离和球速符合条件
  → 清除计划，下帧恢复普通传/射选择
```

超时、球权被对方取得、角色缺失、未出球路线被堵、球偏离或越过落点都会使计划取消。取消不是官方犯规判定。

### 5.6 主要动作标签

| 标签 | 含义 |
| --- | --- |
| `shoot` / `advance` | 朝射门目标处理球；`advance` 当前也请求 `SHOT_POWER`，不是必然轻推 |
| `pass` / `boundary:pass` | 普通或边线传球 |
| `boundary:save` | 无可靠接应时向同侧内场送球 |
| `receive:ready` / `receive:intercept` | 准备接应 / 来球迎接 |
| `press:tackle` / `press:approach` | 近球持续争抢 / 远处迎球 |
| `kickoff:contest` | 我方开球官方开放后的继续争球 |
| `goal:clear` / `penalty:clear` | 门线救险 / 本方禁区解围 |
| `defend:chase` | 我方半场远球专属追赶；锁定人选，其他人守门/封线，0.9m内交接大脚 |
| `home:clear` | 我方半场优先大脚解围；近球直接请求 9.5，不先取消任务转身；未解出且仍在2.5m内可衔接下一次 |
| `recover:side_shot` | 侧前方直接请求持续踢球，力度6.5；不要求先转向到指定角度 |
| `cover:goal` | 保护射门通道；在 main 中禁止其自行另开解围任务 |
| `press:outlet` / `triangle:wing` | 压迫出球线路 / 向前侧翼接应 |
| `transition:recover` / `defend:quarter` | main 仍能执行的旧意图标签，当前 `plan()` 不生成 |

## 6. `src/player.py`：单机器人执行层

### 6.1 状态读取与底盘出口

| 接口 | 作用与注意点 |
| --- | --- |
| `pose` | 从当前 `context.teammates` 取自己的位置；可为空 |
| `mode/fall_down_state` | 优先从后端缓存读；无后端时使用本地调试字段 |
| `is_fallen` | 倒地状态既不是 None 也不是 normal 时为 True；未知状态还需 `ensure_ready()` 处理 |
| `penalty/is_penalized` | 读官方队伍球员罚下状态，任何非 NONE 都视为不可行动 |
| `is_kicking` | 本地持续任务标记，不是触球反馈 |
| `_motion_allowed()` | 有裁判、未暂停、未罚下且处于 READY/PLAYING 才允许运动 |
| `set_velocity()` | 普通动作整形与近身限速后检查规则；defend:chase只保留原最高线/角速度和规则几何，记录后直接发后端 |
| `stop()` | 先取消踢球，再发零速度；明确停止不走缓停 |
| `face_to()` / `_angular()` | 原地朝向控制及转向 P 控制限幅 |

### 6.2 `kick()` 的完整职责

`kick()` 启动或更新一个持续控制任务。SDK 自己接近球、调整姿态、尝试出脚；期间后端忽略普通速度命令。反复 `walk_to()` 会取消任务，因此角色稳定性非常重要。

执行顺序：

1. 检查运动许可、PLAYING、`rule_can_kick`、倒地/恢复状态、起身稳定等待及对方重启。
2. 检查球存在、球员位置、禁圈、普通边界或活球救险边界。
3. 位置不合法时尝试回场，无法找到合法点则停止；主罚另检查中线余量。
4. 门线危险时可把目标改为解围，但后面的重启限制仍然有效。
5. 球距 `rule_shot_origin` 不超过 0.85 m 时，覆盖原方向，保留不直指两侧球门的出球方向限制。
6. 没有显式方向时调用 `plan_kick()`，再转换球坐标与方向到机体坐标。
7. 重启距离限制仍有效或官方仍在执行我方重启时，由 `_restart_power()` 按类型确定力度：门球通道无队友时 9.5，否则 2.5；我方半场边线球 4.0，对方半场及中线 1.5，对方禁区纵深对应边线 1.3；角球 3.0、中场开球 1.5，其他类型保持 1.0。沿最终方向检查球到场边整段通道（半宽 0.75 m）；不忽略倒地队友，位置未知时不使用 9.5。
8. 力度钳制到 `[1,10]`，记录请求观测，启动/更新后端任务；近球时给事件账本登记请求。

**实现边界：当前没有官方触球身份和两人触球状态。** 距离闸门只能说明这份代码实施了距离约束，不能据此认定已满足当前赛事全部定位球得分条件；完整要求以已加载的当前赛事技能为准。这里仅记录现状，没有改策略。

| 相关方法 | 实现 |
| --- | --- |
| `release_kick()` | 清本地标记和速度记忆，调用后端取消持续任务 |
| `_restart_power()` | 按当前或跨帧保存的重启类型定力度；门球用最终球路检查队友挡线 |
| `plan_kick()` | 默认瞄对方门中心，前后场分别取默认力度；这两个默认当前都为 5 |
| `_goal_target_for_direction()` | 把方向投到对方门线，仅供目标可视化 |
| `_in_backfield()` | 当前按 `ball.x<0` 判断后场 |
| `_draw_kick_target()` | 紫色 X 显示默认踢球目标 |
| `kick_can_score()` | 判断直线方向是否穿过对方门宽，不判断遮挡、力度、规则或真实进球；当前主要供测试使用 |

### 6.3 起身与模式切换

`ensure_ready()` 是单机器人准备状态机：

- 不允许运动时停止，不启动起身或切模式。
- 观察到 `getting_up` 后持续等待，不反复起身、不抢发 walk。
- 仅 SDK 明确报告可恢复且状态是 falling/fallen 时提交起身；重试有节流。
- 恢复中状态短暂丢失时继续等；确认 normal 后清旧导航，再给行走软启动和短出脚等待。
- 未处于 walk 时请求 walk；模式尚未就绪的球员不参与战术分配。

`request_mode()` 在策略侧节流重复请求；`get_up()` 仅把允许的起身请求交给后端。这些方法不等待慢任务完成。

重要现状：平台后端在 walk 模式下把倒地缓存设为 normal，且跳过倒地查询；若实际倒地没有伴随模式变化，策略可能收不到倒地信号。此项位于禁止修改的平台层，不能仅调起身参数就宣称解决。

### 6.4 行走、寻路与脱困

`walk_to(target, face=..., avoid_ball=..., avoid_robots=..., ball_access=...)` 是主要导航入口，返回是否到达。

1. 取消旧踢球；根据官方阶段决定本次是否允许接触活球边缘。
2. 投影目标到合法区域，收集球、机器人、球门结构和规则禁圈。
3. `_navigation_target()` 检测无进展并临时改道；绕路状态也供战术选择代价使用。
4. 若重摆球后已在禁圈内，优先计算可退离速度，避免一直站着等路径。
5. 可直达时直走；被挡时默认 A*；无路径或关闭 A* 时使用局部方向扫描。
6. `_path_waypoint()` 选可见且可直达的路径点，避免追身后栅格点或切穿障碍。
7. 计算平移/转向，最终交给 `set_velocity()` 再检查规则。

| 方法 | 实现 |
| --- | --- |
| `reset_navigation()` | 清旧路径、活动、解围瞄准和速度记忆；阶段变化/返场/恢复时使用 |
| `_navigation_target()` | 无进展 0.8 秒后扫描替代方向，临时点保持 0.9 秒；打上 `routing_blocked_until` |
| `_plan_heading()` | 从目标方向向两侧扫描，奇偶号选择先试侧，优先够空且偏角小的方向 |
| `_heading_clearance()` | 只计前方射线障碍，避免身后障碍把所有候选都判堵 |
| `_behind_ball()` | 计算球相对目标方向后方的站位 |
| `recover_inactivity()` | 普通移动1.6秒、踢球任务4秒换位；受压近身2秒无有效进展单次刷新，本方半场解围球退后/逼近门口0.35m可提前纠偏（间隔0.75秒）。解围球向后/向门口移动不重置出脚预算；规则真实活动计时不变 |
| `wait_away()` | 添加以球为中心 3.6 m 的等待禁圈，投影目标后整段走位也避让 |

`recover_inactivity(emergency=True)` 选择短距离主动换位，允许其他队友接手；非主动模式才使用远离球的等待点。不是每种卡住都直接退到 3.6 m 外。

### 6.5 当前比赛常用的高层动作

| 方法 | 实现 |
| --- | --- |
| `play_ball(intercept,target,power)` | 远处快球迎预测点；防守大脚/抢断的远处慢球直接接近拦截点，不额外绕球后；近球或已有持续任务交给kick |
| `clearance_target()` | 在对方前场中央和两侧候选中，按对手及队友球路净空选解围方向；短期保持瞄准，明显堵塞再切换 |
| `defend_goal(target,allow_clear=...)` | 不避开来球，优先封射门线路；可选近身解围；main 正常守门传 False，防止出现第二个踢球者 |
| `chase_defensively()` | 锁定球的当前位置，发最高2.0线速度方向请求并同时转向；不走普通导航、站位到点减速或2m提前SDK流程，0.9m才交接大脚 |
| `shot_priority_ready()` | 正常PLAYING对方半场，首次0.8m内、已有射门请求后1.2m内优先分配射门；无人逼抢首脚可短调，不作为官方触球证据 |
| `_shot_under_pressure()` / `_prepare_unpressured_shot()` | 对手距球或球员≤2.5m跳过准备；否则慢球允许≤0.45秒调整站位及朝向，15°内视为对准；已开始的SDK与补射不重新准备 |
| `clearance_followup_ready()` | 已发出解围请求且未释放，球距不超过2.5m、x不超过0.5时保留机会；受正常PLAYING及安全闸门约束 |
| `recovery_side_ready()` | 沿球到己方球门方向判断侧前方；0.9 m 进入、1.0 m 保持，球线允许 0.2 m 余量，首次侧向偏移至少 0.25 m |
| `turn_and_clear()` | 名称保留；侧前方直接启动/更新踢球任务，不先face_to、不取消旧任务、没有45°门槛 |
| `recover_position()` | 远途先转到路线方向前进，接近位置再朝球，避免长期倒退；当前保留接口 |
| `receive_ball(target,incoming=...)` | 准备接应时避球，实际来球时迎球；不因为慢球到脚边就自行再踢走 |
| `move_to_position()` | 普通站位，远处朝路线、近处朝球，避球和机器人 |

`defend_goal()` 有独立的门线无活动处理：球近身且长期未移动时，在门线附近横移约 0.35 m；来球射门时不因普通脱困离开线路。

### 6.6 原始/辅助接口

| 方法 | 当前用途 |
| --- | --- |
| `attack()` | 旧追球射门方法，2 m 进入、2.5 m 退出踢球迟滞；当前 NORMAL 不直接调用 |
| `guard()` | 旧小禁区附近等待，最终走 `wait_away()`；不是当前动态门将主入口 |
| `support()` | 旧球到己方门连线后方支援，最终走 `wait_away()`；不是当前第三人前插逻辑 |
| `take_kickoff()` | 直达中心附近、停步转向、持续开球三个阶段；实际中场开球力度为 2.0 |
| `block_path_projection()` | 求自己到“指定对手→球”线段的垂足和参数；当前主战术未调用 |

`_block_pressing/_guard_threatened/_goal_line_push/_support_*` 等部分成员是保留状态，不应因字段存在就推断有对应战术在执行。

## 7. `src/param.py`：集中调参

参数按力度、运动、重启、规则、障碍、寻路、球模型、战术、传接球、恢复和账本分组。完整参数定义、原始表达式、源码行号和直接引用模块见附录 B。

### 7.1 常用且影响当前主流程的参数

| 类别 | 当前关键值 | 主要影响位置 |
| --- | --- | --- |
| 射门力度 | `SHOT_POWER=8.5`；默认旧接口力度 5；上限 10 | `tactics._ball_intent`、`Player.play_ball/kick` |
| 进入持续任务 | `BALL_KICK_ENGAGE_M=2.0`，`KICK_EXIT_M=2.5` | 争抢/处理球的连续控制 |
| 移动 | `MAX_LINEAR=2.0`，`MAX_ANGULAR=2.0`，到达距离 0.15 | 速度指令上限，不等于真实机器人速度 |
| 运动整形 | 侧移 0.85、后退 0.8、近身 0.6 m/s；平移加速度 2.5 | `WalkCommand` 和近身限速 |
| 重启避让 | `OPPONENT_RESTART_AVOID_M=1.9`，投影额外余量 0.25 | 对方重启禁圈 |
| 场地余量 | 普通 0.4，己方半场 0.3 m | 目标和最终速度约束 |
| 重启出球 | 中场 2.0、我方半场边线 5.0/对方半场及中线 2.5、角球 3.0；门球畅通 9.5/受阻 2.5；其他类型 1.0 | `Player._restart_power`；方向保护和 0.85 m 距离闸门保留 |
| 开球接应 | `(-0.8,±2.05)`；前斜 45°；等待 0 秒；跟进 4 秒 | 我方开球与 NORMAL 衔接 |
| READY | 后方 `(-5.8,0)`，中路前后 `(-2.3,0)`、`(-3.8,0)` | READY 和对方开球布置 |
| 门将 | 默认门前 0.5 m，可前移到 0.8 m；近身解围 1.25 m | 保护位、出击和补位 |
| 处理者保持 | 成本余量 0.45 秒，短角色保持 0.55 秒，近球交接优势 0.6 m | 减少抢球角色抖动 |
| 传球 | 距离 1.6～8 m，球路净空 0.7 m，力度 1～3 | 可靠传球候选 |
| 球模型 | 估计步速 0.9 m/s，初始阻力 0.55，预测 2 秒、步长 0.1 秒 | 拦截成本、球路和传球力度 |
| 脱困 | 寻路 0.8 秒；普通活球卡住 1.6 秒；持续踢球 4 秒 | 走位和 SDK 连续控制平衡 |
| 起身后 | 行走软启动 0.8 秒、限速 0.5 m/s；出脚等 0.25 秒 | 起身稳定阶段 |

### 7.2 调参前必须确认调用点

有些参数只用于保留函数，另有些在当前 `src/` 根本没有读取。附录 B 的“直接引用”只说明某个模块读了这个名字，不代表该函数处在实际比赛调用链上。

例如 `COUNTERPRESS_S` 仍用于记录时间，但不再使当前 `plan()` 超时退守；`OPP_KICKOFF_PRESS_S` 仍写入截止时间，但旧专用防守函数没有被主分派调用。2026-11-27 起 `KICK_POWER_OUR_KICKOFF=1.5` 已接入真实开球出口，不再被统一覆盖为 1。

优先小幅调整确实生效的参数，并写清观察指标。不要为了让旧参数“有效”而顺手恢复一整套旧战术。

## 8. 预测、规则、避障和评估工具

### 8.1 `src/evaluation.py`

`MatchEvaluation` 是日志与收益账本，不是训练器，不改变裁判状态，也不会自动优化参数。

| 方法 | 作用 |
| --- | --- |
| `__init__()` | 初始化总分、有限事件队列、球权候选、比分/处罚、待评估传球和踢球 |
| `award()` | 累加分值、记录事件及官方/估计证据标签，输出 `EVAL` |
| `start_pass()` | 保存已观察离脚的传球计划，用于后续接球结算 |
| `record_kick()` | 登记一个近球踢球请求及其发生位置，标记是否处于本方禁区或边线 |
| `finish_pass()` | 对一次接球成功或失败结算一次，然后清计划 |
| `update()` | 官方进球/处罚增量；连续位置优势形成控制估计；结算断球、被断、失球、接应、解围和边线救球 |

默认事件值：接应 +0.2，丢球/传球失败 -0.2，断球 +0.3，被断另 -0.3，边线救球 +0.3，禁区解围 +0.6，处罚 -0.5，我方进球 +1。一次失球转换可能同时记 loss 和 dispossessed，两项相加不是单一 -0.3。

比分和处罚来自官方广播；控制、断球、接球、救球、解围来自位置估计。解围需要球实际离开禁区后才记收益，球位于门线上不会直接计进球。账本不是完整净胜球指标，当前也没有给对方每个进球单独记负奖励。

### 8.2 `src/utils/ball_motion.py`

`BallMotion` 仅从公开位置估计球运动，不访问额外服务。

| 方法 | 实现 |
| --- | --- |
| `update()` | 短时间窗差分/滤波估球速；长间隔、跳变、非活球状态重置；无碰撞且近直线滚动时拟合阻力 |
| `reset()` | 清当前样本、速度和踢球请求；已学阻力、历史力度样本及累计统计不全部清零 |
| `speed` | 当前估计速度模长 |
| `_clear_of_robots()` | 判球附近是否远离所有已知机器人 |
| `observe_kick_request()` / `_sample_kick()` | 记录命令与随后球运动的相关样本；不当作触球证明 |
| `predict()` | 按当前方向和匀减速估未来球位，限制时域并钳制到场内；不模拟围墙反弹 |
| `intercept()` | 枚举未来时刻，比较步行时间、转身代价与球到点时间，返回拦截点和成本 |
| `crossing_y()` | 若球在预测时域和停球距离内会越过指定 x，计算对应 y |
| `power_for_distance()` | 按期望到点余速和阻力估力度，可用历史命令相关样本校正增益 |

### 8.3 `src/utils/rules.py`

| 函数 | 实现 |
| --- | --- |
| `bounds()` | 普通场内矩形和己方半场边界；必要活球接近时缩小工程余量，并限定开放边线外绕行或己方门内短救险空间 |
| `live_ball_access()` | 按官方 PLAYING、暂停、重启归属和倒计时判断是否给活球接近权限；不是自行判定比赛开始 |
| `goal_danger()` | 球是否进入己方门前危险几何范围，只决定战术优先级，不判进球/死球 |
| `segment_clear()` | 连续线段到圆形障碍的最小距离检查 |
| `legal_target()` | 先钳制边界，再检禁圈；被挡时采样圆周/角点，选择最靠近请求目标的合法点，可能返回 None |
| `safe_velocity()` | 检查未来 0.6 秒的场地速度路径；圈外不能穿圈，圈内只能真实退离；已越界允许向合法方向返回 |
| `safe_push_direction()` | 在候选方向中排除直穿双方球门的方向，要求短推落点在场内；边线还要求足够向内分量 |

当前活球接近允许的短暂边线外空间由 `TOUCHLINE_ROBOT_EXCURSION_M=0.85` 等控制；这是代码工程行为，不等于裁判正式豁免。普通支援、READY 和对方重启不能据此随意出场。

### 8.4 `src/utils/geom.py`

`clamp` 限幅；`normalize_angle` 把角度归一化；`deg2rad/rad2deg` 转单位；`dist/angle_to` 算距离/方向；`opponent_goal` 取对方门线后 0.25 m 的中心；`own_goal` 取己方门线中心；`own_goal_area_center` 取小禁区几何中心；`clamp_inside_field` 做简单矩形钳制。

`clamp_inside_field` 的默认余量是 2 m，不是当前规则工具的 0.4 m；当前复杂导航主要走 `legal_target()`，不能把两者直接互换。

### 8.5 `src/utils/obstacles.py`

`Obstacle(x,y,radius)` 是不可变圆形障碍。`collect_obstacles()` 按开关收集球、对手、除自己外的队友和两侧球门；`goal_obstacles()` 用柱和三面球网的离散圆构造 U 形结构，`_sample_segment()` 负责沿网采样。

`detour()` 及 `_first_blocking_obstacle/_choose_side/_via_point` 是旧单障碍 via 绕行：找第一个阻挡圆，选择一侧生成中间点。当前 `Player.walk_to()` 不调用这套绕行，使用 A* 和自身局部扫描；`utils.__init__` 仍导出 `detour`。

球普通避障半径为 0.5 m，不等于对方重启的规则避让距离；机器人几何半径和寻路膨胀也不是裁判处罚阈值。

### 8.6 `src/utils/path_planner.py`

`plan_global_path()` 在合法矩形内创建八邻域栅格，标记膨胀圆障碍并执行 A*，找到时返回路径，失败返回 None。默认栅格 0.35 m；每个相邻线段都查障碍，避免对角穿圆。

辅助函数：`_bounds/_clamp_point` 管范围，`_to_idx/_to_xy` 转栅格与坐标，`_neighbors` 生成八邻域，`_blocked` 判圆障碍，`_heuristic` 估剩余代价，`_reconstruct` 回溯，`_smooth_path` 删除同方向冗余点，`_sign` 比较方向。

己方半场约束允许已在对方半场的人沿不继续深入的路径返回；活球接近可使用 rules 给出的特殊边界。当前按调用现场规划，没有独立的后台寻路服务或跨帧全局路径缓存。

### 8.7 `src/utils/motion_control.py`

当前defend:chase专属追球绕过此整形器，其他动作沿用下述规则。追球仍记录实际发送速度，便于退出专属状态后衔接普通整形。

`WalkCommand` 保存上次最终场地速度和角速度。`shape()` 约束侧移/后退包络、移动中转向、线加速度和角加速度；`record()` 保存规则检查之后实际下发的速度；`reset()` 清空旧方向。

2026-11-27 起，转弯系数收紧允许的速度包络，不再给包络内的低速请求重复打折。`_utilization()` 同时计算前进/侧移/后退椭圆与近身/恢复速度上限的利用率。整形输出满足 `utilization * (1 + WALK_TURN_SLOWDOWN * abs(yaw)) <= 1`。高速突转先限加速度减速，再逐步开放转向；转向未消退时不提前放大平移。原前进 2.0、侧移 0.85、倒退 0.8 m/s 和平移加速度 2.5 m/s² 等数值均保留。

这是速度命令整形，不是 SDK 步态重写。现有后端仍使用 `soccer`；公开接口未提供独立步频、步幅参数。Context 没有身体倾角或足端接触反馈，不能由本层证明绝不摔倒。

零命令立即清空，不让 SET/暂停/罚下缓慢刹车。SDK 持续踢球内部的行走不经过这个整形器，因此不能据此保证全部运动都被限加速度。

### 8.8 包标记文件

`src/__init__.py` 仅有包说明，不执行业务初始化。`src/utils/__init__.py` 导出几何工具和 `Obstacle/collect_obstacles/detour`；球模型、规则和速度整形仍从对应子模块导入。旧“工具全是无状态纯函数”的包说明不适用于新加的 `BallMotion/WalkCommand`。

## 9. `src/framework/`：平台只读说明

本节让新对话理解依赖与限制，不授权修改平台层。

### 9.1 `types.py`：数据契约

定义 `CompetitionType/GamePhase/GameState/SetPlay/Penalty/KickingTeam` 枚举，`KICKING_TEAM_NONE=255`，以及 `Pose2D/FieldDimensions/BallState/RobotState/PlayerState/TeamState/GameControlState/Context/WorldSnapshot`。

这些 dataclass 设为 frozen。`GameControlState.get_team_state()` 按队号找队伍，`get_player_state()` 按 1 起始编号找球员。`WorldSnapshot` 是未过滤观测，`Context` 是每帧过滤后的策略输入。`ADULT_FIELD_DIMENSIONS` 提供默认 14×9 场地。

### 9.2 `config.py`：身份、名称和新鲜度

`SoccerConfig` 保存 team_id、双方机器人名称、控制频率、裁判话题及球/位姿/裁判过期阈值。`from_env()` 读取 `SOCCER_TEAM_ID/SOCCER_ROBOT_NAMES/SOCCER_OPPONENT_ROBOT_NAMES/SOCCER_CONTROL_HZ/SOCCER_GAME_CONTROLLER_TOPIC`。

`player_ids` 从机器人名称数量生成 1 起始编号；`__post_init__` 补默认对手；`_default_opponent_robot_names` 决定 robot4–6 或 robot1–3；`_parse_robot_names/_normalize` 清理逗号列表及默认名称标记；`_parse_int/_parse_float` 解析数值。

比赛身份配置与战术数值不同：一般不为了调整速度或站位修改本文件。

### 9.3 `agent.py`：平台生命周期

`SoccerAgentMixin.__init__()` 调用 `AgentBase`、设置日志、读取配置、建立 ROS 数据源和运行时，并通过 `_create_backends()` 给 Player 注入 SDK 后端。`on_agent_activated()` 启动 runtime，`on_agent_close()` 关闭。

`play/init_store/player_class` 是留给策略的接口；`_setup_logging()` 安装标准日志到平台日志的桥。`_PlatformLogHandler.emit()` 按级别转发。

入口必须直接继承 `AgentBase`，原因是平台构建检查不追溯多层继承。

### 9.4 `runtime.py`：控制循环

`ContextSource` 协议只有 `start/stop/get_snapshot`。`SoccerRuntime.__init__()` 创建长期存活的 Player 和 store；`start()` 启动数据源并只初始化一次 store；`stop()` 结束循环、数据源和后端。

`_loop()` 按频率执行 `_tick()`，异常时给所有人停车。`_tick()` 构造 Context、更新所有 Player、开始绘图帧、执行用户 play、提交绘图；每 60 帧记心跳。`_build_context/_fresh_game/_fresh_ball/_fresh_robot` 负责数据新鲜度。

`_draw_world/_draw_facing/_draw_field` 画场地、球、机器人朝向和对手；我方动作标签由 main 画。`_log_heartbeat` 报帧号、dt 和双方可见人数。`_close_backends` 回收 SDK。

### 9.5 `ros_source.py`：平台输入

`RosContextSource` 管 ROS 节点、订阅、线程和锁，提供 `WorldSnapshot`。`start/stop/get_snapshot` 实现数据源协议。

`_create_subscriptions()` 订阅队伍视角机器人位置、球位置和裁判 JSON；`_make_pose_cb/_ball_cb/_game_cb` 更新不可变观测并加单调时间戳；非法裁判数据被拒绝。`_robot_topic/_team_topic/_join` 组织名称，`_qos` 设置队列策略。

`_create_node/_start_spin/_spin/_stop_spin/_destroy_node` 管节点和执行线程；启动时还安装调试绘图和日志发布器。坐标已经由仿真器转换，本层透传。

### 9.6 `robot_backend.py`：SDK 输出

每个 `RobotBackend` 拥有一个 `BoosterRobot`、一个 `SoccerKickManager` 和慢任务工作线程。`mode/fall_down_state/fall_down_recoverable` 提供缓存状态。

- `set_velocity()` 仅 walk 且不在踢球任务时下发机体速度。
- `kick()` 初次启动 manager，后续更新方向、力度和相对球位置；`release_kick()` 停任务。
- `request_mode/get_up` 经 `_enqueue()` 交给长度为 1 的覆盖槽，`_worker_loop()` 执行慢任务。
- `_poll_mode/_poll_fall_down_state` 轮询状态；walk 模式的倒地缓存限制见第 6.3 节。
- `_exec_set_mode` 使用 soccer 步态并切模式；`_exec_get_up` 请求 SDK 起身后清缓存等待重查。
- `close()` 停线程、踢球和底盘并释放连接。

Player 和后端各有本地踢球标记；它们表示控制任务，均不证明实际触球。起身调用完成也不能仅凭函数返回认定已站稳。

### 9.7 `game_codec.py`：裁判广播解析

`game_control_state_from_json()` 校验 JSON 顶层对象，再调用 `game_control_state_from_dict()` 把 camelCase 字段变成类型化状态；`team_state_from_dict/player_state_from_dict` 解析球队和球员；`_json_int/_json_str/_json_bool` 做类型转换和校验。无 ROS/SDK 依赖，没有写回裁判接口。

### 9.8 `debugdraw.py`：调试图形

公开 `install/begin_frame/flush/point/cube/arrow/line/text`。未安装发布器时绘制为空操作；安装后 `_RosDrawSink` 累积图形，flush 时先清旧标记，再发布 `/soccer/debug`，坐标帧 `world`。

Sink 的 `begin/flush/_new/_rgba` 管帧和图元元数据，其余同名方法把点、方块、箭头、线和文字转成 ROS Marker。

### 9.9 `log_publisher.py`：ROS 日志桥

`install()` 安装 `_RosLogHandler`，`emit()` 把 Python 日志转为 ROS Log，实际发往 `/soccer/agent_log`。个别旧注释写 `/rosout`，以 `_TOPIC` 和发布器代码为准。处理发送异常时不再递归记日志。

### 9.10 `framework/__init__.py`

仅有包说明，不主动导入 SDK 和 ROS，方便类型和纯逻辑在无平台依赖时被测试工具导入。

## 10. 配置、构建产物和已有文档

| 文件/目录 | 当前用途与阅读方式 |
| --- | --- |
| `agent.toml` | ID `com.example.lqinternalmatch`，版本 `1.1.0`，入口 `src/main.py:SoccerSimAgent`；最低 API 10700，声明 T1/K1 |
| `build.toml` | 额外 common Python 依赖为空，关闭混淆；声明 sim_x86_64、sim_aarch64、real_jetson 构建支持，不代表本次验证过全部平台 |
| `.booster-studio/project.json` | pinned `football3v3`、`soccer-match` 和虚拟机器人绑定；属于机器/场景选择，已有本地修改，本次不改 |
| `build/com.example.lqinternalmatch-1.1.0.agent` | 现有构建包；不能仅凭存在或文件名断定与当前源码一致，本次不重建 |
| `res/logo.png` | 展示图标，不参与决策 |
| `README.md` | Studio 打开项目、准备环境、选虚拟机器人、构建部署运行的简要说明 |
| `.gitignore` / `LICENSE` | 版本控制忽略和许可证，不含战术实现 |
| `docs/Booster Agent Framework Python API.md` | 需要确认平台 Agent API 时按关键字查 |
| `docs/BoosterOS 开发者接口文档 - V1.0.md` | 需要确认 SDK 控制语义时按目标 API 查 |
| `docs/compliance.md` | 过去版本的规则处理记录；不是本次完整审查结论，也不能覆盖更新后的赛事技能 |
| `docs/action-refinements.md` | 多轮动作、起身、边线、传接球和争球改动记录，含后来被替换的战术 |
| `docs/simulation-issues.md` | 历史问题、比分、定位思路和待验证项；其“当前修正”相对记录当时版本而言 |
| `docs/win-streak.md` | 早期连胜/调参试赛记录 |
| `docs/five-win-validation.md` | 历史五连胜目标与各版本实赛证据 |
| `docs/six-win-validation.md` | 历史连续六场净胜目标、源码指纹和试赛记录 |

**历史目标和战绩只作为背景。** 新对话没有接到继续连胜验证的明确请求时，不自行恢复历史比赛任务，不把历史其他版本的成功/失败归到当前基线，也不把历史测试通过数当本次结果。

## 11. `tests/`：每个测试文件做什么

当前 26 个文件使用标准 `unittest`。`test_compliance.py` 提供共享假后端 `Backend`、默认 `context()` 和入口导入替身；不实例化平台 Agent，不启动 ROS 或真实 SDK。其他测试复用这些夹具，构造人工位置和裁判状态，再检查动作和命令。2026-11-27 行走控制更新后 189 项通过，本轮增加 11 项重启力度测试后 200 项通过，半场边线球调整后 202 项通过，本轮新增 9 项回防侧前方测试后 211 项通过，前次修正后 216 项通过，大脚优先和接应让路更新后 224 项通过，连续解围后 230 项通过，射门优先后238项通过，撤销身体对抗后238项通过，侧前方直接衔接后239项通过，专属追球后252项通过，按压迫射门后259项通过，近身响应后266项通过；以下表与附录 D 按当前源码刷新。

| 文件 | `test_*` 数 | 重点覆盖 |
| --- | ---: | --- |
| `test_action_refinements.py` | 12 | 行走包络与加速度、立即停车、起身等待/节流、边线传球、接球确认、失效取消、同编号对手近身限速 |
| `test_active_goalkeeping.py` | 7 | 门将主动出击、队友更近时留其争抢、快射封线、脚边解围、唯一踢球、持续任务与脱困窗口 |
| `test_aggressive_roles.py` | 13 | 果断出脚、独占踢球权、双前场分工、减员及重启角色降级（本轮已有测试） |
| `test_center_kickoff.py` | 10 | 直达中心、停步转向、持续开球、半场限制与官方停止（本轮已有测试） |
| `test_clearance_lanes.py` | 4 | 解围避开对手/队友、优先向前、短期保持瞄准及堵塞切换 |
| `test_compliance.py` | 48 | STOPPED、罚下、缺数据、唯一主罚、READY、中圈/半场、距离闸门、起身、回场、门线救险、脱困、A*、球路异常 |
| `test_contest_continuity.py` | 4 | 近似等距不打断任务、被突破交接、失球不清空候选、直接测试保留的自由球方法 |
| `test_defensive_cover.py` | 3 | 远处盯人诱饵不拉走保护者、远途朝路线走、门前危险时第三人补位 |
| `test_entry_corner_pressure.py` | 10 | READY 直接走最终阵型、角球稳定主罚/1号切换/不可用替补/队友让路、主动抢断、快速换位 |
| `test_home_half_defense.py` | 10 | 本方半场优先9.5大脚、不等待转身/旧传球锁定、SDK连续性、中线边界、比分不蹲守、减员仍保球门 |
| `test_kickoff_link.py` | 7 | 立即低力度开球、接应侧匹配、阶段开放后连续任务、超时静球、近接应者交接、SET 停止 |
| `test_loose_ball.py` | 7 | 自由球争抢/解围、旧回撤情形、门将出击补位、领先仍争球、解围方向；部分测试名体现历史设计 |
| `test_possession_prediction.py` | 4 | 转身到球成本、未来球位拦截、静态开阔但对手可截的传球被拒、近球射门 |
| `test_restart_screen.py` | 5 | 对方开球合法中路两层、球门球不过度回退、READY 预先落位、直球穿透后的角色、回位方向 |
| `test_shot_and_goal_watch.py` | 3 | 近门避开门将瞄空侧、门将短等待/门线横移、追远球朝路线 |
| `test_tactics.py` | 30 | 正常角色、动态守门、边线/底线接近、传球唯一接应、快球处理、READY、账本官方/估计事件 |
| `test_transitions.py` | 9 | 开球开放衔接、失球和球权抖动、旧回防场景、门线优先、长距离回位转向 |
| `test_walk_speed.py` | 8 | 转弯包络、命令利用率、起停、突转、侧移倒退和近身恢复限制 |
| `test_restart_power.py` | 15 | 门球实际路线、未知位置、开球分区力度、对方禁区边线、跨阶段保留和官方停止 |
| `test_recovery_side_shot.py` | 12 | 左右镜像、无人控球、旧SDK不取消、0.9m直接触发、背对目标也不先转向、迟滞、任务独占和禁踢阶段 |
| `test_restart_receiver_lane.py` | 4 | 两侧边线/中场/门球/任意球实际球路让路、局部侧移、门球恢复9.5、路径防穿回通道 |
| `test_clearance_followup.py` | 6 | 近球连续请求、任务结束后的2～2.5m二次机会、门将被挡回、中线短回弹、远球/停止解除、队友接管独占权 |
| `test_shot_priority.py` | 15 | 有压迫直接射门、无人时短调站位及朝向、压迫进入当帧中止、范围含球和球员、准备截止、快球不等、SDK/补射连续、传球锁定、选人稳定、官方闸门与有界脱困 |
| `test_defensive_chase.py` | 13 | 近身/转弯/侧退不降追球指令、普通行走不变、锁人/职责分配、只保留规则脱困、0.9m接SDK、任务衔接、状态重选与边界保护 |
| `test_contact_reaction.py` | 10 | 旧脱困不抢占出脚、2秒单次刷新/同帧补踢、绕球不清零、球进展重置、SDK绕行补踢连续、有界无活动、无人不刷新、未知对手、规则与起身、大脚力度 |
| `test_defensive_clearance_recovery.py` | 14 | 受压退球提前刷新、有界重试/交接、活动与有效进展分离、补防/恢复前插、前场保留、官方停止 |
| **合计** | **283** | 2026-11-30 容器内隔离测试通过；物理解围效果待验证 |

附录 D 给出全部测试方法名和源码行号。测试名称不等于当前分派描述；某些测试直接调用辅助方法，某些旧名称仍保留旧语义，判断覆盖时要看断言。

历史文档中的 `python -m unittest discover -s tests -q` 是离线假后端验证入口；运行也只能验证人工场景逻辑，不能证明真实踢球、碰撞、起身、处罚率或胜率。遵守 AGENTS 与当前赛事技能决定验证范围，不直接在宿主机启动实战 Agent。

## 12. 按需求找修改位置

| 本轮目标/现象 | 先查函数 | 关联参数/模块 |
| --- | --- | --- |
| 谁去抢球、近球反复换人 | `TeamTactics._choose_attacker/_choose_tackler/plan` | 角色保持、拦截余量、换人优势；Player 持续任务 |
| 有代码但调了没反应 | 第 5.4、7.2 节及实际调用点 | 未接入辅助函数、无直接引用参数、被 kick 覆盖的请求 |
| 改整体攻防、第三人站位 | `TeamTactics.plan` | `PRESS_SUPPORT_*`、`PASS_RUN_AHEAD_M`、`TRIANGLE_WIDTH_M` |
| 领先不收缩/本方半场还前压 | `TeamTactics.plan` | 当前刻意统一主动打法；旧比分/四分之一线参数不能直接恢复分支 |
| 我方开球方向/队友位置 | `_act_our_kickoff`、`Player.kick` | `KICKOFF_*`、`RESTART_PUSH_*` |
| 开球后任务被取消/接应者过远 | `_act_normal`、`start_kickoff_followup`、`_choose_attacker` | `keep_follow` 特例、开球跟进时间、近球交接 |
| 对方开球站位 | `_wait_restart`、`_configure_rules` | 中路前后 x、避让距离；不是只改旧专用防守函数 |
| 我方其他定位球出不来 | `_act_our_set_play/_act_our_restart`、`Player.kick` | 可用主罚、边界、轻推安全方向、SDK 连续性 |
| 我方角球队友挡路 | `_restart_taker/_act_our_corner` | `CORNER_*`、禁圈和队友目标分离 |
| READY 绕远/乱换位置 | `_act_ready`、`walk_to` | `ready_targets`、最终点、禁圈、寻路与方向 |
| 球在门前没人解围 | `TeamTactics.plan/_ball_intent`、`play_ball/kick` | `goal_danger`、边界救险、唯一处理者、门将出击 |
| 门将跑开/出现双人踢球 | `plan/_keeper_target`、main 的 `defend_goal(...False)` | 处理者/保护者交接、门线横移和近身条件 |
| 解围直接踢到队友/来回换向 | `Player.clearance_target` | 净空、保持时间、切换优势 |
| 边线外侧不敢接近/反复回场 | `kick/walk_to`、`rules.bounds/live_ball_access` | 活球权限、特殊边界及官方限制 |
| 传球到人却又踢走/一直接球 | `_update_pass`、`receive_ball`、`MatchEvaluation.update` | 控制确认、接球速度距离、计划结束 |
| 传球看似空却被抢断 | `_pass_option`、`BallMotion` | 动态截球时间、力度模型、接应空间 |
| 射门总瞄中路 | `_goal_target` | 4 m 中央优先分界、近门空侧、瞄准保持 |
| 调默认踢球力但射门没变 | `_ball_intent/play_ball/kick` | 当前主流程用 `SHOT_POWER`，还可能被轻推闸门覆盖 |
| 原地卡住/频繁取消踢球 | `_navigation_target/recover_inactivity` | 导航阈值、持续踢球单独 4 秒窗口、可用集合变化 |
| 对方半场射门后仍踏步/不补射 | `TeamTactics.plan`、`shot_priority_ready/play_ball` | 脚下射门优先于侧前方转身与绕球准备；_shot_pending保留补射，超时脱困仍保留 |
| 防守追球被事件打断或突然降速 | `prepare_defensive_chase/_plan_defensive_chase`、`chase_defensively/set_velocity`、main两次过滤 | 专属锁人、其他人守门封线；只留状态/场地/8秒无活动规则保护及最高指令上限 |
| 我方半场解围变慢 | `TeamTactics.plan`、`strike_power`、`play_ball` | `home:clear` 高于侧前方转身和传球；`CLEARANCE_POWER=9.5`，近球直接请求SDK |
| 开球接应者挡住球路 | `_restart_receive_target` | 实际出球线、主罚接近线、局部侧移和通道禁圈 |
| 回防侧前方提前转身兜射 | `TeamTactics.plan`、`recovery_side_ready/turn_and_clear` | `RECOVER_SIDE_*`、独占权和处理者连续性 |
| 走路突然反向/侧移不稳 | `WalkCommand.shape`、`Player.set_velocity` | 速度包络、加速度、近身限速；不覆盖 SDK 踢球内部 |
| 倒地不起来/起身被打断 | `ensure_ready/request_mode/get_up` | SDK 缓存限制、明确 recoverable、模式等待、节流 |
| 比分或处罚不可信 | `context.game`、官方比赛记录 | 账本总分和位置估计不能替代官方结果 |
| 变成 STOPPED 或 no_pose | `get_phase`、数据新鲜度说明 | 官方状态、暂停、未知主罚方、位姿/裁判过期 |

### 12.1 常用日志解释

| 日志/标记 | 能证明什么 | 不能证明什么 |
| --- | --- | --- |
| `AUDIT` | 当时阶段、球位、估计球速、动作、模式和恢复状态 | 动作真实完成 |
| `KICKOFF_PLAN` | 选择的主罚、接应、侧别及是否就位 | 球已被触碰 |
| `KICKOFF_FLIGHT` | 球路估计与双方距离 | 官方触球者身份 |
| `TACTIC pass_plan/pass_motion` | 计划建立/观测到符合传球方向的运动 | 成功接球或规则上的两人触球 |
| `RECOVERY` | 收到的倒地缓存状态及切换 | 一定看到了全部实际倒地 |
| `NAV reroute` | 判定无进展并换目标 | 物理上已经脱困 |
| `BALL_MODEL/BALL_KICK_OBSERVATION` | 运动拟合与命令相关样本 | 官方力度测量、确定触球归因 |
| `EVAL ... official/estimated` | 账本事件及证据类别 | 当前胜率或比赛达标 |

## 13. 恢复基线和维护本文

### 13.1 反复调试时怎样用

1. 把当前源码、本文和 `AGENTS.md` 一起保存为独立基线备份，或使用固定 Git 标签。
2. 每次从基线复制实验目录，开全新对话，并说明本轮目标。
3. 新对话先确认 Git/指纹是否对应；若不符，只重新核对变化文件，不盲目信任整份导览。
4. 只修改本轮相关模块；保留每次实验修改与验证记录，避免把失败结论写成基线事实。
5. 恢复时同时恢复代码和对应文档；机器相关 Studio 配置是否恢复单独决定，不把旧设备绑定当作策略。

本文不会清除应用的聊天历史或跨对话记忆。它提供一份可随代码恢复的明确事实来源；“以当前版本为准”仍需在新对话中明确。

### 13.2 哪些改动需要同步文档

| 改动 | 必须同步的内容 |
| --- | --- |
| 增删文件、函数或改入口 | 文件地图、职责章节、函数索引、指纹 |
| 改正常规划或接入旧函数 | 实际打法、优先顺序、启用状态、动作标签 |
| 改跨帧状态/重启行为 | store、状态链、切换清理与规则出口 |
| 改参数 | 常用参数表、附录 B 和版本指纹 |
| 改测试 | 对应覆盖说明、静态数量和测试名称索引 |
| 实际完成仿真验证 | 单独记录版本、完整场次、官方结果和观察范围；不覆盖历史证据 |

不要只更新日期而不复核内容；也不要为让测试符合文档而修改策略。本次增加的文档和入口提示不改变机器人行为。

<!-- GENERATED_APPENDICES_START -->

## 附录 A. 当前工作区的版本指纹

2026-11-30 按当前原始字节刷新，含受压解围恶化纠偏及第二人补防。

- 源码：23 个 Python 文件；聚合 SHA-256：`1e5ce06a76485c8a57c333d247bbfdd604dc1ba4e79ec046ea635e05d3eb75eb`。
- 源码加测试：49 个 Python 文件；聚合 SHA-256：`f61cb380c3197af6af8e083799a09d135edeac54dce82d1f7802b10fe01c4d5e`。
- 算法：按项目相对 POSIX 路径排序，依次加入路径 UTF-8、零字节、文件原始字节、零字节，再取 SHA-256。
- 文档不计入聚合；配置单列。

| 文件 | 行数 | SHA-256 |
| --- | ---: | --- |
| `src/__init__.py` | 4 | `0a9d427a82006a6c3ebfffba30f598bd1d91b7a83f479b41a5ab41b910bfaa47` |
| `src/evaluation.py` | 129 | `3feae6a6e8efcd92e41ea1fcf02b5aacd8ddf8f2e2b2fe5291d3d368dd5aeb60` |
| `src/framework/__init__.py` | 10 | `0831c64847828c53b8c9de90ad7d437ca298bbd2256c8807e9258a208b29346f` |
| `src/framework/agent.py` | 164 | `f7b454f30f55f16fa54dd7c8834c7d16166dbc0475692317c1f9a726681bf244` |
| `src/framework/config.py` | 101 | `6b45550d384b410de579745149b429fb4d0249c76807645b63fdd1f2e84aa036` |
| `src/framework/debugdraw.py` | 176 | `f3c032a0a4f04ef44e4cc860a8f391ed51885e7f0856e838c3e2e5f3086762ad` |
| `src/framework/game_codec.py` | 121 | `28a54672e3790697f75519996f27e4e67d09c38d5828f9f11d03c578ae6008ba` |
| `src/framework/log_publisher.py` | 71 | `f7d0ea6381828c9af48263700f957d6e6a971a3373df05f6343bfdff523966f8` |
| `src/framework/robot_backend.py` | 257 | `d11443d9c1fbdb9c182757755310652eddd80f38ed7223ca92ff19dddc4c87b9` |
| `src/framework/ros_source.py` | 271 | `9643b75854de6795e348210c201cb30406b18cf84cc785e56b7504f400b1c50c` |
| `src/framework/runtime.py` | 292 | `85e58b8907f583a8c05b3be05d890bcaafb2c1305fbc8802e1d29f20bed4d338` |
| `src/framework/types.py` | 246 | `07ebab5eb0bd652f5cd34f4495ab4a8d70927e737fe6004f72f2829c8d293613` |
| `src/main.py` | 792 | `5d02ca2c245e352fc13134acccd97ba3ea69f2b2fac540e7571cc8231f107525` |
| `src/param.py` | 440 | `f78faac48af23056db1ca010f287ce175a6733d1442e42f74ba4e924a6337fe8` |
| `src/player.py` | 1477 | `782745d9afe6968513906dda8e7dabd33109c53985f1810ca9d8af108c133fc7` |
| `src/tactics.py` | 805 | `5488ecf16d433ed91ce275813c3d373e0afca244396ee232a49256a04916d5d4` |
| `src/utils/__init__.py` | 41 | `854ee6bdc01ed54f02c1b476dc928e272acc2acb3cda404f1d53069b6b6e6ac2` |
| `src/utils/ball_motion.py` | 190 | `12a71c4b78f6d047414a02d38657c98d2e1184fa82e7e29c54c7a3e95cb4e599` |
| `src/utils/geom.py` | 68 | `582ebb4f8d83d9f7df5daa8381e6014e253b3c37ff77b25e87e96385b7cca98a` |
| `src/utils/motion_control.py` | 66 | `408b71dd52f8ab81c7d25c51fc83a8dcc26bb92e4f6cbdc175cf7008738c9db5` |
| `src/utils/obstacles.py` | 183 | `d7d072eb6c077c1a570f2421d44daac73d2ea0f4344b4d90d086fade3bd57388` |
| `src/utils/path_planner.py` | 184 | `f73f178ac6287bee11fa4b0d0b16ce697e50231b9b67e8ac456e74c4f5725750` |
| `src/utils/rules.py` | 168 | `a0aaa99c34f34cb439a65f4878931ea218b2573baf93bcb590bacc5bda10f5a7` |
| `tests/test_action_refinements.py` | 210 | `9ebc2b9486620e854b32ac0964b579527bb23e438399b3247ab8878588caba11` |
| `tests/test_active_goalkeeping.py` | 110 | `01fbb277efff8327d8d1fdfe2f08a5a02904809749825758a86b2a90783721e1` |
| `tests/test_aggressive_roles.py` | 217 | `81ed28e0a9c4865964c0564ba9b33257966f01517e3a588c16410401af4a971d` |
| `tests/test_center_kickoff.py` | 167 | `24b57c29fe351063a83240d53b65449ef3dc4b7b9971851b2993de50dff32b10` |
| `tests/test_clearance_followup.py` | 90 | `9ba6e9c549011d88bf986a409a7086cb1ee79450b8bc9b6893f3e9e59b46e654` |
| `tests/test_clearance_lanes.py` | 48 | `470a85e03180ba99a66960eb44e326c38b66913b70c6f62e0be38641a4d18529` |
| `tests/test_compliance.py` | 436 | `79291c5328c75314f6e0aa28fcdbab073da4a3e54e9f7a64e5559ac36afb68ff` |
| `tests/test_contest_continuity.py` | 77 | `5b3cefb6b9f2e761b78761e2fab25837273fd0766ae42a83a7495b91af336b09` |
| `tests/test_defensive_chase.py` | 147 | `c00f34ec3611552b2d09281fbb5e6e479d8cc251e51b210b6548d920983f3880` |
| `tests/test_defensive_clearance_recovery.py` | 180 | `e593a13879a539e2432fb015e0723dc73d4a2d112472d6674b345d5481c2ee27` |
| `tests/test_defensive_cover.py` | 53 | `d3a74e61c2d391dbcd90f92f8bae557b55de2e5d683288f1aac5a399928486fe` |
| `tests/test_entry_corner_pressure.py` | 188 | `ef931e23caaf3a60ee2cd22e6381da602f921a51a9408a217f8daf81b8972b36` |
| `tests/test_home_half_defense.py` | 130 | `8bd6ed24f343d87c51a19d6a82a93da02fec8424d13f0c3f70f03764ced7aff4` |
| `tests/test_kickoff_link.py` | 97 | `5f42c6e97cb11f4aabade9e7f84d8c7d8093db5f83bce2113ac5fff3379e465b` |
| `tests/test_loose_ball.py` | 102 | `c50a4d8fd62f15534259e44b1ccb187757bf718f29a280ab43c3c637ddbe900a` |
| `tests/test_possession_prediction.py` | 48 | `180b82536bb1fef46626252104d628044020540654049555aedf88106fc93265` |
| `tests/test_recovery_side_shot.py` | 164 | `fb1f7da78e3ab9327ccfe6ea4db84abce9f7a1e95eafa80ab12072e162b0b621` |
| `tests/test_restart_power.py` | 180 | `73a11ac764275d2dd96c8f7e6404803ba9d4ccbd02e0ff0f5d8d74f37fe175d3` |
| `tests/test_restart_receiver_lane.py` | 74 | `c3ddc4553774ff6c45c6395bc49f051b0ade047525692eddb7111bdcebaba8fa` |
| `tests/test_restart_screen.py` | 91 | `0595b2951e96173f37f1a4cd33b435ef751d1a3cd665bf36fff80ac0cacdf1db` |
| `tests/test_shot_and_goal_watch.py` | 63 | `b140dac194f65a346313b8efc3613c33d902df6e71d8aab98faf1f9ab4d208e6` |
| `tests/test_contact_reaction.py` | 121 | `8ceead544145e1632919e9f821b78676f928f3a02f286002f788d393012b8f0c` |
| `tests/test_shot_priority.py` | 181 | `c3753be52828a0c2a275cde7b7060e0395c510c76349ea83ee3ddc290092680e` |
| `tests/test_tactics.py` | 314 | `eaeffd3b4c3752bd502e7e1dada84754fa3b62f9c9ea796f27742b2988794fd0` |
| `tests/test_transitions.py` | 156 | `5f9ca46c6d05aef01d80f0faefe500f123fc889cdaeee70102a21eb296645541` |
| `tests/test_walk_speed.py` | 111 | `62f80dc316e828861f4396f264b2019cecc5c289af035034dcc3870dee2a7e0c` |
| `agent.toml` | 11 | `2c80818f9343983451c4abb31d6b629fbfa73d619150f61bc8e49493d7c2e6f7` |
| `build.toml` | 13 | `23425d0e415cc1684e0c1f1b2616450c8912a2a85449e30857b783eb9b06a3d6` |
| `.booster-studio/project.json` | 1 | `748aa3b3b61eb159b977ea3bed2765c843522d8f47a0be8692fc8b520ab21e7a` |

## 附录 B. 全部参数定义与直接引用

从当前语法树静态提取，不运行策略。名字引用不代表函数已接入主流程。

| 参数（行号） | 表达式 | 注释 | 直接引用模块 |
| --- | --- | --- | --- |
| `KICK_POWER_MIN`（17） | `1.0` | Player.kick() 会把力度夹到这个范围内。如果超过范围，因为控制接口不支持，可能会摔倒。 | `player.py` |
| `KICK_POWER_MAX`（18） | `10.0` | — | `player.py` |
| `KICK_POWER_DEFAULT`（21） | `5.0` | 普通比赛踢球力度。 | `player.py` |
| `KICK_POWER_BACKFIELD`（22） | `5.0` | — | `player.py` |
| `KICK_POWER_OUR_KICKOFF`（23） | `1.5` | 中场开球首脚。 | `player.py` |
| `RESTART_THROW_IN_POWER`（24） | `1.5` | 对方半场及中线的边线球向场内开出。 | `player.py` |
| `RESTART_OUR_HALF_THROW_IN_POWER`（25） | `4.0` | 我方半场的边线球，按本次摆球点判断。 | `player.py` |
| `RESTART_OPP_BOX_THROW_IN_POWER`（26） | `1.3` | 与对方禁区纵深范围横向对齐的边线球再稍减力。 | `player.py` |
| `RESTART_CORNER_POWER`（27） | `3.0` | 角球适度加力，仍服从重启出球方向限制。 | `player.py` |
| `RESTART_GOAL_KICK_POWER`（28） | `9.5` | 最终出球路线没有我方队员时大脚开门球。 | `player.py` |
| `RESTART_GOAL_KICK_BLOCKED_POWER`（29） | `2.5` | 队友挡线或位置未知时保守开出。 | `player.py` |
| `RESTART_TEAMMATE_LANE_HALF_WIDTH_M`（30） | `0.75` | 球路两侧的队友身体与安全余量。 | `player.py` |
| `ARRIVE_DIST`（37） | `0.15` | 到达目标点阈值 (m) | `player.py` |
| `OMNI_DIST`（38） | `1.0` | 距目标小于该值时使用全向近距控制 | `utils/ball_motion.py` |
| `TURN_THRESHOLD`（39） | `0.5` | 远距离行走时,角差超过该值先原地转向 (rad) | — |
| `MAX_LINEAR`（40） | `2.0` | 保留现有前进指令上限；不代表实测速度或 SDK 稳定性保证 | `player.py`, `utils/motion_control.py`, `utils/rules.py` |
| `MAX_ANGULAR`（41） | `2.0` | 指令转向速度上限 (rad/s) | `player.py`, `utils/motion_control.py` |
| `LINEAR_GAIN`（42） | `1.5` | 平移 P 增益 | `player.py` |
| `ANGULAR_GAIN`（43） | `2.0` | 转向 P 增益 | `player.py` |
| `KICK_ENTER_M`（50） | `2.0` | 距球小于该值进入踢球状态 | `player.py` |
| `KICK_EXIT_M`（51） | `2.5` | 踢球中距球大于该值才退出踢球状态 | `player.py`, `tactics.py` |
| `CHASE_BEHIND_M`（52） | `0.35` | 追球时站到球后方的距离 | `player.py` |
| `GUARD_FACE_BALL`（59） | `True` | — | `player.py` |
| `GUARD_THREAT_ENTER_X`（60） | `-1.0` | — | — |
| `GUARD_THREAT_EXIT_X`（61） | `-0.7` | — | — |
| `SUPPORT_DIST_M`（63） | `3.6` | — | `player.py` |
| `ATTACKER_KEEP_DIST_MARGIN_M`（69） | `0.3` | 防止 Attacker 选择产生震荡 | `main.py` |
| `FALLEN_COST`（71） | `10.0` | 摔倒球员的距离惩罚值(米) | `main.py` |
| `KICKOFF_CENTER_REACH_M`（79） | `0.4` | 直行朝中圈中心，距中心40cm停步转向，避免踩球。 | `player.py` |
| `KICKOFF_TURN_TOL_RAD`（80） | `math.radians(15)` | — | `player.py` |
| `CENTER_LEAVE_DIST_M`（82） | `0.15` | 球离开中心点多少距离，认为球已经动了 | `main.py` |
| `OPP_SET_WALL_DIST_M`（84） | `2.0` | 对方开球时，在多少距离之后阻挡 | — |
| `OPPONENT_RESTART_AVOID_M`（91） | `1.9` | — | `main.py` |
| `OPP_RESTART_SCREEN_M`（92） | `2.35` | 站在官方避让圈外封堵，而非全部退至禁区。 | `main.py` |
| `OPP_RESTART_COVER_DEPTH_M`（93） | `3.2` | — | `main.py` |
| `OPP_RESTART_COVER_WIDTH_M`（94） | `1.7` | — | `main.py` |
| `OPP_KICKOFF_FRONT_X_M`（95） | `-2.3` | 中路纵深两层，READY即落位，避免中圈两翼被直球穿过。 | `main.py` |
| `OPP_KICKOFF_BACK_X_M`（96） | `-3.8` | — | `main.py` |
| `OPP_KICKOFF_SCREEN_DEPTH_M`（97） | `1.5` | — | `tactics.py` |
| `OPP_KICKOFF_PRESS_S`（98） | `4.0` | — | `tactics.py` |
| `OPP_KICKOFF_FAST_BALL_MPS`（99） | `1.0` | — | `tactics.py` |
| `OPP_RESTART_PRESS_S`（100） | `2.0` | 只在官方解除重启限制后计战术压迫窗口。 | `tactics.py` |
| `OPP_RESTART_PRESS_DEPTH_M`（101） | `1.2` | — | `tactics.py` |
| `OPP_RESTART_PRESS_WIDTH_M`（102） | `1.3` | — | `tactics.py` |
| `CIRCLE_MARGIN_M`（103） | `0.3` | — | `main.py` |
| `FIELD_SAFE_MARGIN_M`（106） | `0.4` | 合规工程余量，不是裁判阈值。全部定位球采用新版 G-03 的 0.5 m 条件。 | `player.py`, `tactics.py`, `utils/rules.py` |
| `HALF_SAFE_MARGIN_M`（107） | `0.3` | — | `main.py`, `player.py`, `utils/path_planner.py`, `utils/rules.py` |
| `RESTART_SHOT_DISTANCE_M`（108） | `0.85` | — | `main.py`, `player.py` |
| `RESTART_PUSH_POWER`（109） | `1.0` | — | `player.py` |
| `RESTART_PUSH_LENGTH_M`（110） | `1.2` | — | `utils/rules.py` |
| `RESTART_GOAL_MARGIN_M`（111） | `0.5` | — | `utils/rules.py` |
| `WAIT_BALL_DISTANCE_M`（112） | `3.6` | — | `player.py` |
| `RULE_TARGET_MARGIN_M`（113） | `0.25` | — | `main.py`, `player.py`, `utils/rules.py` |
| `RULE_LOOKAHEAD_S`（114） | `0.6` | — | `player.py`, `utils/rules.py` |
| `RULE_ESCAPE_SPEED_MPS`（115） | `0.6` | — | `utils/rules.py` |
| `RULE_ANGLE_SAMPLES`（116） | `72` | — | `player.py`, `utils/rules.py` |
| `INACTIVITY_RECOVERY_S`（117） | `4.0` | — | `player.py` |
| `ACTIVE_STALL_S`（118） | `1.6` | 活球无位移时快速换路，不以远离球为默认处理。 | `player.py` |
| `KICK_TASK_STALL_S`（119） | `4.0` | SDK接近/调整出脚需要连续控制，不能沿用普通行走的短脱困窗口。 | `player.py` |
| `INACTIVITY_PROGRESS_M`（120） | `0.25` | — | `player.py` |
| `INACTIVITY_BALL_DISTANCE_M`（121） | `3.2` | — | `player.py` |
| `KICKOFF_TAKER_LINE_MARGIN_M`（122） | `0.03` | 主罚最后接近允许进入中线前3cm，仍禁止越线。 | `player.py` |
| `KICKOFF_BALL_LINE_MARGIN_M`（123） | `0.1` | 官方开球阶段尚未更新时的球位置保护。 | `player.py` |
| `GET_UP_RETRY_S`（124） | `3.0` | 启动失败的重试间隔；getting_up期间绝不重复提交 | `player.py` |
| `MODE_REQUEST_RETRY_S`（125） | `0.75` | — | `player.py` |
| `RECOVERY_SOFT_START_S`（126） | `0.8` | — | `player.py` |
| `RECOVERY_KICK_SETTLE_S`（127） | `0.25` | — | `player.py` |
| `RECOVERY_WALK_LIMIT_MPS`（128） | `0.5` | — | `player.py` |
| `WALK_SIDE_LIMIT_MPS`（131） | `0.85` | 指令整形：工程初值，非SDK的稳定性保证；暂停/罚下立即清零，不做缓停。 | `utils/motion_control.py` |
| `WALK_BACK_LIMIT_MPS`（132） | `0.8` | — | `utils/motion_control.py` |
| `WALK_NEAR_ROBOT_M`（133） | `1.0` | — | `player.py` |
| `WALK_NEAR_ROBOT_LIMIT_MPS`（134） | `0.6` | — | `player.py` |
| `WALK_TURN_LIMIT_RADPS`（135） | `1.2` | — | `utils/motion_control.py` |
| `WALK_TURN_SLOWDOWN`（136） | `0.4` | 转弯收紧速度包络，包络内低速指令不重复减速 | `utils/motion_control.py` |
| `WALK_ACCEL_MPS2`（137） | `2.5` | — | `utils/motion_control.py` |
| `WALK_YAW_ACCEL_RADPS2`（138） | `4.0` | — | `utils/motion_control.py` |
| `WALK_COMMAND_MAX_DT_S`（139） | `0.1` | — | `utils/motion_control.py` |
| `WALK_COMMAND_RESET_GAP_S`（140） | `0.4` | — | `utils/motion_control.py` |
| `GOAL_TARGET_DEPTH_M`（147） | `0.25` | 踢球目标点在球门内的深度 (m) | `utils/geom.py` |
| `BALL_OBSTACLE_RADIUS`（153） | `0.5` | 球的障碍半径 (m)；用于避障计算 | `utils/obstacles.py` |
| `OPPONENT_RADIUS`（154） | `0.55` | 对手机器人半径 (m) | `utils/obstacles.py` |
| `TEAMMATE_RADIUS`（155） | `0.48` | 队友机器人半径 (m) | `utils/obstacles.py` |
| `SAFETY_MARGIN`（156） | `0.22` | 通用安全余量 (m) | `utils/obstacles.py` |
| `GOAL_DEPTH`（158） | `0.6` | 球门深度 (m)；用于球门障碍建模 | `player.py`, `utils/obstacles.py`, `utils/rules.py` |
| `POST_RADIUS`（159） | `0.18` | 门柱半径 (m) | `utils/obstacles.py` |
| `NET_RADIUS`（160） | `0.20` | 球网半径 (m) | `utils/obstacles.py` |
| `NET_STEP`（161） | `0.35` | 球网离散化步长 (m) | `utils/obstacles.py` |
| `START_IGNORE`（163） | `0.0` | 起点忽略半径 (m)；起点附近障碍不参与规划 | `utils/obstacles.py` |
| `TARGET_IGNORE`（164） | `0.0` | 终点忽略半径 (m)；终点附近障碍不参与规划 | `utils/obstacles.py` |
| `USE_GLOBAL_PATH_PLANNER`（170） | `True` | 是否启用全局规划器；False 时回退到局部 VFH | `player.py` |
| `GLOBAL_GRID_RESOLUTION_M`（171） | `0.35` | 栅格分辨率 (m/格)；越小路径越精细，但计算量越大 | `utils/path_planner.py` |
| `GLOBAL_FIELD_MARGIN_M`（172） | `0.25` | 场地边界外扩余量 (m)；确保边界附近路径可行 | `utils/path_planner.py` |
| `GLOBAL_OBSTACLE_MARGIN_M`（173） | `0.10` | 障碍物膨胀余量 (m)；在障碍半径上额外扩大多少 | `player.py`, `utils/path_planner.py` |
| `GLOBAL_PATH_LOOKAHEAD_M`（174） | `0.9` | 从规划路径中提取前方多远的路径点 (m) | — |
| `PLAN_LOOKAHEAD`（180） | `1.2` | 前方探测射线长度 (m)；规划器"看"的范围 | `player.py` |
| `PLAN_CLEARANCE`（181） | `0.35` | 最小安全余量 (m)；候选方向前方必须大于此值 | `player.py` |
| `PLAN_STEP`（182） | `math.radians(15)` | 候选方向扫描步长 (rad)；越小方向越精细 | `player.py` |
| `PLAN_MAX_OFFSET`（183） | `math.radians(100)` | 最大偏离目标方向的角度 (rad)；扫描范围 ± 该值 | `player.py` |
| `KICK_TARGET_MARK_SIZE_M`（189） | `0.18` | — | `player.py` |
| `BALL_VELOCITY_WINDOW_S`（194） | `0.18` | ====================================================================== 球路观测与预判（初值是估计，运行时用无碰撞的官方位置样本校准） ====================================================================== | `utils/ball_motion.py` |
| `BALL_SAMPLE_MIN_DT_S`（195） | `0.025` | — | `tactics.py`, `utils/ball_motion.py` |
| `BALL_SAMPLE_MAX_GAP_S`（196） | `0.4` | — | `tactics.py`, `utils/ball_motion.py` |
| `BALL_MAX_OBSERVED_SPEED_MPS`（197） | `14.0` | — | `utils/ball_motion.py` |
| `BALL_TELEPORT_MARGIN_M`（198） | `0.45` | — | `utils/ball_motion.py` |
| `BALL_STOP_SPEED_MPS`（199） | `0.12` | — | `utils/ball_motion.py` |
| `BALL_VELOCITY_FILTER`（200） | `0.55` | — | `utils/ball_motion.py` |
| `BALL_DECEL_INITIAL_MPS2`（201） | `0.55` | — | `utils/ball_motion.py` |
| `BALL_DECEL_MIN_MPS2`（202） | `0.08` | — | `utils/ball_motion.py` |
| `BALL_DECEL_MAX_MPS2`（203） | `3.0` | — | `utils/ball_motion.py` |
| `BALL_DECEL_FILTER`（204） | `0.08` | — | `utils/ball_motion.py` |
| `BALL_FREE_ROLL_CLEARANCE_M`（205） | `1.0` | — | `utils/ball_motion.py` |
| `BALL_ROLL_MIN_SPEED_MPS`（206） | `0.5` | — | `utils/ball_motion.py` |
| `BALL_ROLL_MAX_TURN_RAD`（207） | `math.radians(12)` | — | `utils/ball_motion.py` |
| `BALL_PREDICTION_MAX_S`（208） | `2.0` | — | `tactics.py`, `utils/ball_motion.py` |
| `BALL_PREDICTION_STEP_S`（209） | `0.1` | — | `utils/ball_motion.py` |
| `BALL_PREDICTION_BOUNDARY_M`（210） | `0.08` | — | `utils/ball_motion.py` |
| `BALL_WALK_SPEED_MPS`（211） | `0.9` | 走路速度估计，不假设可冲刺 | `tactics.py`, `utils/ball_motion.py` |
| `BALL_INTERCEPT_REACH_M`（212） | `0.45` | — | `tactics.py`, `utils/ball_motion.py` |
| `BALL_CALIBRATION_LOG_S`（213） | `10.0` | — | `utils/ball_motion.py` |
| `BALL_KICK_SAMPLE_WINDOW_S`（214） | `3.0` | — | `utils/ball_motion.py` |
| `BALL_KICK_SAMPLE_MIN_SPEED_MPS`（215） | `0.8` | — | `utils/ball_motion.py` |
| `BALL_KICK_DIRECTION_TOL_RAD`（216） | `math.radians(25)` | — | `utils/ball_motion.py` |
| `BALL_KICK_SPEED_INITIAL_MPS`（217） | `0.6` | — | `tactics.py`, `utils/ball_motion.py` |
| `BALL_KICK_SPEED_PER_POWER`（218） | `0.9` | — | `tactics.py`, `utils/ball_motion.py` |
| `TRIANGLE_SPACING_M`（221） | `5.2` | 三人制战术：一人处理球，一人接应/封线，一人保护身后。 | `tactics.py` |
| `TRIANGLE_WIDTH_M`（222） | `2.0` | 接应靠近球路，减少长横传暴露时间。 | `tactics.py` |
| `ATTACK_SWEEPER_X`（223） | `-3.8` | — | — |
| `DEFEND_KEEPER_LINE_M`（224） | `0.5` | — | `main.py`, `tactics.py` |
| `DEFEND_KEEPER_Y_MARGIN_M`（225） | `0.25` | — | `player.py`, `tactics.py` |
| `DEFEND_COVER_DEPTH_M`（226） | `2.2` | — | `tactics.py` |
| `DEFEND_COVER_SEPARATION_M`（227） | `1.4` | — | `tactics.py` |
| `HOME_HALF_TRIGGER_X_M`（228） | `0.0` | 活球进入己方半场，立即覆盖前插/反抢等待分支。 | `player.py`, `tactics.py` |
| `HOME_COVER_FIELD_FRACTION`（229） | `0.25` | 从己方门线向前全场长度的1/4。 | — |
| `HOME_COVER_Y_LIMIT_M`（230） | `1.4` | 第二道保护守中路，随球侧移动但不追到边线。 | — |
| `POSSESSION_REACH_M`（231） | `1.4` | — | `tactics.py` |
| `POSSESSION_ADVANTAGE_M`（232） | `0.35` | — | `tactics.py` |
| `POSSESSION_HOLD_S`（233） | `0.8` | — | `tactics.py` |
| `COUNTERPRESS_S`（234） | `0.8` | 最长反抢窗口，仅战术转换，绝不用于放开裁判限制 | `tactics.py` |
| `COUNTERPRESS_REACH_M`（235） | `1.8` | — | — |
| `COUNTERPRESS_CONTACT_M`（236） | `0.75` | — | — |
| `COUNTERPRESS_BYPASS_M`（237） | `0.8` | — | — |
| `LOOSE_RACE_ADVANTAGE_S`（238） | `0.15` | 预计先到球即可出击，不要求先进入近球控制半径。 | `tactics.py` |
| `LOOSE_OPPONENT_CONTACT_M`（239） | `1.0` | — | `tactics.py` |
| `LOOSE_KICK_CONTACT_M`（240） | `0.9` | — | — |
| `LOOSE_CLEAR_MIN_X_M`（241） | `1.5` | — | `tactics.py` |
| `RETREAT_PREDICT_S`（242） | `0.45` | — | — |
| `RETREAT_SCREEN_M`（243） | `1.0` | — | — |
| `RETREAT_KEEPER_SPACE_M`（244） | `1.0` | — | — |
| `RETREAT_TURN_FIRST_RAD`（245） | `math.radians(65)` | — | `player.py` |
| `RETREAT_FACE_TRAVEL_M`（246） | `0.8` | — | `main.py`, `player.py` |
| `RECOVER_SIDE_REACH_M`（247） | `0.9` | 非我方控球时，侧前方90cm内直接衔接踢球，不先转身等待。 | `player.py` |
| `RECOVER_SIDE_KEEP_REACH_M`（248） | `1.0` | 已开始侧前方处理时给球位变化留10cm迟滞。 | `player.py` |
| `RECOVER_SIDE_MIN_LATERAL_M`（249） | `0.25` | — | `player.py` |
| `RECOVER_SIDE_GOALSIDE_MARGIN_M`（250） | `0.2` | 允许稍未越过球线即在侧面转身。 | `player.py` |
| `TACTIC_ROLE_KEEP_S`（251） | `0.55` | — | `tactics.py` |
| `TACTIC_INTERCEPT_KEEP_S`（252） | `0.45` | — | `tactics.py` |
| `TACTIC_BLOCKED_COST_S`（253） | `2.0` | — | `tactics.py` |
| `SHOT_MAX_DISTANCE_M`（254） | `8.0` | — | `tactics.py` |
| `SHOT_CENTRE_DISTANCE_M`（255） | `4.0` | 远射优先中央，近门才用更细的空侧瞄准。 | `tactics.py` |
| `SHOT_CLOSE_DISTANCE_M`（256） | `2.5` | — | — |
| `SHOT_LANE_CLEARANCE_M`（257） | `0.48` | — | — |
| `SHOT_TARGET_POST_MARGIN_M`（258） | `0.35` | — | `tactics.py` |
| `SHOT_POWER`（259） | `9.5` | 禁区外射门、正面解围：优先大脚向前。 | `main.py`, `player.py`, `tactics.py` |
| `CLEARANCE_POWER`（260） | `9.5` | 解围统一大脚，不再因近球侧身降为拨球力度。 | `player.py`, `tactics.py` |
| `DEFENSIVE_CHASE_KICK_REACH_M`（261） | `0.9` | 专属防守追球到近身再交给踢球任务，不在2m处提前减速。 | `player.py`, `tactics.py` |
| `DEFENSIVE_CHASE_RULE_STALL_S`（262） | `8.0` | 只为10秒无活动规则留余量，不使用普通1.6秒脱困抢占追球。 | `player.py` |
| `CLEARANCE_FOLLOW_REACH_M`（263） | `2.5` | 一脚未解出时，仍在此范围内即可连续请求第二脚。 | `player.py` |
| `CLEARANCE_RELEASE_X_M`（264） | `0.5` | 刚越中线但仍近身的回弹球，继续解围；远离后恢复普通进攻。 | `player.py` |
| `DEFENSE_CLEAR_WORSEN_M`（265） | `0.35` | 受压解围中球退后/逼近门口此距离，提前纠偏，不等静止。 | `player.py` |
| `DEFENSE_CLEAR_RECHECK_S`（266） | `0.75` | 威胁连续恶化时的刷新间隔，避免逐帧重启SDK。 | `player.py` |
| `DEFENSE_CLEAR_BACK_TOLERANCE_M`（267） | `0.1` | 向边路移动只允许此退后误差，才算有效解围进展。 | `player.py` |
| `DEFENSE_CLEAR_SWITCH_ADVANTAGE_M`（268） | `0.2` | 仅防守纠偏当帧降低交接余量，仍要求队友明显更近。 | `tactics.py` |
| `ADVANCE_POWER`（269） | `5.0` | — | — |
| `TACTIC_AUDIT_INTERVAL_S`（270） | `2.0` | — | `main.py` |
| `PASS_MIN_DISTANCE_M`（271） | `1.6` | 允许小范围短传，避免等待队友拉开过远。 | `tactics.py` |
| `PASS_MAX_DISTANCE_M`（272） | `8.0` | — | `tactics.py` |
| `PASS_LANE_CLEARANCE_M`（273） | `0.7` | — | `tactics.py` |
| `PASS_ARRIVAL_SPEED_MPS`（274） | `0.6` | — | `tactics.py` |
| `PASS_POWER_MIN`（275） | `1.0` | — | `tactics.py` |
| `PASS_POWER_MAX`（276） | `3.0` | — | `tactics.py` |
| `PASS_PRESSURE_M`（277） | `1.3` | — | — |
| `PASS_PROGRESS_MIN_M`（278） | `0.6` | — | `tactics.py` |
| `PASS_PLAN_HOLD_S`（279） | `4.0` | 缩短未出脚计划上限；球离脚后仍按球速估接球窗口。 | `tactics.py` |
| `PASS_FLIGHT_HOLD_S`（280） | `2.0` | — | `tactics.py` |
| `PASS_LAUNCH_DISTANCE_M`（281） | `0.25` | — | `tactics.py` |
| `PASS_LAUNCH_SPEED_MPS`（282） | `0.35` | — | `tactics.py` |
| `PASS_LAUNCH_DIRECTION_COS`（283） | `0.75` | — | `tactics.py` |
| `PASS_RUN_AHEAD_M`（284） | `2.0` | — | `tactics.py` |
| `PASS_RUN_HOLD_S`（285） | `3.0` | — | `tactics.py` |
| `PASS_LEAD_TIME_S`（286） | `0.45` | — | — |
| `PASS_LEAD_MAX_M`（287） | `0.7` | — | `tactics.py` |
| `LEAD_DEFEND_GOAL_MARGIN`（288） | `2` | — | — |
| `BALL_FAST_INTERCEPT_MPS`（289） | `0.8` | — | — |
| `BALL_KICK_ENGAGE_M`（290） | `2.0` | — | `player.py`, `tactics.py` |
| `SHOT_AIM_HOLD_S`（291） | `1.2` | — | `tactics.py` |
| `SHOT_AIM_SWITCH_CLEARANCE_M`（292） | `0.2` | — | `tactics.py` |
| `SHOT_AIM_RESET_M`（293） | `1.0` | — | `tactics.py` |
| `KEEPER_IDLE_SHUFFLE_S`（294） | `5.5` | 门将只在门线附近短横移，不参加普通向前脱困。 | `player.py` |
| `KEEPER_IDLE_SHUFFLE_M`（295） | `0.35` | — | `player.py` |
| `KEEPER_CLEAR_REACH_M`（296） | `1.25` | — | `player.py`, `tactics.py` |
| `KEEPER_SWEEP_REACH_M`（297） | `1.4` | — | — |
| `KEEPER_CONTEST_REACH_M`（298） | `2.6` | 近门慢球且门将明显更近时，主动出击解围。 | `tactics.py` |
| `KEEPER_CONTEST_ADVANTAGE_M`（299） | `0.45` | — | `tactics.py` |
| `KEEPER_ADVANCE_DEPTH_M`（300） | `0.8` | — | `tactics.py` |
| `KEEPER_ADVANCE_BALL_GAP_M`（301） | `0.55` | — | `tactics.py` |
| `KEEPER_FAST_SHOT_MPS`（302） | `0.8` | — | `player.py`, `tactics.py` |
| `KEEPER_INCOMING_VX_MPS`（303） | `-0.2` | — | `player.py`, `tactics.py` |
| `KEEPER_FOOT_REACH_M`（304） | `0.4` | — | `tactics.py` |
| `KEEPER_GOALSIDE_MARGIN_M`（305） | `0.2` | — | `player.py` |
| `KICKOFF_SIDE_ANGLE_RAD`（306） | `math.radians(45)` | — | `player.py` |
| `KICKOFF_PASS_ANGLE_RAD`（307） | `math.radians(45)` | 低力度向前斜推，主罚连续跟进，避免横传长时间暴露。 | `main.py` |
| `KICKOFF_RECEIVER_X_M`（308） | `-0.8` | 给行走惯性留半场余量，避免接应者在中线附近越界。 | `main.py` |
| `KICKOFF_RECEIVER_Y_M`（309） | `2.05` | — | `main.py` |
| `KICKOFF_FOLLOW_S`（310） | `4.0` | — | `tactics.py` |
| `KICKOFF_AUDIT_S`（311） | `0.25` | — | `main.py` |
| `KICKOFF_EVIDENCE_S`（312） | `8.0` | 取证窗口独立于4秒接应保持，不用于裁判放行。 | `main.py` |
| `PRESS_SUPPORT_LOOKAHEAD_S`（313） | `0.6` | — | `tactics.py` |
| `PRESS_SUPPORT_DEPTH_M`（314） | `0.8` | — | — |
| `PRESS_SUPPORT_WIDTH_M`（315） | `1.6` | — | — |
| `BALL_TURN_LATENCY_S_PER_RAD`（316） | `0.25` | 到球估计考虑转身；不假定机器人能瞬时变向。 | `utils/ball_motion.py` |
| `PASS_FLIGHT_ESTIMATE_SPEED_MPS`（317） | `1.5` | — | `tactics.py` |
| `PASS_INTERCEPT_FRACTIONS`（318） | `(0.25,0.5,0.75,1.0)` | — | `tactics.py` |
| `PASS_RACE_MARGIN_S`（319） | `0.15` | — | `tactics.py` |
| `RESTART_SUPPORT_DEPTH_M`（320） | `2.5` | — | `main.py` |
| `TACTIC_CLEARANCE_Y_M`（321） | `3.0` | — | `tactics.py` |
| `TACTIC_TARGET_REFRESH_M`（322） | `0.5` | — | — |
| `TACTIC_MIN_ACTION_HOLD_S`（323） | `0.35` | — | — |
| `RESTART_SAFE_PASS_POWER`（324） | `1.8` | — | — |
| `NAV_STALL_S`（327） | `0.8` | 寻路无进展时改道；这些计时不用于比赛放行。 | `player.py` |
| `NAV_PROGRESS_M`（328） | `0.18` | — | `player.py` |
| `NAV_DETOUR_LENGTH_M`（329） | `1.1` | — | `player.py` |
| `NAV_DETOUR_HOLD_S`（330） | `0.9` | — | `player.py` |
| `NAV_DETOUR_ARRIVE_M`（331） | `0.25` | — | `player.py` |
| `NAV_ROLE_ROTATE_S`（332） | `1.6` | — | `player.py` |
| `NAV_TARGET_CHANGE_M`（333） | `2.0` | — | `player.py` |
| `NAV_ESCAPE_ANGLES`（334） | `tuple(math.radians(a) for a in (60,-60,90,-90,120,-120,180))` | — | `player.py` |
| `TACTIC_RECOVERY_OFFSET_M`（335） | `1.2` | — | — |
| `READY_RETURN_X_M`（338） | `-0.65` | 重开回位、返场与门线救险 | `main.py` |
| `READY_RETURN_LANE_M`（339） | `2.5` | — | `main.py` |
| `READY_TEAM_SEPARATION_M`（340） | `0.85` | — | `main.py` |
| `GOAL_DANGER_DEPTH_M`（341） | `1.5` | — | `utils/rules.py` |
| `GOAL_DANGER_WIDTH_MARGIN_M`（342） | `0.6` | — | `tactics.py`, `utils/rules.py` |
| `GOAL_LINE_KICK_FIELD_MARGIN_M`（343） | `0.03` | — | `player.py` |
| `GOAL_CLEAR_SIDE_M`（344） | `2.8` | — | `player.py` |
| `GOAL_CLEAR_FORWARD_M`（345） | `4.0` | — | `tactics.py` |
| `GOAL_CLEAR_AIM_HOLD_S`（346） | `0.9` | — | `player.py` |
| `GOAL_CLEAR_AIM_RESET_M`（347） | `0.8` | — | `player.py` |
| `GOAL_CLEAR_SWITCH_ADVANTAGE_M`（348） | `0.25` | — | `player.py` |
| `GOAL_CLEAR_BLOCKED_M`（349） | `0.35` | — | `player.py` |
| `ACTIVE_REPOSITION_M`（350） | `0.75` | — | `player.py` |
| `ACTIVE_REPOSITION_MIN_BALL_M`（351） | `0.65` | — | `player.py` |
| `READY_PRESS_X_M`（354） | `-0.8` | 2026-11-18：比赛收益优先。净胜至少两球才收缩；落后全队前压。 | — |
| `READY_PRESS_WING_M`（355） | `2.3` | — | — |
| `READY_BASE_X_M`（356） | `-5.8` | — | `main.py` |
| `ATTACK_BASE_DEPTH_M`（357） | `4.5` | — | — |
| `ATTACK_BASE_LIMIT_X_M`（358） | `1.0` | — | — |
| `CHASE_BASE_DEPTH_M`（359） | `3.5` | — | — |
| `DEFEND_TRANSITION_X_M`（360） | `1.5` | — | — |
| `MARK_GOALSIDE_M`（361） | `0.85` | — | `tactics.py` |
| `MARK_SWITCH_COST_M`（362） | `0.5` | — | `tactics.py` |
| `PRESS_GOALSIDE_M`（363） | `0.55` | — | — |
| `PRESS_CONTEST_M`（364） | `1.4` | — | — |
| `TACKLE_ENGAGE_M`（365） | `2.0` | — | `tactics.py` |
| `TACKLE_REENGAGE_M`（366） | `2.5` | — | — |
| `TACKLE_GOALSIDE_MARGIN_M`（367） | `0.35` | — | `tactics.py` |
| `TACKLE_SWITCH_ADVANTAGE_M`（368） | `0.6` | 接近同一球时保留处理者，队友明显更近才接替。 | `tactics.py` |
| `CORNER_LANE_RADIUS_M`（369） | `0.85` | — | `main.py` |
| `CORNER_BALL_CLEAR_M`（370） | `1.3` | — | `main.py` |
| `CORNER_YIELD_STEP_M`（371） | `1.6` | — | `main.py` |
| `CORNER_SUPPORT_INSET_M`（372） | `2.4` | — | `main.py` |
| `TOUCHLINE_ZONE_M`（373） | `0.8` | — | `evaluation.py`, `tactics.py`, `utils/rules.py` |
| `LIVE_BALL_FIELD_MARGIN_M`（374） | `0.03` | — | `utils/rules.py` |
| `TOUCHLINE_ROBOT_EXCURSION_M`（375） | `0.85` | SDK实测球后接近到边线外约0.53m，留完成动作的空间 | `utils/rules.py` |
| `BOUNDARY_RETURN_DEPTH_M`（376） | `2.0` | — | `tactics.py` |
| `BOUNDARY_INWARD_M`（377） | `2.0` | — | `tactics.py` |
| `BOUNDARY_RECEIVE_INSET_M`（378） | `1.0` | — | `tactics.py` |
| `BOUNDARY_ARRIVAL_SPEED_MPS`（379） | `0.25` | — | `tactics.py` |
| `RESTART_INWARD_MIN_SIN`（380） | `0.5` | — | `utils/rules.py` |
| `PASS_RECEIVER_SPACE_M`（381） | `0.8` | — | `tactics.py` |
| `PASS_ABORT_LANE_M`（382） | `0.4` | — | `tactics.py` |
| `PASS_OVERSHOOT_M`（383） | `0.8` | — | `tactics.py` |
| `PASS_OFFLINE_M`（384） | `1.2` | — | `tactics.py` |
| `RECEIVE_CUSHION_OFFSET_M`（385） | `0.25` | — | `tactics.py` |
| `RECEIVE_REACH_M`（386） | `0.65` | — | `tactics.py` |
| `RECEIVE_SPEED_MPS`（387） | `0.7` | — | `player.py`, `tactics.py` |
| `RECEIVE_LOOKAHEAD_S`（388） | `0.45` | — | — |
| `PASS_MIN_FLIGHT_S`（389） | `0.35` | — | — |
| `PASS_RECEIVE_GRACE_S`（390） | `1.2` | — | `tactics.py` |
| `PASS_READY_TOL_M`（391） | `0.45` | — | `tactics.py` |
| `CONTROL_HOLD_S`（392） | `0.22` | — | `evaluation.py` |
| `CONTROL_REACH_M`（393） | `0.9` | — | `evaluation.py` |
| `CONTROL_ADVANTAGE_M`（394） | `0.15` | — | `evaluation.py` |
| `CONTROL_LOSS_S`（395） | `1.2` | — | `evaluation.py` |
| `EVENT_CLEARANCE_TRAVEL_M`（396） | `1.5` | — | `evaluation.py` |
| `EVENT_CLEARANCE_MARGIN_M`（397） | `0.4` | — | `evaluation.py` |
| `EVENT_WINDOW_S`（398） | `6.0` | — | `evaluation.py` |
| `EVENT_BOUNDARY_RECOVER_M`（399） | `1.0` | — | `evaluation.py` |
| `EVENT_HISTORY_LIMIT`（400） | `200` | — | `evaluation.py` |
| `REWARD_RECEIVE`（401） | `0.2` | — | `evaluation.py`, `tactics.py` |
| `REWARD_LOSS`（402） | `-0.2` | — | `evaluation.py`, `tactics.py` |
| `REWARD_INTERCEPT`（403） | `0.3` | — | `evaluation.py` |
| `REWARD_DISPOSSESSED`（404） | `-0.3` | — | `evaluation.py`, `tactics.py` |
| `REWARD_BOUNDARY_SAVE`（405） | `0.3` | — | `evaluation.py` |
| `REWARD_CLEARANCE`（406） | `0.6` | — | `evaluation.py` |
| `REWARD_PENALTY`（407） | `-0.5` | — | `evaluation.py` |
| `REWARD_GOAL`（408） | `1.0` | — | `evaluation.py` |
| `GOAL_RESCUE_BACK_MARGIN_M`（409） | `0.1` | — | `player.py`, `utils/rules.py` |
| `GOAL_RESCUE_POST_MARGIN_M`（410） | `0.25` | — | `player.py`, `utils/rules.py` |
| `SHOT_BOX_POWER`（413） | `8.5` | 对方禁区内射门，保留近门准确性。 | `player.py` |
| `SHOT_FOOT_REACH_M`（414） | `0.8` | 对方半场脚下球优先射门；仅无压迫首脚允许短调。 | `player.py` |
| `SHOT_FOLLOW_REACH_M`（415） | `1.2` | 首脚后球仍近身时继续补射，任务结束也不重新准备。 | `player.py` |
| `SIDE_TACKLE_POWER`（416） | `6.5` | 侧身近球抢断：先改变球路，不等完整正面调整。 | `player.py`, `tactics.py` |
| `SIDE_TACKLE_REACH_M`（417） | `0.9` | — | `player.py` |
| `SIDE_TACKLE_FORWARD_COS`（418） | `0.5` | — | `player.py` |
| `SHOT_PRESSURE_DISTANCE_M`（419） | `2.5` | 对手距球或机器人不超过此值，立即请求出脚。 | `player.py` |
| `URGENT_STRIKE_REACH_M`（420） | `1.0` | 压迫近身响应，见大脚响应记录 | `player.py` |
| `URGENT_STRIKE_RETRY_S`（421） | `2.0` | 压迫近身响应，见大脚响应记录 | `player.py` |
| `SHOT_SETUP_MAX_S`（422） | `0.45` | 无压迫时仅允许一次短调整，不能无限等站位。 | `player.py` |
| `SHOT_SETUP_RESET_M`（423） | `0.8` | — | `player.py` |
| `SHOT_SETUP_REACH_M`（424） | `1.3` | — | `player.py` |
| `SHOT_SETUP_LATERAL_M`（425） | `0.3` | — | `player.py` |
| `SHOT_SETUP_BEHIND_M`（426） | `0.1` | — | `player.py` |
| `SHOT_SETUP_BALL_SPEED_MPS`（427） | `0.35` | — | `player.py` |
| `SHOT_SETUP_HEADING_TOL_RAD`（428） | `math.radians(15)` | 无压迫调整时同时对准出球方向。 | `player.py` |
| `ATTACK_SUPPORT_BALL_GAP_M`（429） | `1.15` | — | `tactics.py` |
| `ATTACK_SUPPORT_HANDLER_GAP_M`（430） | `0.85` | — | `tactics.py` |
| `ATTACK_SHOT_LANE_RADIUS_M`（431） | `0.65` | — | `tactics.py` |
| `ATTACK_SHOT_LANE_STEP_M`（432） | `0.8` | — | `main.py`, `tactics.py` |
| `DEFENSE_SCREEN_DISTANCE_M`（433） | `1.8` | 第二名前场人封球到己方门的线路。 | `tactics.py` |
| `DEFENSE_SCREEN_KEEPER_GAP_M`（434） | `1.2` | — | `tactics.py` |
| `DEFENSE_SCREEN_Y_LIMIT_M`（435） | `1.6` | — | `tactics.py` |
| `RESTART_RECEIVER_ADVANCE_M`（436） | `2.5` | — | `main.py` |
| `RESTART_RECEIVER_WIDTH_M`（437） | `2.0` | — | `main.py` |
| `OUR_HALF_THROW_RECEIVER_DISTANCE_SCALE`（438） | `1.6` | 我方半场边线球：接应点距主罚球员增加60%，仍钳制在场内。 | `main.py` |
| `RESTART_RECEIVER_LANE_GAP_M`（439） | `0.95` | 接应者让出实际出球及主罚接近通道，宽于门球挡线检测。 | `main.py` |
| `RESTART_RECEIVER_YIELD_STEP_M`（440） | `1.2` | 已挡在通道上时先向侧面就近让开。 | `main.py` |

## 附录 C. 全部源码类与函数定位

### `src/__init__.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| — | — | 仅包标记或导出 |

### `src/evaluation.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| `MatchEvaluation` | 15 | 类 |
| `MatchEvaluation.__init__` | 16 | 方法 |
| `MatchEvaluation.award` | 29 | 方法 |
| `MatchEvaluation.start_pass` | 36 | 方法 |
| `MatchEvaluation.record_kick` | 40 | 方法 |
| `MatchEvaluation.finish_pass` | 49 | 方法 |
| `MatchEvaluation.update` | 57 | 方法 |

### `src/framework/__init__.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| — | — | 仅包标记或导出 |

### `src/framework/agent.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| `_PlatformLogHandler` | 37 | 类 |
| `_PlatformLogHandler.__init__` | 47 | 方法 |
| `_PlatformLogHandler.emit` | 51 | 方法 |
| `SoccerAgentMixin` | 67 | 类 |
| `SoccerAgentMixin.play` | 97 | 方法 |
| `SoccerAgentMixin.init_store` | 105 | 方法 |
| `SoccerAgentMixin.__init__` | 112 | 方法 |
| `SoccerAgentMixin._create_backends` | 129 | 方法 |
| `SoccerAgentMixin._setup_logging` | 137 | 方法 |
| `SoccerAgentMixin.on_agent_activated` | 158 | 方法 |
| `SoccerAgentMixin.on_agent_close` | 162 | 方法 |

### `src/framework/config.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| `SoccerConfig` | 24 | 类 |
| `SoccerConfig.__post_init__` | 35 | 方法 |
| `SoccerConfig.player_ids` | 45 | 方法 |
| `SoccerConfig.from_env` | 49 | 方法 |
| `_default_opponent_robot_names` | 72 | 函数 |
| `_parse_robot_names` | 78 | 函数 |
| `_normalize` | 85 | 函数 |
| `_parse_int` | 92 | 函数 |
| `_parse_float` | 98 | 函数 |

### `src/framework/debugdraw.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| `install` | 31 | 函数 |
| `begin_frame` | 42 | 函数 |
| `flush` | 47 | 函数 |
| `point` | 52 | 函数 |
| `cube` | 57 | 函数 |
| `arrow` | 62 | 函数 |
| `line` | 67 | 函数 |
| `text` | 73 | 函数 |
| `_RosDrawSink` | 78 | 类 |
| `_RosDrawSink.__init__` | 81 | 方法 |
| `_RosDrawSink.begin` | 90 | 方法 |
| `_RosDrawSink.flush` | 94 | 方法 |
| `_RosDrawSink._new` | 106 | 方法 |
| `_RosDrawSink._rgba` | 121 | 方法 |
| `_RosDrawSink.point` | 125 | 方法 |
| `_RosDrawSink.cube` | 134 | 方法 |
| `_RosDrawSink.arrow` | 143 | 方法 |
| `_RosDrawSink.line` | 158 | 方法 |
| `_RosDrawSink.text` | 168 | 方法 |

### `src/framework/game_codec.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| `game_control_state_from_json` | 33 | 函数 |
| `game_control_state_from_dict` | 43 | 函数 |
| `team_state_from_dict` | 65 | 函数 |
| `player_state_from_dict` | 84 | 函数 |
| `_json_int` | 95 | 函数 |
| `_json_str` | 102 | 函数 |
| `_json_bool` | 109 | 函数 |

### `src/framework/log_publisher.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| `install` | 18 | 函数 |
| `_RosLogHandler` | 39 | 类 |
| `_RosLogHandler.__init__` | 42 | 方法 |
| `_RosLogHandler.emit` | 56 | 方法 |

### `src/framework/robot_backend.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| `RobotBackend` | 34 | 类 |
| `RobotBackend.__init__` | 40 | 方法 |
| `RobotBackend.close` | 72 | 方法 |
| `RobotBackend.mode` | 94 | 方法 |
| `RobotBackend.fall_down_state` | 99 | 方法 |
| `RobotBackend.fall_down_recoverable` | 104 | 方法 |
| `RobotBackend.set_velocity` | 111 | 方法 |
| `RobotBackend.kick` | 133 | 方法 |
| `RobotBackend.release_kick` | 154 | 方法 |
| `RobotBackend.request_mode` | 170 | 方法 |
| `RobotBackend.get_up` | 176 | 方法 |
| `RobotBackend._enqueue` | 184 | 方法 |
| `RobotBackend._worker_loop` | 189 | 方法 |
| `RobotBackend._poll_mode` | 211 | 方法 |
| `RobotBackend._poll_fall_down_state` | 223 | 方法 |
| `RobotBackend._exec_set_mode` | 240 | 方法 |
| `RobotBackend._exec_get_up` | 249 | 方法 |

### `src/framework/ros_source.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| `RosContextSource` | 45 | 类 |
| `RosContextSource.__init__` | 53 | 方法 |
| `RosContextSource.start` | 80 | 方法 |
| `RosContextSource.stop` | 97 | 方法 |
| `RosContextSource.get_snapshot` | 104 | 方法 |
| `RosContextSource._create_subscriptions` | 117 | 方法 |
| `RosContextSource._make_pose_cb` | 154 | 方法 |
| `RosContextSource._make_pose_cb.callback` | 155 | 函数 |
| `RosContextSource._ball_cb` | 165 | 方法 |
| `RosContextSource._game_cb` | 175 | 方法 |
| `RosContextSource._robot_topic` | 191 | 方法 |
| `RosContextSource._team_topic` | 196 | 方法 |
| `RosContextSource._join` | 200 | 方法 |
| `RosContextSource._qos` | 204 | 方法 |
| `RosContextSource._create_node` | 216 | 方法 |
| `RosContextSource._start_spin` | 224 | 方法 |
| `RosContextSource._spin` | 232 | 方法 |
| `RosContextSource._stop_spin` | 242 | 方法 |
| `RosContextSource._destroy_node` | 253 | 方法 |

### `src/framework/runtime.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| `ContextSource` | 37 | 类 |
| `ContextSource.start` | 40 | 方法 |
| `ContextSource.stop` | 42 | 方法 |
| `ContextSource.get_snapshot` | 44 | 方法 |
| `SoccerRuntime` | 47 | 类 |
| `SoccerRuntime.__init__` | 57 | 方法 |
| `SoccerRuntime.start` | 80 | 方法 |
| `SoccerRuntime.stop` | 100 | 方法 |
| `SoccerRuntime._close_backends` | 110 | 方法 |
| `SoccerRuntime._loop` | 125 | 方法 |
| `SoccerRuntime._tick` | 143 | 方法 |
| `SoccerRuntime._draw_world` | 166 | 方法 |
| `SoccerRuntime._draw_facing` | 188 | 方法 |
| `SoccerRuntime._draw_field` | 200 | 方法 |
| `SoccerRuntime._log_heartbeat` | 233 | 方法 |
| `SoccerRuntime._build_context` | 252 | 方法 |
| `SoccerRuntime._fresh_game` | 269 | 方法 |
| `SoccerRuntime._fresh_ball` | 278 | 方法 |
| `SoccerRuntime._fresh_robot` | 285 | 方法 |

### `src/framework/types.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| `CompetitionType` | 43 | 类 |
| `GamePhase` | 49 | 类 |
| `GameState` | 56 | 类 |
| `SetPlay` | 64 | 类 |
| `Penalty` | 74 | 类 |
| `KickingTeam` | 89 | 类 |
| `Pose2D` | 101 | 类 |
| `FieldDimensions` | 108 | 类 |
| `BallState` | 145 | 类 |
| `RobotState` | 153 | 类 |
| `PlayerState` | 160 | 类 |
| `TeamState` | 168 | 类 |
| `GameControlState` | 183 | 类 |
| `GameControlState.get_team_state` | 200 | 方法 |
| `GameControlState.get_player_state` | 206 | 方法 |
| `Context` | 219 | 类 |
| `WorldSnapshot` | 236 | 类 |

### `src/main.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| `Phase` | 43 | 类 |
| `get_phase` | 54 | 函数 |
| `get_set_play_type` | 92 | 函数 |
| `SoccerSimAgent` | 118 | 类 |
| `SoccerSimAgent.init_store` | 123 | 方法 |
| `SoccerSimAgent.play` | 148 | 方法 |
| `_clear_normal_sticky` | 298 | 函数 |
| `_update_restart` | 302 | 函数 |
| `_configure_rules` | 334 | 函数 |
| `_player_dist_to_ball` | 368 | 函数 |
| `_fallen_time_cost` | 378 | 函数 |
| `_select_closest_attacker` | 382 | 函数 |
| `_act_normal` | 402 | 函数 |
| `_restart_receive_target` | 464 | 函数 |
| `_act_our_kickoff` | 505 | 函数 |
| `_act_our_restart` | 535 | 函数 |
| `_act_opp_kickoff` | 572 | 函数 |
| `_act_our_set_play` | 576 | 函数 |
| `_restart_taker` | 586 | 函数 |
| `_act_our_corner` | 602 | 函数 |
| `_act_our_corner.projection` | 608 | 函数 |
| `_act_our_corner.off_lane` | 611 | 函数 |
| `_act_opp_set_play` | 655 | 函数 |
| `_wait_restart` | 659 | 函数 |
| `_act_ready` | 696 | 函数 |
| `_draw_teammate_marker` | 738 | 函数 |
| `_analyze_and_draw` | 759 | 函数 |

### `src/param.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| — | — | 仅包标记或导出 |

### `src/player.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| `_heading_clearance` | 48 | 函数 |
| `_behind_ball` | 72 | 函数 |
| `Player` | 88 | 类 |
| `Player.__init__` | 92 | 方法 |
| `Player.is_kicking` | 176 | 方法 |
| `Player.pose` | 181 | 方法 |
| `Player.mode` | 189 | 方法 |
| `Player.is_fallen` | 195 | 方法 |
| `Player.fall_down_state` | 199 | 方法 |
| `Player.penalty` | 205 | 方法 |
| `Player.is_penalized` | 213 | 方法 |
| `Player.set_velocity` | 220 | 方法 |
| `Player._motion_allowed` | 269 | 方法 |
| `Player.stop` | 274 | 方法 |
| `Player.kick` | 283 | 方法 |
| `Player._restart_power` | 398 | 方法 |
| `Player.plan_kick` | 441 | 方法 |
| `Player._goal_target_for_direction` | 463 | 方法 |
| `Player._in_backfield` | 479 | 方法 |
| `Player._draw_kick_target` | 489 | 方法 |
| `Player.release_kick` | 504 | 方法 |
| `Player.kick_can_score` | 515 | 方法 |
| `Player.request_mode` | 545 | 方法 |
| `Player.get_up` | 559 | 方法 |
| `Player.ensure_ready` | 572 | 方法 |
| `Player.face_to` | 626 | 方法 |
| `Player.reset_navigation` | 634 | 方法 |
| `Player._navigation_target` | 651 | 方法 |
| `Player.walk_to` | 685 | 方法 |
| `Player._path_waypoint` | 815 | 方法 |
| `Player._plan_heading` | 826 | 方法 |
| `Player.clearance_target` | 858 | 方法 |
| `Player.clearance_target.clearance` | 866 | 函数 |
| `Player.strike_power` | 887 | 方法 |
| `Player._shot_under_pressure` | 910 | 方法 |
| `Player.urgent_strike_ready` | 918 | 方法 |
| `Player._prepare_unpressured_shot` | 933 | 方法 |
| `Player.chase_defensively` | 964 | 方法 |
| `Player.shot_priority_ready` | 999 | 方法 |
| `Player.clearance_followup_ready` | 1011 | 方法 |
| `Player.play_ball` | 1021 | 方法 |
| `Player.defend_goal` | 1060 | 方法 |
| `Player.recovery_side_ready` | 1092 | 方法 |
| `Player.turn_and_clear` | 1113 | 方法 |
| `Player.recover_position` | 1126 | 方法 |
| `Player.receive_ball` | 1144 | 方法 |
| `Player.block_path_projection` | 1156 | 方法 |
| `Player.attack` | 1182 | 方法 |
| `Player.guard` | 1207 | 方法 |
| `Player.support` | 1235 | 方法 |
| `Player.wait_away` | 1265 | 方法 |
| `Player.recover_inactivity` | 1276 | 方法 |
| `Player.recover_inactivity.goal_gap` | 1324 | 函数 |
| `Player.take_kickoff` | 1418 | 方法 |
| `Player.move_to_position` | 1461 | 方法 |
| `Player._angular` | 1476 | 方法 |

### `src/tactics.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| `distance` | 17 | 函数 |
| `point_of` | 21 | 函数 |
| `lane_clearance` | 25 | 函数 |
| `attacking_support_discs` | 39 | 函数 |
| `Intent` | 52 | 类 |
| `PassPlan` | 60 | 类 |
| `TeamTactics` | 71 | 类 |
| `TeamTactics.__init__` | 72 | 方法 |
| `TeamTactics.reset` | 101 | 方法 |
| `TeamTactics._update_possession` | 125 | 方法 |
| `TeamTactics.start_kickoff_followup` | 152 | 方法 |
| `TeamTactics._loose_ball_race` | 160 | 方法 |
| `TeamTactics.start_opponent_restart_pressure` | 195 | 方法 |
| `TeamTactics._restart_pressure` | 202 | 方法 |
| `TeamTactics._kickoff_central_defense` | 222 | 方法 |
| `TeamTactics._loose_clear_target` | 253 | 方法 |
| `TeamTactics.score_margin` | 266 | 方法 |
| `TeamTactics._protect_lead` | 274 | 方法 |
| `TeamTactics._choose_attacker` | 277 | 方法 |
| `TeamTactics._update_teammate_velocity` | 309 | 方法 |
| `TeamTactics._update_pass` | 324 | 方法 |
| `TeamTactics._goal_target` | 370 | 方法 |
| `TeamTactics._pass_option` | 389 | 方法 |
| `TeamTactics._start_pass` | 454 | 方法 |
| `TeamTactics._receive_target` | 463 | 方法 |
| `TeamTactics._ball_intent` | 472 | 方法 |
| `TeamTactics._marking` | 505 | 方法 |
| `TeamTactics._keeper_target` | 537 | 方法 |
| `TeamTactics._cover_target` | 558 | 方法 |
| `TeamTactics._tackle_intent` | 577 | 方法 |
| `TeamTactics._choose_tackler` | 585 | 方法 |
| `TeamTactics.prepare_defensive_chase` | 597 | 方法 |
| `TeamTactics._plan_defensive_chase` | 633 | 方法 |
| `TeamTactics.plan` | 649 | 方法 |

### `src/utils/__init__.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| — | — | 仅包标记或导出 |

### `src/utils/ball_motion.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| `BallMotion` | 15 | 类 |
| `BallMotion.__init__` | 16 | 方法 |
| `BallMotion.speed` | 31 | 方法 |
| `BallMotion.reset` | 34 | 方法 |
| `BallMotion._clear_of_robots` | 43 | 方法 |
| `BallMotion.update` | 48 | 方法 |
| `BallMotion.observe_kick_request` | 105 | 方法 |
| `BallMotion._sample_kick` | 113 | 方法 |
| `BallMotion.predict` | 133 | 方法 |
| `BallMotion.intercept` | 147 | 方法 |
| `BallMotion.crossing_y` | 168 | 方法 |
| `BallMotion.power_for_distance` | 183 | 方法 |

### `src/utils/geom.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| `clamp` | 17 | 函数 |
| `normalize_angle` | 21 | 函数 |
| `deg2rad` | 25 | 函数 |
| `rad2deg` | 30 | 函数 |
| `dist` | 35 | 函数 |
| `angle_to` | 39 | 函数 |
| `opponent_goal` | 44 | 函数 |
| `own_goal` | 49 | 函数 |
| `own_goal_area_center` | 54 | 函数 |
| `clamp_inside_field` | 62 | 函数 |

### `src/utils/motion_control.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| `WalkCommand` | 11 | 类 |
| `WalkCommand.__init__` | 12 | 方法 |
| `WalkCommand.reset` | 15 | 方法 |
| `WalkCommand.shape` | 20 | 方法 |
| `WalkCommand._utilization` | 58 | 方法 |
| `WalkCommand.record` | 63 | 方法 |

### `src/utils/obstacles.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| `Obstacle` | 35 | 类 |
| `collect_obstacles` | 41 | 函数 |
| `goal_obstacles` | 67 | 函数 |
| `_sample_segment` | 92 | 函数 |
| `detour` | 110 | 函数 |
| `_first_blocking_obstacle` | 128 | 函数 |
| `_choose_side` | 153 | 函数 |
| `_via_point` | 166 | 函数 |

### `src/utils/path_planner.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| `plan_global_path` | 24 | 函数 |
| `_bounds` | 92 | 函数 |
| `_clamp_point` | 98 | 函数 |
| `_to_idx` | 109 | 函数 |
| `_to_xy` | 116 | 函数 |
| `_neighbors` | 123 | 函数 |
| `_blocked` | 135 | 函数 |
| `_heuristic` | 142 | 函数 |
| `_reconstruct` | 146 | 函数 |
| `_smooth_path` | 163 | 函数 |
| `_sign` | 179 | 函数 |

### `src/utils/rules.py`

| 名称 | 定义行 | 类型 |
| --- | ---: | --- |
| `bounds` | 18 | 函数 |
| `live_ball_access` | 44 | 函数 |
| `goal_danger` | 51 | 函数 |
| `segment_clear` | 58 | 函数 |
| `legal_target` | 69 | 函数 |
| `legal_target` | 74 | 函数 |
| `legal_target` | 78 | 函数 |
| `legal_target.clip` | 81 | 函数 |
| `legal_target.legal` | 83 | 函数 |
| `safe_velocity` | 98 | 函数 |
| `safe_velocity.valid` | 107 | 函数 |
| `safe_push_direction` | 140 | 函数 |

## 附录 D. 全部测试方法定位

### `tests/test_action_refinements.py`（12 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `ActionRefinements.test_world_acceleration_reverse_and_immediate_official_stop` | 25 |
| `ActionRefinements.test_sideways_turn_and_post_recovery_speed_envelopes` | 42 |
| `ActionRefinements.test_observed_getting_up_never_repeats_or_requests_walk` | 63 |
| `ActionRefinements.test_unknown_state_does_not_start_walk_and_requests_are_throttled` | 80 |
| `ActionRefinements.test_boundary_pass_has_infield_receiver_and_locked_passer` | 92 |
| `ActionRefinements.test_boundary_fallback_is_short_inward_and_restart_angle_has_margin` | 110 |
| `ActionRefinements.test_pending_pass_aborts_blocked_lane_and_launched_pass_aborts_overshoot` | 125 |
| `ActionRefinements.test_receive_does_not_kick_ball_away_before_control_is_confirmed` | 140 |
| `ActionRefinements.test_pass_receiver_runs_downstream_of_fast_ball` | 150 |
| `ActionRefinements.test_receive_confirmation_releases_plan_and_resumes_ball_action` | 157 |
| `ActionRefinements.test_intercepted_pass_releases_receiver_to_contest` | 184 |
| `ActionRefinements.test_same_number_opponent_still_limits_close_contact_speed` | 199 |

### `tests/test_active_goalkeeping.py`（7 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `ActiveGoalkeeping.test_goalkeeper_attacks_dribbler_even_during_expired_retreat` | 35 |
| `ActiveGoalkeeping.test_nearer_field_defender_keeps_challenge_and_keeper_steps_out_to_narrow_angle` | 44 |
| `ActiveGoalkeeping.test_fast_shot_does_not_send_keeper_chasing_away_from_trajectory` | 53 |
| `ActiveGoalkeeping.test_ball_at_feet_is_cleared_even_with_fast_incoming_estimate` | 62 |
| `ActiveGoalkeeping.test_keeper_cannot_start_second_kick_while_teammate_clears` | 68 |
| `ActiveGoalkeeping.test_active_kick_gets_time_to_approach_before_inactivity_repositions` | 77 |
| `ActiveGoalkeeping.test_official_restart_release_immediately_assigns_press_and_second_cover` | 91 |

### `tests/test_aggressive_roles.py`（13 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `AggressiveRoles.test_box_shot_and_long_shot_powers_reach_backend` | 40 |
| `AggressiveRoles.test_wide_ball_outside_box_uses_full_power` | 50 |
| `AggressiveRoles.test_home_clearance_uses_full_power_from_front_or_side` | 55 |
| `AggressiveRoles.test_clearance_at_contact_never_waits_for_shot_alignment` | 66 |
| `AggressiveRoles.test_pressure_aborts_optional_alignment_immediately` | 76 |
| `AggressiveRoles.test_safe_alignment_has_a_deadline_and_does_not_cancel_active_kick` | 86 |
| `AggressiveRoles.test_attack_has_one_striker_and_one_forward_runner_outside_shot_lane` | 101 |
| `AggressiveRoles.test_second_defender_screens_shot_line_and_takes_over_when_ball_reaches_him` | 113 |
| `AggressiveRoles.test_handoff_releases_later_list_player_before_starting_new_task` | 126 |
| `AggressiveRoles.test_restarts_assign_unique_taker_receiver_cover_and_opponent_roles` | 143 |
| `AggressiveRoles.test_every_penalty_combination_keeps_only_available_players_in_roles` | 164 |
| `AggressiveRoles.test_two_player_own_kickoff_preserves_last_cover` | 180 |
| `AggressiveRoles.test_restart_roles_degrade_for_every_available_player_combination` | 190 |

### `tests/test_center_kickoff.py`（10 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `CenterKickoff.test_first_command_goes_straight_to_center_without_diagonal_setup` | 33 |
| `CenterKickoff.test_approach_turn_and_kick_happen_in_that_order` | 45 |
| `CenterKickoff.test_turn_does_not_restart_walking_when_position_jitters` | 60 |
| `CenterKickoff.test_left_and_right_only_change_turn_direction_not_approach_route` | 69 |
| `CenterKickoff.test_actual_sdk_kick_is_not_cancelled_for_small_position_changes` | 84 |
| `CenterKickoff.test_same_center_target_does_not_follow_ball_observation_jitter` | 93 |
| `CenterKickoff.test_sdk_near_midline_guard_and_normal_half_margin_are_preserved` | 100 |
| `CenterKickoff.test_stopped_and_penalized_players_never_continue_the_sequence` | 112 |
| `CenterKickoff.test_turn_wait_is_not_replaced_with_generic_random_repositioning` | 126 |
| `CenterKickoff.test_velocity_integration_reaches_turn_then_kick_without_path_planning` | 134 |

### `tests/test_clearance_followup.py`（6 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `ClearanceFollowup.test_missed_first_request_keeps_immediate_full_power_followup` | 27 |
| `ClearanceFollowup.test_finished_task_can_request_second_kick_between_two_and_two_point_five_meters` | 37 |
| `ClearanceFollowup.test_keeper_first_clearance_can_follow_blocked_ball_outside_penalty_area` | 48 |
| `ClearanceFollowup.test_short_rebound_over_midline_becomes_priority_shot_at_feet` | 60 |
| `ClearanceFollowup.test_followup_ends_when_ball_is_clear_far_or_officially_stopped` | 68 |
| `ClearanceFollowup.test_better_placed_teammate_can_take_second_opportunity_exclusively` | 79 |

### `tests/test_clearance_lanes.py`（4 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `ClearanceLanes.test_blocked_same_side_uses_other_forward_lane` | 17 |
| `ClearanceLanes.test_clearance_does_not_aim_through_teammate` | 26 |
| `ClearanceLanes.test_empty_field_clearance_heads_upfield_without_short_diagonal_exit` | 32 |
| `ClearanceLanes.test_equally_clear_lanes_keep_direction_but_new_block_can_change_it` | 36 |

### `tests/test_compliance.py`（48 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `ComplianceTests.test_set_stops_fallen_and_persistent_kicks` | 64 |
| `ComplianceTests.test_stopped_overrides_ready` | 67 |
| `ComplianceTests.test_initial_finished_and_missing_game` | 71 |
| `ComplianceTests.test_penalized_no_recovery_or_local_return` | 74 |
| `ComplianceTests.test_fallen_cancels_kick_and_recovers_when_allowed` | 79 |
| `ComplianceTests.test_missing_pose_stops` | 84 |
| `ComplianceTests.test_missing_ball_stops_persistent_kicks` | 87 |
| `ComplianceTests.test_unknown_restart_owner_stops` | 90 |
| `ComplianceTests.test_opponent_restarts_never_kick` | 92 |
| `ComplianceTests.test_ready_own_half_and_outside_circle` | 101 |
| `ComplianceTests.test_only_one_own_restart_taker` | 109 |
| `ComplianceTests.test_kickoff_taker_can_finish_approach_inside_midline_margin` | 112 |
| `ComplianceTests.test_sdk_outside_touchline_margin_returns_to_field` | 126 |
| `ComplianceTests.test_restart_taker_replaced_while_repositioning` | 134 |
| `ComplianceTests.test_all_restarts_push_and_restriction_persists_after_release` | 144 |
| `ComplianceTests.test_shot_allowed_only_beyond_margin` | 159 |
| `ComplianceTests.test_new_restart_replaces_origin` | 164 |
| `ComplianceTests.test_direct_motion_exports_fail_closed` | 169 |
| `ComplianceTests.test_opponent_restart_screen_stays_outside_official_avoidance_circle` | 174 |
| `ComplianceTests.test_inactivity_triggers_real_retreat` | 181 |
| `ComplianceTests.test_missing_ball_cancels_direct_kick` | 187 |
| `ComplianceTests.test_running_get_up_is_not_resubmitted_or_overwritten` | 190 |
| `ComplianceTests.test_unrecoverable_fall_waits_for_official_recoverable` | 201 |
| `ComplianceTests.test_recovered_player_requests_walk_without_circular_wait` | 207 |
| `ComplianceTests.test_getting_up_state_does_not_repeat_recovery_even_if_recoverable` | 216 |
| `ComplianceTests.test_guard_escapes_near_goal_without_heading_into_net` | 221 |
| `ComplianceTests.test_ready_returns_from_opponent_half_without_stopping_to_turn` | 236 |
| `ComplianceTests.test_ready_transition_discards_attack_detour` | 255 |
| `ComplianceTests.test_returned_player_immediately_joins_attack_wing` | 262 |
| `ComplianceTests.test_goal_line_live_ball_triggers_immediate_clearance` | 281 |
| `ComplianceTests.test_goal_line_rescue_never_overrides_official_stop_or_penalty` | 294 |
| `ComplianceTests.test_goal_line_failed_kick_repositions_and_teammate_takes_over` | 303 |
| `ComplianceTests.test_goal_line_reposition_is_cancelled_by_set` | 323 |
| `ComplianceTests.test_ready_does_not_treat_ball_near_goal_as_active_play` | 331 |
| `ComplianceTests.test_replanning_detour_preserves_restart_exclusion` | 336 |
| `ComplianceTests.test_goal_line_emergency_still_obeys_stop_penalty_and_opponent_restart` | 344 |
| `ComplianceTests.test_stalled_navigation_changes_route_and_expires` | 351 |
| `ComplianceTests.test_ball_on_goal_line_never_changes_to_ready_without_official_state` | 360 |
| `ComplianceTests.test_tactical_plan_retains_restart_shot_gate` | 365 |
| `GeometryTests.test_opponent_half_circle_escape_has_tangent_route` | 374 |
| `GeometryTests.test_boundary_projection_does_not_reenter_restart_circle` | 382 |
| `GeometryTests.test_velocity_cannot_cross_circle_or_boundary_or_half` | 388 |
| `GeometryTests.test_inside_circle_retreat_has_positive_radial_speed` | 393 |
| `GeometryTests.test_safe_push_avoids_both_goals_including_corners` | 396 |
| `GeometryTests.test_astar_no_diagonal_cut_and_no_blocked_goal` | 404 |
| `GeometryTests.test_half_field_path_never_returns_to_opponent_side` | 411 |
| `BallMotionTests.test_motion_predicts_ahead_and_resets_on_official_ready` | 419 |
| `BallMotionTests.test_teleport_not_fitted_as_ball_roll` | 429 |

### `tests/test_contest_continuity.py`（4 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `ContestContinuity.test_near_equal_distances_do_not_interrupt_tackler_each_frame` | 31 |
| `ContestContinuity.test_bypassed_tackler_yields_immediately_to_goalside_teammate` | 43 |
| `ContestContinuity.test_possession_estimate_loss_keeps_available_handler_candidate` | 53 |
| `ContestContinuity.test_loose_ball_prediction_jitter_preserves_winning_handler` | 63 |

### `tests/test_defensive_chase.py`（13 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `DefensiveChase.test_neighbor_turn_and_body_direction_do_not_reduce_chase_command` | 28 |
| `DefensiveChase.test_normal_walking_keeps_existing_near_robot_limit` | 41 |
| `DefensiveChase.test_owner_is_locked_and_other_events_go_to_remaining_players` | 48 |
| `DefensiveChase.test_only_rule_inactivity_margin_can_interrupt_stalled_chaser` | 61 |
| `DefensiveChase.test_sdk_is_not_started_at_two_meters_and_starts_at_near_ball` | 69 |
| `DefensiveChase.test_premature_non_clearance_sdk_task_is_released_only_once` | 80 |
| `DefensiveChase.test_existing_clearance_followup_is_not_taken_over_by_chase` | 88 |
| `DefensiveChase.test_other_players_old_clearance_event_cannot_cancel_locked_chase` | 95 |
| `DefensiveChase.test_penalty_or_fall_reassigns_the_locked_task` | 105 |
| `DefensiveChase.test_stop_restart_and_missing_ball_cancel_exclusive_chase` | 116 |
| `DefensiveChase.test_rule_boundary_can_still_stop_full_speed_request` | 125 |
| `DefensiveChase.test_chase_does_not_call_normal_navigation_or_preparation` | 131 |
| `DefensiveChase.test_ball_leaving_own_half_ends_chase_without_flag_leak` | 140 |

### `tests/test_defensive_clearance_recovery.py`（14 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `DefensiveClearanceRecovery.test_retreating_ball_refreshes_before_two_seconds_and_replans_aim` | 38 |
| `DefensiveClearanceRecovery.test_retreating_ball_updates_real_activity_but_not_clearance_budget` | 50 |
| `DefensiveClearanceRecovery.test_worsening_refresh_does_not_repeat_for_same_ball_or_each_frame` | 59 |
| `DefensiveClearanceRecovery.test_forward_clearance_progress_starts_new_retry_window` | 69 |
| `DefensiveClearanceRecovery.test_safe_outward_movement_counts_but_backward_diagonal_does_not` | 77 |
| `DefensiveClearanceRecovery.test_lateral_approach_to_goal_opening_also_triggers_correction` | 84 |
| `DefensiveClearanceRecovery.test_four_seconds_of_bad_progress_yields_task_despite_robot_moving` | 91 |
| `DefensiveClearanceRecovery.test_still_ball_keeps_existing_two_second_refresh` | 102 |
| `DefensiveClearanceRecovery.test_front_half_ball_retreat_keeps_original_progress_and_shooting` | 109 |
| `DefensiveClearanceRecovery.test_second_defender_covers_even_when_possession_estimate_is_ours_or_loose` | 124 |
| `DefensiveClearanceRecovery.test_second_player_resumes_attack_as_soon_as_home_pressure_is_gone` | 136 |
| `DefensiveClearanceRecovery.test_corrective_handoff_requires_advantage_and_releases_old_task_first` | 143 |
| `DefensiveClearanceRecovery.test_worsening_does_not_change_handler_without_better_teammate` | 161 |
| `DefensiveClearanceRecovery.test_stopped_and_opponent_restart_cancel_without_corrective_kick` | 167 |

### `tests/test_defensive_cover.py`（3 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `DefensiveCover.test_far_mark_does_not_pull_second_defender_out_of_own_box` | 14 |
| `DefensiveCover.test_long_support_turns_to_travel_before_facing_ball` | 31 |
| `DefensiveCover.test_live_goal_mouth_ball_brings_third_player_back_even_if_possession_seems_ours` | 38 |

### `tests/test_entry_corner_pressure.py`（10 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `EntryCornerPressure.test_ready_direct_diagonal_entry_reaches_central_layers` | 38 |
| `EntryCornerPressure.test_unblocked_corner_keeps_one_stable_nearest_taker` | 59 |
| `EntryCornerPressure.test_blocked_corner_switches_to_robot1_and_clears_actual_lane` | 70 |
| `EntryCornerPressure.test_unavailable_robot1_cannot_be_selected_for_corner` | 101 |
| `EntryCornerPressure.test_touchline_corner_queue_yields_infield_on_both_sides` | 113 |
| `EntryCornerPressure.test_robot1_reposition_does_not_reselect_inactive_taker` | 132 |
| `EntryCornerPressure.test_close_holder_is_tackled_while_another_player_covers_goal` | 151 |
| `EntryCornerPressure.test_distant_defender_targets_ball_instead_of_goalside_waiting_point` | 158 |
| `EntryCornerPressure.test_stationary_live_ball_repositions_quickly_towards_play` | 166 |
| `EntryCornerPressure.test_ball_progress_resets_stall_without_robot_movement` | 176 |

### `tests/test_home_half_defense.py`（10 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `HomeHalfDefense.test_own_half_possession_does_not_order_automatic_retreat` | 30 |
| `HomeHalfDefense.test_score_never_enables_parking` | 36 |
| `HomeHalfDefense.test_losing_ball_keeps_one_challenger_and_one_outlet_pressure` | 44 |
| `HomeHalfDefense.test_only_one_field_player_keeps_press_and_goal_cover` | 51 |
| `HomeHalfDefense.test_expired_counterpress_does_not_disable_challenge` | 58 |
| `HomeHalfDefense.test_full_clearance_precedes_ours_theirs_and_loose_side_turn` | 65 |
| `HomeHalfDefense.test_old_pass_lock_cannot_delay_nearest_home_clearer` | 82 |
| `HomeHalfDefense.test_active_sdk_side_task_is_updated_without_release_or_turn_wait` | 91 |
| `HomeHalfDefense.test_half_line_limits_home_clearance_priority` | 108 |
| `HomeHalfDefense.test_defensive_approach_has_no_behind_ball_offset_or_turn_gate` | 115 |

### `tests/test_kickoff_link.py`（7 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `KickoffLink.test_taker_starts_low_power_control_push_without_waiting` | 26 |
| `KickoffLink.test_first_kick_matches_ready_receiver_side_and_uses_minimum_power` | 33 |
| `KickoffLink.test_released_ball_in_own_half_keeps_nearer_taker_and_one_recoverer` | 47 |
| `KickoffLink.test_receiver_never_delays_center_kickoff_and_set_still_stops_everyone` | 58 |
| `KickoffLink.test_timeout_without_ball_movement_does_not_lock_far_receiver` | 65 |
| `KickoffLink.test_official_release_keeps_taker_sdk_task_and_push_heading` | 71 |
| `KickoffLink.test_nearer_receiver_can_take_over_without_two_kickers` | 85 |

### `tests/test_loose_ball.py`（7 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `LooseBallScenarios.test_winning_race_overrides_expired_retreat_and_stale_opponent_possession` | 34 |
| `LooseBallScenarios.test_slow_free_ball_is_chased_before_near_ball_clearance` | 44 |
| `LooseBallScenarios.test_opponent_wins_race_keeps_recovery` | 60 |
| `LooseBallScenarios.test_keeper_can_sweep_with_replacement_cover` | 66 |
| `LooseBallScenarios.test_leading_two_goals_still_clears_free_ball` | 76 |
| `LooseBallScenarios.test_blocked_center_chooses_forward_or_wide_clearance` | 83 |
| `LooseBallScenarios.test_opponent_reaching_ball_cancels_race_without_reopening_counterpress` | 92 |

### `tests/test_possession_prediction.py`（4 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `PossessionPrediction.test_turning_changes_arrival_time_for_same_distance` | 15 |
| `PossessionPrediction.test_crossing_ball_uses_future_point_instead_of_chasing_old_position` | 22 |
| `PossessionPrediction.test_open_looking_pass_rejected_when_opponent_can_arrive_first` | 29 |
| `PossessionPrediction.test_near_ball_shoots_even_with_blocked_goal_and_long_distance` | 38 |

### `tests/test_recovery_side_shot.py`（12 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `RecoverySideShotTests.test_left_and_right_front_side_kick_without_waiting_for_turn_or_center` | 36 |
| `RecoverySideShotTests.test_kick_continues_while_diagonal_position_and_body_angle_change` | 53 |
| `RecoverySideShotTests.test_side_level_slightly_before_ball_line_can_already_kick` | 65 |
| `RecoverySideShotTests.test_started_side_kick_has_reach_hysteresis_and_continuous_kick` | 70 |
| `RecoverySideShotTests.test_existing_near_sdk_handler_is_not_cancelled_for_side_option` | 83 |
| `RecoverySideShotTests.test_close_handler_is_not_replaced_by_more_distant_side_player` | 93 |
| `RecoverySideShotTests.test_far_or_bypassed_player_does_not_get_side_shot` | 100 |
| `RecoverySideShotTests.test_attacking_possession_does_not_enable_recovery_shot` | 107 |
| `RecoverySideShotTests.test_loose_contested_ball_kicks_without_transition_or_goal_threat` | 111 |
| `RecoverySideShotTests.test_same_sdk_handler_changes_to_side_kick_without_cancel_or_turn` | 119 |
| `RecoverySideShotTests.test_side_kick_only_starts_within_ninety_centimeters` | 138 |
| `RecoverySideShotTests.test_stop_penalty_restart_and_missing_data_never_start_turn_or_kick` | 145 |

### `tests/test_restart_power.py`（15 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `RestartPowerTests.test_clear_goal_kick_uses_9_5_on_final_safe_direction` | 40 |
| `RestartPowerTests.test_near_and_distant_teammate_on_actual_ray_reduce_goal_kick` | 46 |
| `RestartPowerTests.test_teammate_behind_ball_or_outside_corridor_does_not_block` | 54 |
| `RestartPowerTests.test_unknown_teammate_pose_keeps_conservative_power` | 62 |
| `RestartPowerTests.test_outside_field_extension_does_not_block_actual_route` | 66 |
| `RestartPowerTests.test_goal_kick_still_checks_team_route_after_ball_leaves_origin` | 72 |
| `RestartPowerTests.test_other_requested_restarts_get_individual_increased_powers` | 79 |
| `RestartPowerTests.test_strength_does_not_remove_inward_throw_or_goal_direction_guard` | 89 |
| `RestartPowerTests.test_throw_in_half_selects_power_on_both_touchlines_and_at_midline` | 103 |
| `RestartPowerTests.test_own_half_throw_keeps_power_after_release_and_midline_crossing` | 113 |
| `RestartPowerTests.test_opponent_box_level_throw_reduces_power_on_both_sidelines` | 126 |
| `RestartPowerTests.test_box_level_throw_keeps_original_zone_after_ball_moves` | 135 |
| `RestartPowerTests.test_phase_release_preserves_kind_and_ready_clears_it` | 143 |
| `RestartPowerTests.test_free_kick_and_normal_shot_remain_unchanged` | 162 |
| `RestartPowerTests.test_stop_and_opponent_restart_never_receive_stronger_kick` | 170 |

### `tests/test_restart_receiver_lane.py`（4 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `RestartReceiverLane.test_receiver_leaves_actual_restart_ray_on_both_touchlines` | 37 |
| `RestartReceiverLane.test_blocking_receiver_yields_locally_instead_of_walking_along_ray` | 52 |
| `RestartReceiverLane.test_goal_kick_gets_full_power_after_receiver_has_yielded` | 58 |
| `RestartReceiverLane.test_receiver_navigation_contains_constraint_against_recrossing_outlet` | 65 |

### `tests/test_restart_screen.py`（5 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `RestartScreen.test_opponent_kickoff_keeps_legal_central_screen` | 24 |
| `RestartScreen.test_opponent_goal_kick_does_not_force_everyone_to_own_penalty_area` | 41 |
| `RestartScreen.test_ready_already_has_two_central_layers_before_opponent_kicks` | 49 |
| `RestartScreen.test_powerful_central_kick_bypasses_front_but_back_defender_takes_over` | 58 |
| `RestartScreen.test_ready_returns_facing_route_and_preserves_final_positions` | 78 |

### `tests/test_shot_and_goal_watch.py`（3 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `ShotAndGoalWatch.test_close_shot_uses_open_side_of_central_keeper` | 16 |
| `ShotAndGoalWatch.test_keeper_stays_available_after_short_idle_and_shuffles_on_line` | 29 |
| `ShotAndGoalWatch.test_unfaced_pursuit_turns_towards_travel` | 53 |

### `tests/test_shot_priority.py`（15 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `ShotPriority.test_foot_ball_shoots_before_side_turn_or_alignment` | 28 |
| `ShotPriority.test_existing_sdk_task_switches_from_side_turn_without_cancel` | 38 |
| `ShotPriority.test_failed_task_near_rebound_immediately_requests_followup_shot` | 46 |
| `ShotPriority.test_unlaunched_pass_cannot_lock_out_foot_shooter` | 58 |
| `ShotPriority.test_launched_receiver_can_shoot_when_ball_arrives_at_feet` | 66 |
| `ShotPriority.test_existing_shooter_survives_small_distance_sort_changes` | 74 |
| `ShotPriority.test_no_shot_priority_in_own_half_or_official_restart` | 84 |
| `ShotPriority.test_shot_priority_keeps_bounded_inactivity_reposition` | 94 |
| `ShotPriority.test_unpressured_foot_ball_keeps_shooter_and_allows_short_setup` | 102 |
| `ShotPriority.test_unpressured_shooter_turns_to_goal_then_shoots_without_waiting_deadline` | 113 |
| `ShotPriority.test_opponent_enters_during_foot_setup_shoots_that_frame_and_stays_committed` | 126 |
| `ShotPriority.test_pressure_radius_covers_ball_and_shooter_on_all_sides` | 145 |
| `ShotPriority.test_unpressured_foot_setup_expires_even_without_position_progress` | 157 |
| `ShotPriority.test_unpressured_aligned_foot_ball_shoots_immediately` | 166 |
| `ShotPriority.test_fast_foot_ball_does_not_wait_for_safe_setup` | 172 |

### `tests/test_tactics.py`（30 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `TacticalScenarios.test_score_modes_never_park_for_one_goal_lead_or_late_clock` | 28 |
| `TacticalScenarios.test_attack_support_advances_while_keeper_covers_when_losing` | 37 |
| `TacticalScenarios.test_ready_all_players_move_towards_midfield_from_deep_positions` | 46 |
| `TacticalScenarios.test_goal_cover_intercepts_without_avoiding_incoming_ball` | 52 |
| `TacticalScenarios.test_corner_taker_can_finish_sdk_step_beyond_end_line` | 64 |
| `TacticalScenarios.test_near_fast_goal_danger_immediately_assigns_keeper_clearance` | 73 |
| `TacticalScenarios.test_touchline_restart_sdk_approach_is_not_cancelled_at_observed_pose` | 95 |
| `TacticalScenarios.test_kickoff_support_does_not_retreat_to_own_goal` | 104 |
| `TacticalScenarios.test_keeper_contests_near_goal_ball_before_distant_teammates` | 113 |
| `TacticalScenarios.test_three_unique_man_marks_with_ball_goal_blocking` | 123 |
| `TacticalScenarios.test_sideline_ball_can_be_kicked_inward_from_outside` | 136 |
| `TacticalScenarios.test_excursion_only_for_active_ball_access_and_clears_on_ready` | 145 |
| `TacticalScenarios.test_launched_pass_has_exclusive_receiver_and_passer_releases_ball` | 155 |
| `TacticalScenarios.test_distant_pass_receiver_does_not_create_second_receiver` | 166 |
| `TacticalScenarios.test_loose_ball_in_own_half_keeps_goal_cover` | 176 |
| `TacticalScenarios.test_historical_receiver_owner_does_not_end_moving_pass` | 181 |
| `TacticalScenarios.test_receive_movement_does_not_avoid_incoming_ball` | 192 |
| `TacticalScenarios.test_keeper_is_allowed_to_be_first_defender` | 199 |
| `TacticalScenarios.test_goal_line_kick_survives_short_step_behind_line` | 207 |
| `TacticalScenarios.test_goal_pocket_does_not_override_opponent_restart` | 216 |
| `TacticalScenarios.test_fast_ball_is_intercepted_before_sdk_kick` | 223 |
| `TacticalScenarios.test_near_fast_ball_keeps_continuous_sdk_control` | 233 |
| `TacticalScenarios.test_defense_keeps_goal_cover_against_decoy_mark` | 246 |
| `TacticalScenarios.test_ready_outside_player_directly_targets_formation` | 254 |
| `EvaluationScenarios.test_official_goals_and_penalties_count_once` | 271 |
| `EvaluationScenarios.test_intercept_and_dispossessed_require_confirmed_owner_change` | 279 |
| `EvaluationScenarios.test_completed_pass_and_missed_pass_not_per_frame_rewards` | 285 |
| `EvaluationScenarios.test_clearance_credited_only_after_ball_exits_penalty_area` | 294 |
| `EvaluationScenarios.test_boundary_rescue_credited_after_return_to_infield` | 302 |
| `EvaluationScenarios.test_goal_line_position_never_awards_goal` | 309 |

### `tests/test_transitions.py`（9 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `TransitionScenarios.test_kickoff_release_contests_close_ball_and_preserves_rule_origin` | 41 |
| `TransitionScenarios.test_loss_keeps_pressing_before_and_after_old_counterpress_deadline` | 68 |
| `TransitionScenarios.test_lost_then_loose_then_theirs_does_not_restart_counterpress_window` | 76 |
| `TransitionScenarios.test_bypassed_player_immediately_falls_back` | 88 |
| `TransitionScenarios.test_regain_and_phase_reset_clear_transition` | 98 |
| `TransitionScenarios.test_goal_line_clearance_overrides_expired_counterpress` | 110 |
| `TransitionScenarios.test_advanced_keeper_also_turns_and_recovers` | 118 |
| `TransitionScenarios.test_goalside_defender_approaches_after_counterpress_without_distance_gate` | 126 |
| `TransitionScenarios.test_recovery_turns_towards_route_then_uses_forward_speed` | 139 |

### `tests/test_walk_speed.py`（8 项）

| 测试类 / 方法 | 定义行 |
| --- | ---: | --- |
| `WalkSpeedTests.test_partial_speed_is_not_reduced_again_inside_turn_envelope` | 33 |
| `WalkSpeedTests.test_full_straight_sideways_and_backward_limits_are_unchanged` | 41 |
| `WalkSpeedTests.test_fast_turn_brakes_before_yaw_without_a_velocity_jump` | 53 |
| `WalkSpeedTests.test_turn_exit_does_not_accelerate_past_remaining_yaw_envelope` | 66 |
| `WalkSpeedTests.test_contact_and_recovery_limits_also_keep_turn_margin` | 76 |
| `WalkSpeedTests.test_rotating_body_and_direction_changes_respect_output_envelope` | 84 |
| `WalkSpeedTests.test_explicit_stop_clears_speed_and_turn_memory_immediately` | 93 |
| `WalkSpeedTests.test_command_gap_does_not_restore_old_cruise_speed` | 102 |

静态合计：23 个源码文件、24 个测试文件、330 个参数定义、259 个测试方法。

259项隔离测试通过；防守追球实速、接触、稳定性和按压迫射门效果尚未仿真验证。
<!-- GENERATED_APPENDICES_END -->
