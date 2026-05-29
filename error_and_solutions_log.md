# 项目执行问题与排错日志 (Error and Solutions Log)

为了保证后续开发的严谨性以及避免重复犯错，本文件记录了项目执行过程中发现的警告或报错及其解决方案。

---

## 记录 1：Matplotlib 绘图时中文字符缺失警告 (UserWarning: Glyph missing)

### 1. 问题描述
在运行重排版绘图脚本 `draw_architecture_solution_a.py` 时，由于系统或 Matplotlib 的默认字体（如 `DejaVu Sans`）不包含中文字符集，导致终端抛出了大量警告：
```
UserWarning: Glyph 23439 (\N{CJK UNIFIED IDEOGRAPH-5B8F}) missing from font(s) DejaVu Sans.
UserWarning: Glyph 35266 (\N{CJK UNIFIED IDEOGRAPH-89C2}) missing from font(s) DejaVu Sans.
...
```
这会导致最终生成的图片 `resnet1d_architecture_redesigned.png` 中的中文汉字（例如“（宏观架构）”和“（残差块细节）”）无法正确渲染，显示为小方块或乱码。

### 2. 解决方案
在绘图脚本中进行了如下优化：
* **去中文国际化处理**：鉴于深度学习学术报告与论文的规范性，将大图标题和子标题全部替换为标准的纯英文描述，去除了括号中的中文翻译，即：
  * `"Side A: Macro Architecture (宏观架构)"` $\to$ `"Side A: Macro Architecture"`
  * `"Side B: 1D Residual Block Detail (残差块细节)"` $\to$ `"Side B: 1D Residual Block Detail"`
* **测试与验证**：修改后重新运行脚本，终端无任何警告输出，图像渲染极其清晰完美。

### 3. 防范与规范 (以后不再犯)
在今后的绘图和可视化工作中：
1. **优先使用纯英文**：对于任何面向学术、作业或技术汇报的流程图，优先且默认采用纯英文标注，既显专业又避免跨系统字体兼容性问题。
2. **强制指定字体集**：如果后续必须生成带中文的图表，必须在 Python 脚本开头明确添加支持中文的 Windows 系统常规字体（例如黑体或微软雅黑）：
   ```python
   import matplotlib.pyplot as plt
   plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']  # 优先微软雅黑或黑体
   plt.rcParams['axes.unicode_minus'] = False  # 正常显示负号
   ```

---

## 记录 2：实验报告中混淆矩阵与评估指标报表数据不一致 (Data Consistency Issue)

### 1. 问题描述
在审核 `实验报告_1D_ResNet.docx` 和 `实验报告_1D_ResNet.md` 时，发现评估指标表（表 6-1）中的某些精确率（Precision）和召回率（Recall）数值与混淆矩阵（表 6-2）无法完全闭环对齐：
* **Class 1.0 (异常1)**：混淆矩阵中预测为 Class 1.0 的总数为 $240+675+9+0 = 924$，分类报告中却写成 Precision = `73.13%`（实际计算值为 $675/924 \approx 73.05\%$）。
* **Class 2.0 (异常2)**：混淆矩阵中实际为 Class 2.0 的总数（Support）为 2840，分类报告中写 Recall = `98.63%`（实际计算值为 $2800/2840 \approx 98.59\%$）。
* **Macro Avg (宏观平均)**：由于单项指标的微小舍入和统计错误，导致算得的 Macro Precision、Macro Recall 与 Macro F1-Score 与混淆矩阵逆推数值出现了 $0.02\% \sim 0.08\%$ 的极小偏差。

### 2. 解决方案
* **数学核验与一比一对齐**：对混淆矩阵进行了严谨的行列重新加总和公式推导，得出了绝对正确的指标数值，并在 Markdown 报告中同步进行了精确替换：
  * **Class 1.0 (异常1)**: Precision = `73.05%`, Recall = `94.80%`, F1 = `82.52%`。
  * **Class 2.0 (异常2)**: Precision = `98.38%`, Recall = `98.59%`, F1 = `98.49%`。
  * **Class 3.0 (其它异常)**: Precision = `99.30%`, Recall = `99.66%`, F1 = `99.50%`。
  * **宏观平均 (Macro Avg)**: Precision = `92.55%`, Recall = `97.68%`, F1 = `94.77%`。
  * **加权平均 (Weighted Avg)**: Precision = `98.34%`, Recall = `98.07%`, F1 = `98.15%`。
* **文字修正**：修正了文档中关于“投影投影通道”的叠字语病，以及“这意味”为“这意味着”。

### 3. 防范与规范 (以后不再犯)
1. **多指标勾稽校验**：在撰写实验报告和论文时，所有的分类指标（Precision, Recall, F1, Accuracy, AUC等）必须基于最终的混淆矩阵进行多轮二次公式核对，杜绝出现逻辑对不上的数据硬伤。
2. **自动化脚本导出**：推荐直接在 Python 代码中通过 `sklearn.metrics.classification_report(output_dict=True)` 导出原始 json/csv 文件并自动画表，避免手写或复制残留导致的舍入误差。

---

## 记录 3：Git 首次 Commit 时提示作者身份未配置 (Author Identity Unknown)

### 1. 问题描述
在执行本地 Git 仓库首次提交时，遇到了如下致命报错：
```
Author identity unknown
*** Please tell me who you are.
Run
  git config --global user.email "you@example.com"
  git config --global user.name "Your Name"
fatal: unable to auto-detect email address (got 'Ryan@...')
```
由于当前系统环境没有全局配置 Git 提交者的用户名和邮箱，导致 Git 无法记录提交元数据，提交失败。

### 2. 解决方案
* **本级项目局部配置**：为了防止污染用户可能存在的全局 Git 环境变量，选择在当前仓库（Repository）局部级别设置身份信息：
  ```bash
  git config user.name "mpagierunayo-coder"
  git config user.email "mpagierunayo-coder@users.noreply.github.com"
  ```
* **重新提交**：身份配置完成后，再次运行 `git commit`，顺利完成了首次代码和图片资产的打包提交。

### 3. 防范与规范 (以后不再犯)
在新机器或沙箱环境上初始化本地仓库时，应当将**配置 Git 局部 identity** 作为初始化流程的标配步骤，置于 `git commit` 之前执行。

---

## 记录 4：测试远程 SSH 连通性被拒 (git@github.com: Permission denied (publickey))

### 1. 问题描述
在执行 SSH 连接测试 `ssh -T git@github.com` 时，系统终端返回：
```
git@github.com: Permission denied (publickey).
```
这表明本地计算机的 SSH Agent 中没有加载对应的 GitHub 私钥，或者本地生成的公钥未在 GitHub 账号 `mpagierunayo-coder` 的后台中绑定，从而导致基于 SSH 的 Git 推送通道受阻。

### 2. 解决方案
* **协议平滑降级 (SSH -> HTTPS)**：放弃复杂的 SSH 密钥配对，将远程仓库地址由 SSH 格式（`git@github.com:mpagierunayo-coder/ML_ECG_Experiment.git`）改用为 HTTPS 格式（`https://github.com/mpagierunayo-coder/ML_ECG_Experiment.git`）。
* **利用凭据管理器**：在 Windows 系统下，Git 默认集成了 GitHub Credential Manager。使用 HTTPS 协议推送时，会直接拉起浏览器的 GitHub 安全授权弹窗，用户一键确认即可完成推送凭证绑定，完美绕过了 SSH 密钥缺失的硬伤。

### 3. 防范与规范 (以后不再犯)
1. **多协议备用意识**：在自动化脚本或开发方案设计中，需同时备有 SSH 与 HTTPS 两套远端协议。当 SSH 公钥失效时，快速切换为 HTTPS 链接配合凭据管理器进行授权提交。



