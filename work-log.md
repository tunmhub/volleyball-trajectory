# 工作日志

---

## 2026-06-04

### 工作摘要
- 创建 `extract_trajectory.py`：基于 YOLOv8 的排球检测脚本，逐帧提取球心坐标，输出 `trajectory.txt`
- 改造脚本支持命令行参数：可处理多个视频，输出文件自动命名（如 `trajectory_video1.txt`）
- 清理 `video1.mp4` 及其相关数据：删除了 `video1.mp4` 和 `trajectory_video1.txt`
- 重写 `main.cpp`：手写列主元高斯消元法，对轨迹做二次多项式最小二乘拟合，输出 `params.txt`
- 更新 `CMakeLists.txt`：移除 OpenCV 依赖，仅用 C++ 标准库
- 修复 Windows 中文乱码：添加 `SetConsoleOutputCP(CP_UTF8)`
- 创建 `draw_result.py`：Matplotlib 数学图表 + OpenCV 视频帧叠加可视化

### 遇到的问题与解决
- 脚本在 `build\Debug\` 子目录运行找不到文件 → 回到项目根目录执行
- MSVC 编译的程序中文乱码 → 代码内加 `SetConsoleOutputCP(CP_UTF8)` 解决

### 产出文件
- `extract_trajectory.py` — YOLOv8 轨迹提取脚本（已优化：YOLOv8m + 面积滤波 + 距离追踪）
- `main.cpp` — 列主元高斯消元最小二乘拟合
- `CMakeLists.txt` — 更新后的构建配置
- `draw_result.py` — 结果可视化脚本
- `trajectory_video.txt` — 优化后的轨迹坐标（53 个点）
- `params.txt` — 拟合参数 a b c
- `plot_result.png` — Matplotlib 数学图表（清洗后）
- `final_frame.jpg` — 视频帧叠加拟合曲线（清洗后）
- `plot_result_old.png` — 清洗前的旧数学图表（备份）
- `final_frame_old.jpg` — 清洗前的旧叠加图像（备份）

---

## 2026-06-04（续）

### 工作摘要
- 优化 `extract_trajectory.py`：换用 YOLOv8m 模型，降低置信度阈值至 0.15，引入面积滤波（100 < area < 5000）和距离追踪逻辑
- 更新 `main.cpp` 和 `draw_result.py` 中的文件名引用（`trajectory.txt` → `trajectory_video.txt`）
- 手动清洗 `trajectory_video.txt` 中的噪声数据（去除手上轨迹和杂散点）
- 重新拟合：MSE 从 1113.73 降至 260.72，RMSE 从 33.37 降至 16.15
- 备份旧的可视化文件为 `plot_result_old.png` 和 `final_frame_old.jpg`

### 遇到的问题与解决
- `draw_result.py` 报 FileNotFoundError → 文件名引用未同步更新，修改为 `trajectory_video.txt`

---

## 2026-06-04（续 2）

### 工作摘要
- 二次清洗 `trajectory_video.txt`：去掉前 19 个 x 递减的点（手上阶段），保留 34 个纯抛出轨迹
- 重新拟合：MSE 从 260.72 降至 70.63，RMSE 从 16.15 降至 8.40
- 最终拟合方程：y = -0.001707·x² + 2.000513·x + 100.516423

---

## 2026-06-06

### 创建一键编译脚本 `run_cpp.ps1`

**背景**：在 PowerShell 中直接运行 `cmake` 命令会报错（找不到命令），且编译后的程序必须在项目根目录运行才能找到 `trajectory_video.txt`。

**解决方案**：创建 PowerShell 脚本 `run_cpp.ps1`，自动完成三步操作：

```powershell
# run_cpp.ps1 内容
$CMAKE = "C:\Program Files\Microsoft Visual Studio\18\Community\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin\cmake.exe"
$PROJECT_DIR = "D:\VSCode_OpenCV_Demo"

Set-Location $PROJECT_DIR                          # 自动切回项目根目录
& $CMAKE -B build -S .                             # 配置 CMake
& $CMAKE --build build --config Debug              # 编译
& ".\build\Debug\VSCode_OpenCV_Demo.exe"           # 运行
```

**使用方式**：在 PowerShell 中运行 `.\run_cpp.ps1`，一键完成配置、编译、运行。

---

### 创建 `demo` 分支用于课堂演示

**需求**：需要在老师面前演示完整流程（识别→拟合→画图），但不想丢失之前的数据和结果。

**操作步骤**：

```bash
# 1. 创建并切换到 demo 分支
git checkout -b demo

# 2. 清理所有编译产物和输出文件，只保留源代码
rm -rf build
rm -f trajectory_video.txt params.txt plot_result.png final_frame.jpg

# 3. 提交干净状态
git add -A
git commit -m "Demo branch: clean state for presentation"
```

**分支结构**：
- `master` — 包含所有数据和结果（初始提交 `1c29b7f`）
- `demo` — 干净状态，只有源代码，用于演示

**恢复方式**：
```bash
# 从 master 恢复某个文件
git checkout master -- trajectory_video.txt

# 切回 master 分支
git checkout master
```

**演示流程**（在 demo 分支上）：
1. `python extract_trajectory.py` — 提取轨迹
2. `.\run_cpp.ps1` — 编译运行拟合程序
3. `python draw_result.py` — 生成可视化图表

---

## 2026-06-06（续）

### 工作摘要
- 将项目推送到 GitHub，创建公开仓库 `volleyball-trajectory`
- 推送两个分支：`master`（完整数据）和 `demo`（干净演示版本）

### 仓库信息
- **地址**：https://github.com/tunmhub/volleyball-trajectory
- **可见性**：公开
- **分支**：
  - `master` — 包含所有数据和结果（轨迹文件、拟合参数、图表等）
  - `demo` — 干净状态，只有源代码，用于课堂演示

### 操作命令
```bash
# 克隆仓库
git clone https://github.com/tunmhub/volleyball-trajectory.git

# 切换分支
git checkout master   # 查看完整数据
git checkout demo     # 演示用干净版本
```

---
