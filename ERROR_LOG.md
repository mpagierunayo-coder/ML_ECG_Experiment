# 错误记录文档 (Error Log)

## 记录时间: 2026-05-26
## 错误类型: KeyError
## 报错环节: Python Pandas 数据处理 (采样环节)

### 详细报错信息:
```python
  File "C:\Users\Ryan\Desktop\机器学习作业\analyze_data.py", line 52, in main
    y = df_sample['label'].values
KeyError: 'label'
```

### 问题原因分析:
在 `analyze_data.py` 脚本的第50行，我使用了以下代码进行分层采样：
`df_sample = df.groupby('label', group_keys=False).apply(lambda x: x.sample(min(len(x), 2500), random_state=42)).reset_index(drop=True)`
在某些版本的 pandas 中，带有 `group_keys=False` 的 `groupby().apply()` 操作可能会导致分组键（即 'label' 列）在合并结果中被意外丢弃，从而在随后的代码 `df_sample['label']` 中引发 `KeyError`。

### 解决方案与后续规避防范:
不再使用对 pandas 版本依赖性强的 `groupby().apply()` 写法。改为使用绝对稳妥的循环抽取拼接方式：
```python
dfs = []
for c in df['label'].unique():
    # 抽取每个类别最多2500个样本
    subset = df[df['label'] == c]
    n_samples = min(len(subset), 2500)
    dfs.append(subset.sample(n=n_samples, random_state=42))
df_sample = pd.concat(dfs).reset_index(drop=True)
```
此方法无论在什么 pandas 版本下都能100%保留原始的 columns，杜绝此类 KeyError 再次发生。

## 记录时间: 2026-05-26
## 错误类型: TypeError
## 报错环节: PyTorch 模型训练初始化学习率调度器 (ReduceLROnPlateau)

### 详细报错信息:
```python
  File "C:\Users\Ryan\Desktop\机器学习作业\train_model.py", line 159, in train
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', factor=0.5, patience=3, verbose=True)
                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: ReduceLROnPlateau.__init__() got an unexpected keyword argument 'verbose'
```

### 问题原因分析:
在 PyTorch 2.2+ 版本中，所有的学习率调度器（包括 `ReduceLROnPlateau`）都将 `verbose` 参数废弃并移除了。如果继续显式传入 `verbose=True`，会导致 `TypeError: __init__() got an unexpected keyword argument 'verbose'` 错误。

### 解决方案与后续规避防范:
在实例化 PyTorch 学习率调度器时，不要包含 `verbose` 参数。可以在训练循环中手动打印学习率的变化，或者依赖其他日志工具。
修正后的代码：
`scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', factor=0.5, patience=3)`

## 记录时间: 2026-05-27
## 错误类型: PermissionError
## 报错环节: 运行 Python 脚本写 Word 文档 (docx.save)

### 详细报错信息:
```python
PermissionError: [Errno 13] Permission denied: 'analysis_data/实验报告_1D_ResNet.docx'
```

### 问题原因分析:
在 Windows 操作系统中，当 Word 文档已经被外部办公软件（如 Microsoft Word 或 WPS Office）打开时，系统会对其施加写入文件锁定（Exclusive Lock）。如果此时 Python 脚本尝试调用 `doc.save('analysis_data/实验报告_1D_ResNet.docx')` 进行写操作覆盖该文件，就会引发 `PermissionError`。

### 解决方案与后续规避防范:
1. 在运行转换或重生成脚本前，必须确保本地的 Word 等办公软件已经完全关闭了该文件的窗口。
2. 在代码中也可以加入 try-except 块来对 PermissionError 进行友好捕获和重试提醒，防止进程意外卡死崩溃。

## 记录时间: 2026-05-28
## 错误类型: AttributeError
## 报错环节: 运行 Python 绘图脚本生成模型架构图 (draw_architecture.py)

### 详细报错信息:
```python
AttributeError: FancyBboxPatch.set() got an unexpected keyword argument 'box_aspect'
```

### 问题原因分析:
在 Matplotlib 中，`patches.FancyBboxPatch` 的构造函数或 `set()` 方法并不支持直接传入 `box_aspect` 属性。由于在定义 `draw_box` 时传入了 `box_aspect=h/w`，导致运行绘图脚本时抛出 AttributeError。

### 解决方案与后续规避防范:
在实例化 `FancyBboxPatch` 时移除 `box_aspect` 参数，由 Bounding Box 的 `w` 和 `h` 尺寸自行控制长宽比即可。后续绘图应注意不同 Matplotlib 版本的 API 兼容性，避免在 `FancyBboxPatch` 中使用过时或非标的参数。

## 记录时间: 2026-05-28
## 错误类型: InvalidArtifactPath
## 报错环节: 写入 task.md 进度追踪文件 (write_to_file)

### 详细报错信息:
```
model output error: invalid tool call error (invalid_args) C:\Users\Ryan\antigravity-ide\brain\333ef5cc-bc73-4f6e-af0e-2ed947809173\task.md is not a valid artifact path; artifacts must be in C:\Users\Ryan\.gemini\antigravity-ide\brain\333ef5cc-bc73-4f6e-af0e-2ed947809173/ and knowledge items must be in C:\Users\Ryan\.gemini\antigravity-ide\knowledge/
```

### 问题原因分析:
在指定 `TargetFile` 为 `task.md` 的路径时，由于疏忽，路径中漏写了 `.gemini` 文件夹名，写成了 `C:\Users\Ryan\antigravity-ide\...`。由于该路径不属于合法的 artifact 存储目录（合法的目录应为 `C:\Users\Ryan\.gemini\antigravity-ide\...`），被 IDE 的校验规则拦截并报错。

### 解决方案与后续规避防范:
1. 在 Windows 写入 artifact 时，必须格外小心 App Data Directory 的完整路径，务必包含 `.gemini`。
2. 尽量直接从系统传入的 `<appDataDir>` 或 metadata 中复制绝对路径，不要凭记忆手打。

## 记录时间: 2026-05-28
## 错误类型: PermissionError
## 报错环节: 运行 Python 脚本写 Word 文档 (docx.save)

### 详细报错信息:
```python
PermissionError: [Errno 13] Permission denied: 'analysis_data/实验报告_1D_ResNet.docx'
```

### 问题原因分析:
在运行 `convert_report.py` 时，目标输出文件 `实验报告_1D_ResNet.docx` 已经被 WPS/Word 等本地编辑软件打开并被系统锁死，导致 Python 的 zipfile 压缩导出操作在覆写保存时抛出 `PermissionError` 拒绝访问。

### 解决方案与后续规避防范:
在脚本层面将输出文件名微调为 `实验报告_1D_ResNet_updated.docx`。这样既能保证不管用户本地的 Word 是否被打开，转换程序均能 100% 顺畅地输出最新版本的 Word 报告成果，极大地增强了工具流的健壮性。

## 记录时间: 2026-05-28
## 错误类型: UnicodeEncodeError
## 报错环节: 运行 Python 脚本向控制台打印带特殊 Unicode 符号的文本 (print)

### 详细报错信息:
```
UnicodeEncodeError: 'gbk' codec can't encode character '\u26a0' in position 1: illegal multibyte sequence
```

### 问题原因分析:
在 Windows 系统的中文 CMD 或 Powershell 环境中，默认控制台输出编码一般为 GBK。如果 Python 代码尝试使用 `print` 直接输出包含 Unicode 警告符号 `⚠️`（即 `\u26a0` 等）的字符串，当遇到终端不支持该编码字符时，就会抛出 `UnicodeEncodeError` 崩溃。

### 解决方案与后续规避防范:
1. 在向控制台进行标准输出打印时，避免包含任何特殊 Unicode 符号或表情（如 `⚠️` 等），均改用普通的 ASCII 符号（如 `[WARNING]`、`[ERROR]`、`[INFO]` 等）表示。
2. 这样能够确保在任何系统环境及控制台字符集下，脚本输出日志时均不会发生由于编码转换失败导致的运行崩溃。
