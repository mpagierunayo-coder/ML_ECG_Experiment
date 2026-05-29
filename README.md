# 基于一维残差卷积神经网络（1D-ResNet）的心电心跳信号多分类研究

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/)
[![PyTorch 2.9](https://img.shields.io/badge/pytorch-2.9-orange.svg)](https://pytorch.org/)

本仓库开源了一套基于一维残差卷积神经网络（1D-ResNet）的心电心跳脉冲序列（ECG）自动多分类研究系统。针对实际心电监测中样本类别严重长尾分布的痛点（最少类仅占 3.56%），本项目引入了自适应反比损失加权机制（Weighted Cross Entropy Loss）。经过在独立的 20,000 条心电测试集上的量化评估，模型达成了 **98.07% 的总体准确率**与 **94.78% 的宏观 F1-Score**，特别是极高风险的少数类（Class 1.0）召回率达到了 **94.80%**，具备极高的临床筛查应用价值。

---

## 🗺️ 网络拓扑拓扑架构

本项目设计的模型为典型的 1D-ResNet（基于 ResNet-18/34 的 BasicBlock 思想，针对一维序列进行轻量化剪裁）。其网络架构如下图所示，包含宏观维度流转（Side A）与微观残差块逻辑（Side B）：

![1D-ResNet Architecture](analysis_data/resnet1d_architecture_redesigned.png)

### 架构设计核心亮点：
1. **Side A (宏观维度演变)**：输入为包含单通道一维长度为 205 的心电样本 `[Batch, 1, 205]`。经过首层 Stem 投影和三次通道倍增/长度减半的 Stage 处理，利用 `AdaptiveAvgPool1d(1)` 将时序维度压扁，最终通过多层分类器映射输出 4 个类别的预测得分。
2. **Side B (微观残差细节)**：每个 ResidualBlock1D 内部包含两层 Kernel Size = 3 的一维卷积。跳跃分支（Shortcut Path）在通道数及步长匹配时直接短接（Identity Bypass），在通道数不同或步长 `stride=2` 时通过 $1 \times 1$ 一维卷积（Kernel Size = 1）进行下采样对齐，彻底解决了深层网络的退化与梯度消失问题。

---

## 📂 项目文件清单与作用

```bash
├── data/                       # 数据集存放目录（已通过 .gitignore 屏蔽大文件）
├── models/                     # 权重保存目录
│   └── best_model.pth          # 最优模型预训练权重（仅 1.03 MB，可直接载入推理）
├── analysis_data/              # 数据分析结果与图片资产
│   ├── resnet1d_architecture_redesigned.png # 最新设计的高清学术网络结构图
│   ├── 10_training_curves.png  # 训练与验证集收敛曲线
│   ├── 11_confusion_matrix.png # 测试集混淆矩阵热力图
│   ├── 实验报告_1D_ResNet.md   # 详细的实验研究报告（Markdown版）
│   └── draw_architecture_solution_a.py # 生成高清结构图的 Python 绘图代码
├── split_data.py               # 原始数据集分层切分脚本（8:2）
├── analyze_data.py             # 原始数据形态学探索与可视化分析脚本
├── train_model.py              # 一维残差网络构建、自适应加权损失配置及训练核心代码
├── evaluate_model.py           # 模型离线指标评估与单样本边缘端推理时延测试脚本
├── error_and_solutions_log.md  # 详细排错与设计日志
└── README.md                   # 本说明文件
```

---

## 🛠️ 软硬件物理环境配置

模型训练及推理性能评测基于以下物理平台完成：
* **硬件环境**：NVIDIA GeForce RTX 5060 Laptop GPU (8GB) / AMD64 16-Core CPU
* **操作系统**：Windows 11
* **核心环境**：Python 3.11 / PyTorch 2.9.1 + cu128 / CUDA 12.8
* **依赖库**：NumPy 1.26.0 / Pandas 2.1.2 / Scikit-learn 1.8.0 / Matplotlib 3.8.0

---

## 🚀 快速使用指南

### 1. 准备数据
从本地源导入原始心电脉冲 CSV 文件 `train.csv` 至项目根目录。执行以下命令，按照 $8:2$ 的比例对 100,000 条心电样本进行分层抽样划分：
```bash
python split_data.py
```
这将在 `data/` 目录下生成 `TrainSet.csv` 和 `TestSet.csv`。

### 2. 原始数据分析与波形探索
运行分析脚本，对心跳的样本分布、不同类别的平均波形形态、方差特征以及时序相关性进行可视化探索：
```bash
python analyze_data.py
```
生成的分析图表将保存在 `analysis_data/` 目录中。

### 3. 启动模型训练
执行训练脚本。程序将自动计算各类别的反比自适应梯度损失权重，并加载 AdamW 优化器、Patience = 8 的早停保护与自动学习率衰减策略开始训练：
```bash
python train_model.py
```
模型将会在每个 Epoch 的验证集损失达到历史新低时自动将最优权重覆盖保存至 `models/best_model.pth`。

### 4. 离线评估与时延验证
直接加载保存的最优权重 `best_model.pth`，在独立的 20,000 条独立测试集上进行全指标评估：
```bash
python evaluate_model.py
```
该脚本还将随机提取单条心电数据，循环 1000 次计算模型在 CPU/GPU 上的平均推理时延（Latency）。

---

## 📊 实验成果与评估指标

### 1. 测试集分类报告量化分析（表 6-1）

| 类别标签 (Label) | 精确率 (Precision) | 召回率 (Recall) | F1-Score | 测试样本数 (Support) |
| :---: | :---: | :---: | :---: | :---: |
| **Class 0.0 (正常心跳)** | 99.47% | 97.68% | 98.57% | 12,866 |
| **Class 1.0 (异常 1)** | 73.05% | 94.80% | 82.52% | 712 |
| **Class 2.0 (异常 2)** | 98.38% | 98.59% | 98.49% | 2,840 |
| **Class 3.0 (其它异常)** | 99.30% | 99.66% | 99.50% | 3,582 |
| **总体准确率 (Accuracy)** | - | - | **98.07%** | 20,000 |
| **宏观平均 (Macro Avg)** | **92.55%** | **97.68%** | **94.77%** | 20,000 |
| **加权平均 (Weighted Avg)**| **98.34%** | **98.07%** | **98.15%** | 20,000 |

### 2. 混淆矩阵（表 6-2）与分类交叉深度剖析
从混淆矩阵数据可以看到，针对数量最少、漏判代价最高的高危异常类别 Class 1.0（712例真实样本），系统仅漏诊了 37 例，达到了 **94.80% 的超高召回率**。虽然其精确率（73.05%）相比其他类稍低（即有 240 例正常样本被误警为异常），但在临床辅助普筛场景下，低漏诊（高召回）所带来的诊断安全性要远远重于高精确度，轻微误判可通过医生二次复核滤除。

### 3. 边缘端部署可行性评测
轻量化的 1D-ResNet 平均单样本推理时延仅为 **0.0302 毫秒**（即 **30.2 微秒**）。这一极佳的实时处理性能，证明该算法模型完全具备在计算资源和功耗受限的便携式心电监护仪或智能运动手环上进行本地部署的能力。
