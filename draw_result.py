"""
排球轨迹拟合结果可视化
  第一部分：Matplotlib 数学图表 -> plot_result.png
  第二部分：OpenCV 视频帧叠加   -> final_frame.jpg
用法: python draw_result.py
依赖: pip install matplotlib opencv-python numpy
"""

import numpy as np
import matplotlib.pyplot as plt
import cv2

# ── 配置 ──────────────────────────────────────────────
TRAJECTORY_TXT = "trajectory_video.txt"
PARAMS_TXT     = "params.txt"
VIDEO_PATH     = "video.mp4"
OUTPUT_PLOT    = "plot_result.png"
OUTPUT_FRAME   = "final_frame.jpg"
FRAME_INDEX    = 0   # 取视频的第几帧作为背景（0 = 第一帧）

# ══════════════════════════════════════════════════════
#  读取数据
# ══════════════════════════════════════════════════════

# 读取轨迹点
data = np.loadtxt(TRAJECTORY_TXT, delimiter=",")
X = data[:, 0]
Y = data[:, 1]
print(f"[INFO] 读取 {len(X)} 个轨迹点")

# 读取拟合参数 a, b, c
with open(PARAMS_TXT, "r") as f:
    parts = f.read().strip().split()
    a, b, c = float(parts[0]), float(parts[1]), float(parts[2])

print(f"[INFO] 拟合参数: a={a}, b={b}, c={c}")
print(f"[INFO] 方程: y = {a} * x^2 + ({b}) * x + ({c})")


# ══════════════════════════════════════════════════════
#  第一部分：Matplotlib 数学图表
# ══════════════════════════════════════════════════════

# 生成平滑的拟合曲线 x 坐标
x_min, x_max = X.min(), X.max()
margin = (x_max - x_min) * 0.05  # 两边留 5% 余量
x_curve = np.linspace(x_min - margin, x_max + margin, 300)
y_curve = a * x_curve**2 + b * x_curve + c

# 绘图
plt.figure(figsize=(10, 6))
plt.scatter(X, Y, color="blue", s=40, zorder=5, label="Original Data Points")
plt.plot(x_curve, y_curve, color="red", linewidth=2, label=f"Fit: y={a:.6f}x²+({b:.6f})x+({c:.6f})")
plt.xlabel("x (pixels)", fontsize=12)
plt.ylabel("y (math coord)", fontsize=12)
plt.title("Ball Trajectory Least Squares Fitting", fontsize=14)
plt.legend(fontsize=10)
plt.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig(OUTPUT_PLOT, dpi=150)
plt.close()
print(f"[DONE] 数学图表已保存至 {OUTPUT_PLOT}")


# ══════════════════════════════════════════════════════
#  第二部分：OpenCV 视频帧叠加
# ══════════════════════════════════════════════════════

cap = cv2.VideoCapture(VIDEO_PATH)
if not cap.isOpened():
    print(f"[ERROR] 无法打开视频: {VIDEO_PATH}")
    exit(1)

frame_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
total   = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

# 跳到指定帧
cap.set(cv2.CAP_PROP_POS_FRAMES, FRAME_INDEX)
ret, frame = cap.read()
cap.release()

if not ret:
    print(f"[ERROR] 无法读取第 {FRAME_INDEX} 帧")
    exit(1)

print(f"[INFO] 视频尺寸: {frame_w}x{frame_h}, 使用第 {FRAME_INDEX} 帧")

# ── 坐标逆转换 ──
# 之前提取轨迹时做了 y_math = frame_height - y_image
# 现在画回图像坐标系：  y_image = frame_height - y_math

# 画原始数据散点（绿色圆点）
for xi, yi in zip(X, Y):
    yi_img = frame_h - yi   # 逆向坐标转换
    cv2.circle(frame, (int(xi), int(yi_img)), 6, (0, 255, 0), -1)

# 画拟合抛物线（红色粗线）
# 在数据点 x 范围内密集采样，生成折线顶点
x_pts = np.linspace(x_min, x_max, 200)
y_pts = a * x_pts**2 + b * x_pts + c

# 逆向坐标转换，生成图像坐标系下的点集
poly_pts = []
for xi, yi in zip(x_pts, y_pts):
    yi_img = frame_h - yi
    # 只保留在画面范围内的点（避免抛物线两端飞出画面）
    if 0 <= yi_img <= frame_h:
        poly_pts.append([int(xi), int(yi_img)])

if len(poly_pts) >= 2:
    pts_array = np.array(poly_pts, dtype=np.int32).reshape(-1, 1, 2)
    cv2.polylines(frame, [pts_array], isClosed=False, color=(0, 0, 255), thickness=3)

cv2.imwrite(OUTPUT_FRAME, frame)
print(f"[DONE] 叠加图像已保存至 {OUTPUT_FRAME}")
