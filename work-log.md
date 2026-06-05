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
