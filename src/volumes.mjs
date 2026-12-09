// 全书各卷的卷号、名称、内容范围与分卷 PDF，摘自仓库 README 的卷表。
// 左侧目录（astro.config.mjs）、首页目录（VolumeList）与章首的卷信息（PageTitle）都从这里取。
export const PDF_BASE = 'https://github.com/Michael-Jetson/Robotics_Tutorial/releases/latest/download';
export const BOOK_PDF = `${PDF_BASE}/book.pdf`;

export const VOLUMES = [
	{ no: '卷首', dir: '前言与记号约定', name: '前言与记号约定', scope: '前言、主要符号与记号约定、术语对照表、矩阵求导附录', size: '' },
	{ no: '卷一', dir: '数学基础', name: '数学基础', scope: '绪论；线性代数与矩阵论、常微分方程、凸优化、概率与贝叶斯推断、三维空间刚体运动、李群与李代数', size: '2 部 7 章', pdf: 'vol_math.pdf' },
	{ no: '卷二', dir: '状态估计', name: '状态估计', scope: '概率推断与因子图；线性高斯滤波与平滑；非线性与非高斯；流形滤波（ESKF 与不变滤波）；批量优化与变分；参数估计；连续时间与高维估计', size: '8 部 22 章', pdf: 'vol_state_estimation.pdf' },
	{ no: '卷三', dir: 'SLAM与感知', name: 'SLAM 与感知', scope: '相机、IMU、激光、雷达与事件相机模型；视觉与激光里程计、回环检测、多源融合定位；学习时代的 SLAM、高斯泼溅 SLAM 与开放世界空间感知', size: '2 部 25 章', pdf: 'vol_slam.pdf' },
	{ no: '卷四', dir: '移动规划与决策', name: '移动规划与决策', scope: '时空轨迹规划、采样控制（路径积分与 MPPI）、不确定性规划与 POMDP、微分博弈、多机器人分布式协同', size: '1 部 17 章', pdf: 'vol_planning.pdf' },
	{ no: '卷五', dir: '控制理论', name: '控制理论', scope: '经典控制；状态空间理论；最优控制与 LQR/LQG；非线性与安全控制；模型预测控制；数值最优控制与可达性', size: '6 部 32 章', pdf: 'vol_control.pdf' },
	{ no: '卷六', dir: '机器人学基础', name: '机器人学基础', scope: '运动学、刚体与接触动力学、关节与操作空间控制、阻抗与力控、轨迹优化与 MPC、全身控制；机械臂、足式与移动复合机器人专题', size: '9 部 50 章', pdf: 'vol_robotics_foundations.pdf' },
	{ no: '卷七', dir: '强化学习运动控制', name: '强化学习运动控制', scope: '强化学习理论；并行仿真、奖励与课程、Sim2Real、特权学习、运动模仿、四足/轮足/人形全身控制与移动操作', size: '2 部 36 章', pdf: 'vol_rl_motion.pdf' },
];

export const byDir = Object.fromEntries(VOLUMES.map((v) => [v.dir, v]));
