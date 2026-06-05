"""
排球轨迹提取脚本（深度优化版）
  - 换用 YOLOv8m（Medium）提升模糊目标检测能力
  - 低置信度阈值 + 面积滤波，过滤误报
  - 距离追踪逻辑：多候选时优先选离上一帧最近的球
用法: python extract_trajectory.py video.mp4
依赖: pip install ultralytics opencv-python
"""

import sys
import os
import math
import cv2
from ultralytics import YOLO

# ══════════════════════════════════════════════════════
#  配置参数
# ══════════════════════════════════════════════════════

MODEL_NAME      = "yolov8m.pt"   # Medium 版本，特征提取能力更强，能捕捉运动模糊
BALL_CLASS_ID   = 32             # COCO 数据集中 'sports ball' 的类别 ID
CONF_THRESHOLD  = 0.15           # 低置信度阈值，宁可多检也不漏检（误报靠面积过滤剔除）

# 面积滤波范围（像素²）
# 排球在正常距离下的边界框面积大约在几百到几千像素²
# 过小 → 可能是远处的自行车轮子、瓶盖等噪声
# 过大 → 可能是人、汽车等大面积误检
AREA_MIN = 100
AREA_MAX = 5000

# ── 从命令行参数获取视频路径 ──────────────────────────
VIDEO_PATH = sys.argv[1] if len(sys.argv) > 1 else "video.mp4"

# 自动生成输出文件名: video.mp4 -> trajectory_video.txt
base_name = os.path.splitext(os.path.basename(VIDEO_PATH))[0]
OUTPUT_TXT = f"trajectory_{base_name}.txt"

# ══════════════════════════════════════════════════════
#  加载模型与打开视频
# ══════════════════════════════════════════════════════

print(f"[INFO] 加载模型 {MODEL_NAME} ...")
model = YOLO(MODEL_NAME)

cap = cv2.VideoCapture(VIDEO_PATH)
if not cap.isOpened():
    print(f"[ERROR] 无法打开视频: {VIDEO_PATH}")
    exit(1)

frame_h     = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
frame_w     = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
print(f"[INFO] 视频尺寸: {frame_w}x{frame_h}, 共 {total_frames} 帧")

# ── 输出文件 ──
fout = open(OUTPUT_TXT, "w", encoding="utf-8")
detected_count = 0

# ── 距离追踪状态：记录上一帧球的中心坐标 ──
# 初始值为 None，表示还没追踪到球
last_x = None
last_y = None

# ══════════════════════════════════════════════════════
#  逐帧处理
# ══════════════════════════════════════════════════════

frame_idx = 0
while True:
    ret, frame = cap.read()
    if not ret:
        break
    frame_idx += 1

    # ── YOLOv8 推理 ──
    # conf=0.15 降低阈值，让运动模糊的球也能被检测到
    results = model(frame, conf=CONF_THRESHOLD, verbose=False)[0]

    # ── 第一轮筛选：类别 + 面积 ──
    # 收集所有通过面积滤波的候选框
    candidates = []  # 每个元素: (cx, cy, area, conf, xyxy)

    for box in results.boxes:
        cls_id = int(box.cls[0])
        conf   = float(box.conf[0])

        # 只关心 sports ball
        if cls_id != BALL_CLASS_ID:
            continue

        # 计算边界框的宽高和面积
        x1, y1, x2, y2 = box.xyxy[0].tolist()
        w = x2 - x1
        h = y2 - y1
        area = w * h

        # 面积滤波：排球的框不可能太大或太小
        # 这一步能有效过滤掉自行车轮子（太小）和人体（太大）等误检
        if area < AREA_MIN or area > AREA_MAX:
            continue

        cx = (x1 + x2) / 2.0
        cy = (y1 + y2) / 2.0
        candidates.append((cx, cy, area, conf, (x1, y1, x2, y2)))

    # ── 第二轮筛选：距离追踪 ──
    # 如果有多个候选框，优先选择与上一帧球心距离最近的那个
    # 这样即使某帧出现误报，只要真球离上一帧更近，就会选中真球
    best_ball = None

    if len(candidates) == 0:
        # 没有检测到任何球
        best_ball = None

    elif len(candidates) == 1:
        # 只有一个候选，直接采用
        best_ball = candidates[0]

    else:
        # 多个候选 → 用距离追踪选择
        if last_x is not None and last_y is not None:
            # 已有追踪历史：选离上一帧最近的球
            min_dist = float("inf")
            for cand in candidates:
                cx, cy = cand[0], cand[1]
                dist = math.hypot(cx - last_x, cy - last_y)  # 欧氏距离
                if dist < min_dist:
                    min_dist = dist
                    best_ball = cand
        else:
            # 还没有追踪历史（前几帧）：退化为选置信度最高的
            best_conf = 0.0
            for cand in candidates:
                if cand[3] > best_conf:
                    best_conf = cand[3]
                    best_ball = cand

    # ── 保存并可视化 ──
    if best_ball is not None:
        cx, cy, area, conf, (x1, y1, x2, y2) = best_ball
        y_math = frame_h - cy  # 转数学坐标系

        # 更新追踪状态
        last_x = cx
        last_y = cy

        # 写入文件
        fout.write(f"{cx:.2f}, {y_math:.2f}\n")
        detected_count += 1

        # 画检测框（绿色）和中心点（红色）
        cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
        cv2.circle(frame, (int(cx), int(cy)), 5, (0, 0, 255), -1)
        cv2.putText(frame, f"ball {conf:.2f} A={area:.0f}", (int(x1), int(y1) - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

    # 帧号信息
    cv2.putText(frame, f"Frame {frame_idx}/{total_frames}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    # 实时显示
    cv2.imshow("Volleyball Tracking", frame)
    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        print("[INFO] 用户提前退出")
        break

# ══════════════════════════════════════════════════════
#  清理资源
# ══════════════════════════════════════════════════════

cap.release()
fout.close()
cv2.destroyAllWindows()

print(f"[DONE] 处理完成: {frame_idx} 帧中有 {detected_count} 帧检测到球")
print(f"[DONE] 坐标已保存至 {OUTPUT_TXT}")
