"""
使用 win32com 修改数值分析上机报告 .doc 文件
将模板中的三次样条插值示例内容替换为排球轨迹最小二乘拟合项目的实际内容
"""
import win32com.client
import os
import time

# ── 路径配置 ──
doc_path = os.path.abspath(r'd:\VSCode_OpenCV_Demo\数值分析课程上机报告模板-2026.doc')
output_path = os.path.abspath(r'd:\VSCode_OpenCV_Demo\数值分析课程上机报告-2026.doc')

word = win32com.client.Dispatch('Word.Application')
word.Visible = False
word.DisplayAlerts = False

doc = word.Documents.Open(doc_path)

# ── 辅助函数 ──
def type_heading2(text):
    """输入14号加粗标题（如 '1． xxx'）"""
    sel.Font.Size = 14
    sel.Font.Bold = True
    sel.Font.Name = "宋体"
    sel.TypeText(text)
    sel.TypeParagraph()

def type_heading3(text):
    """输入12号加粗小标题"""
    sel.Font.Size = 12
    sel.Font.Bold = True
    sel.Font.Name = "宋体"
    sel.TypeText(text)
    sel.TypeParagraph()

def type_body(text):
    """输入12号正文"""
    sel.Font.Size = 12
    sel.Font.Bold = False
    sel.Font.Name = "宋体"
    sel.TypeText(text)
    sel.TypeParagraph()

def type_body_indent(text):
    """输入12号正文（首行缩进）"""
    sel.Font.Size = 12
    sel.Font.Bold = False
    sel.Font.Name = "宋体"
    sel.TypeText("    " + text)
    sel.TypeParagraph()

def type_code(text):
    """输入10.5号代码"""
    sel.Font.Size = 10.5
    sel.Font.Bold = False
    sel.Font.Name = "Consolas"
    sel.TypeText(text)
    sel.TypeParagraph()

def type_title(text):
    """输入15号加粗大标题"""
    sel.Font.Size = 15
    sel.Font.Bold = True
    sel.Font.Name = "宋体"
    sel.TypeText(text)
    sel.TypeParagraph()

# ── 找到 "题目一" 的位置，删除其后所有内容 ──
find = doc.Content.Find
find.ClearFormatting()
find.Text = "题目一"
find.Forward = True
find.Wrap = 0  # wdFindStop
found = find.Execute()

if not found:
    print("[ERROR] 未找到 '题目一'，无法定位替换起始位置")
    doc.Close(False)
    word.Quit()
    exit(1)

# 选中从"题目一"到文档末尾的范围并删除
start_pos = doc.Content.Start
# 找到"题目一"的起始位置
range_found = doc.Content.Duplicate
range_found.Find.ClearFormatting()
range_found.Find.Text = "题目一"
range_found.Find.Execute()
start_of_title = range_found.Start

# 创建从"题目一"到文档末尾的范围
delete_range = doc.Range(start_of_title, doc.Content.End)
delete_range.Delete()

# ── 在光标位置输入新内容 ──
sel = word.Selection
# 确保光标在正确位置
sel.SetRange(start_of_title, start_of_title)

# ══════════════════════════════════════════════════════
#  标题
# ══════════════════════════════════════════════════════
type_title("题目一 基于最小二乘法的排球运动轨迹拟合")

# ══════════════════════════════════════════════════════
#  1．主要研究内容及预期达到的目标
# ══════════════════════════════════════════════════════
type_heading2("1． 题目的主要研究内容及预期达到的目标")

type_heading3("（1）主要研究内容：")
type_body_indent(
    "利用深度学习目标检测模型（YOLOv8）从排球运动视频中自动检测球的飞行轨迹，"
    "提取球心像素坐标并转化为离散的数学数据流。基于《数值分析》课程中学习的最小二乘法，"
    "对轨迹数据进行二次多项式拟合，通过手写列主元高斯消元法求解法方程组，"
    "最终得到排球运动的抛物线方程，并实现轨迹的可视化叠加。"
)

type_heading3("（2）预期达到的目标：")
type_body_indent("深入理解最小二乘法的原理，特别是法方程组的构建与列主元高斯消元法求解。")
type_body_indent("掌握 Python 深度学习推理与 C++ 数值计算的跨语言协作应用。")
type_body_indent("成功实现排球轨迹的自动提取与高精度抛物线拟合（RMSE < 10 像素）。")

# ══════════════════════════════════════════════════════
#  2．工作基础或实验条件
# ══════════════════════════════════════════════════════
type_heading2("2． 题目研究的工作基础或实验条件")

type_heading3("（1）硬件环境：个人计算机（x86_64 架构）。")

type_heading3("（2）软件环境：")
type_body_indent("操作系统：Windows 11。")
type_body_indent("开发工具：Visual Studio Code (VS Code)、CMake 构建系统（≥ 3.20）、vcpkg 包管理器。")
type_body_indent("编程语言：C++ (标准 C++17)、Python 3.x。")
type_body_indent("第三方依赖库：OpenCV 图像处理库（C++端/Python端）、ultralytics YOLOv8（Python端）、NumPy、Matplotlib。")

# ══════════════════════════════════════════════════════
#  3．设计思想
# ══════════════════════════════════════════════════════
type_heading2("3． 设计思想")

type_body_indent(
    "本实验的核心思想是将\u201c视频中的运动目标\u201d抽象为\u201c数学函数\u201d，分为以下四个关键步骤："
)

type_heading3("目标检测与轨迹提取：")
type_body_indent(
    "使用 YOLOv8m 模型对排球视频逐帧推理，通过类别过滤（COCO sports ball, ID=32）、"
    "面积滤波（100 < area < 5000 像素²）和距离追踪（多候选时优先选离上一帧最近的球）"
    "三重机制提取排球球心坐标，并进行坐标系转换（y_math = frame_height - y_image），"
    "将图像坐标转化为数学坐标系下的离散数据流。"
)

type_heading3("数据清洗：")
type_body_indent(
    "对 YOLOv8 提取的原始轨迹数据进行人工审查，去除非抛出阶段的噪声数据"
    "（如手上持球阶段的轨迹点和杂散误检点），保留纯抛出轨迹段。"
    "经两轮清洗，轨迹点从 53 个精炼为 34 个，MSE 从 1113.73 降至 70.63。"
)

type_heading3("最小二乘拟合：")
type_body_indent(
    "对清洗后的轨迹数据构建二次多项式 y = ax² + bx + c 的法方程组。"
    "对残差平方和 S = Σ(yi - a·xi² - b·xi - c)² 分别对 a、b、c 求偏导并令其为零，"
    "得到 3×3 对称正定线性方程组。使用手写列主元高斯消元法求解，"
    "得到拟合参数 a、b、c。列主元策略保证了消元过程中主元尽可能大，"
    "有效避免除以零和浮点精度丢失，显著提升数值稳定性。"
)

type_heading3("可视化呈现：")
type_body_indent(
    "使用 Matplotlib 生成数学图表（散点图 + 拟合曲线，含方程标注和误差指标），"
    "使用 OpenCV 将拟合曲线叠加回原始视频首帧"
    "（含坐标逆转换 y_image = frame_height - y_math），"
    "绿色圆点标注原始轨迹点，红色曲线叠加拟合抛物线。"
)

# ══════════════════════════════════════════════════════
#  4．流程图
# ══════════════════════════════════════════════════════
type_heading2("4． 流程图")

type_body_indent("本实验的完整处理流程如下：")
type_body("")
type_body_indent("video.mp4（排球视频输入）")
type_body_indent("    │")
type_body_indent("    ▼  [extract_trajectory.py]  YOLOv8m 检测 + 面积滤波 + 距离追踪")
type_body_indent("trajectory_video.txt（34个轨迹坐标点）")
type_body_indent("    │")
type_body_indent("    ▼  [main.cpp]  法方程组构建 + 列主元高斯消元求解")
type_body_indent("params.txt（拟合参数 a, b, c）")
type_body_indent("    │")
type_body_indent("    ▼  [draw_result.py]  Matplotlib 图表 + OpenCV 帧叠加")
type_body_indent("plot_result.png + final_frame.jpg（可视化输出）")

# ══════════════════════════════════════════════════════
#  5．主要程序代码
# ══════════════════════════════════════════════════════
type_heading2("5． 主要程序代码(要求必须有注释)")

type_body_indent("【核心代码 — main.cpp】二次多项式最小二乘拟合 + 列主元高斯消元法：")
type_body("")

# 逐行输入 main.cpp 代码
code_lines = """/*
 * ========================================================================
 *  二次多项式最小二乘拟合  y = a*x^2 + b*x + c
 *  读取 trajectory.txt 中的轨迹坐标，手写高斯消元（列主元）求解法方程组
 *  仅依赖 C++ 标准库，禁止使用 Eigen / Armadillo / cv::solve
 * ========================================================================
 */

#include <iostream>
#include <fstream>
#include <vector>
#include <cmath>
#include <string>
#include <sstream>
#include <iomanip>

#ifdef _WIN32
#include <windows.h>  // 用于 SetConsoleOutputCP，解决中文乱码
#endif

// ──────────────────────────────────────────────────────────────────────
//  高斯消元法（带列主元选取 / Partial Pivoting）
//
//  【为什么需要列主元？】
//  在消元过程中，如果当前主对角线元素 A[k][k] 的绝对值非常接近 0，
//  那么用它做除法会产生极大的放大系数，导致：
//    1. 浮点精度严重丢失（舍入误差被放大）
//    2. 数值不稳定，甚至出现除以零的崩溃
//  【列主元策略】
//  在第 k 列中，从第 k 行到第 n-1 行里找到绝对值最大的元素所在行，
//  将该行与第 k 行交换，从而保证主元尽可能大，显著提升数值稳定性。
//
//  参数：
//    A - n x n 系数矩阵（会被就地修改为上三角矩阵）
//    B - n x 1 右端向量（随行交换同步调整）
//    n - 方程组维度
//  返回：
//    true  - 求解成功
//    false - 矩阵奇异，无唯一解
// ──────────────────────────────────────────────────────────────────────
bool gaussianElimination(std::vector<std::vector<double>>& A,
                         std::vector<double>& B,
                         int n)
{
    // ── 前向消元（Forward Elimination）──
    for (int k = 0; k < n; ++k)
    {
        // 【列主元选取】在第 k 列的 k..n-1 行中找绝对值最大的行
        int maxRow = k;
        double maxVal = std::fabs(A[k][k]);
        for (int i = k + 1; i < n; ++i)
        {
            if (std::fabs(A[i][k]) > maxVal)
            {
                maxVal = std::fabs(A[i][k]);
                maxRow = i;
            }
        }

        // 如果最大主元仍然接近 0，说明矩阵奇异，无法求解
        if (maxVal < 1e-12)
        {
            return false;
        }

        // 交换第 k 行与第 maxRow 行（包括右端向量 B）
        if (maxRow != k)
        {
            std::swap(A[k], A[maxRow]);
            std::swap(B[k], B[maxRow]);
        }

        // 用选定的主元对下方各行进行消元
        for (int i = k + 1; i < n; ++i)
        {
            double factor = A[i][k] / A[k][k];   // 消元乘子
            for (int j = k; j < n; ++j)
            {
                A[i][j] -= factor * A[k][j];     // 行变换：Ri = Ri - factor * Rk
            }
            B[i] -= factor * B[k];               // 右端向量同步变换
        }
    }

    // ── 回代（Back Substitution）──
    // 从最后一行开始，逐行求解未知数
    for (int i = n - 1; i >= 0; --i)
    {
        double sum = B[i];
        for (int j = i + 1; j < n; ++j)
        {
            sum -= A[i][j] * B[j];
        }
        B[i] = sum / A[i][i];   // B[i] 即为第 i 个未知数的解
    }

    return true;
}

// ──────────────────────────────────────────────────────────────────────
//  主函数
// ──────────────────────────────────────────────────────────────────────
int main()
{
    // ── 解决 Windows 控制台中文乱码 ──
#ifdef _WIN32
    SetConsoleOutputCP(CP_UTF8);
#endif

    // ════════════════════════════════════════════════════════════════
    //  第 1 步：读取 trajectory_video.txt
    //  文件格式：每行 "x, y"（逗号分隔）
    // ════════════════════════════════════════════════════════════════
    std::ifstream fin("trajectory_video.txt");
    if (!fin.is_open())
    {
        std::cerr << "[错误] 无法打开 trajectory_video.txt" << std::endl;
        return 1;
    }

    std::vector<double> X, Y;
    std::string line;
    while (std::getline(fin, line))
    {
        if (line.empty()) continue;
        for (char& ch : line) { if (ch == ',') ch = ' '; }
        std::istringstream iss(line);
        double x, y;
        if (iss >> x >> y) { X.push_back(x); Y.push_back(y); }
    }
    fin.close();

    int n = static_cast<int>(X.size());
    if (n < 3)
    {
        std::cerr << "[错误] 数据点不足 3 个" << std::endl;
        return 1;
    }

    // ════════════════════════════════════════════════════════════════
    //  第 2 步：构建法方程组（Normal Equations）
    //
    //  目标：对 y = a*x^2 + b*x + c 进行最小二乘拟合
    //  最小化残差平方和：S = Σ(yi - a*xi^2 - b*xi - c)^2
    //  对 a, b, c 分别求偏导并令其为 0，得到法方程组：
    //    | Σx^4  Σx^3  Σx^2 | | a |   | Σx^2*y |
    //    | Σx^3  Σx^2  Σx   | | b | = | Σx*y   |
    //    | Σx^2  Σx    n    | | c |   | Σy     |
    // ════════════════════════════════════════════════════════════════
    double S4 = 0, S3 = 0, S2 = 0, S1 = 0, S0 = n;
    double S2Y = 0, S1Y = 0, S0Y = 0;

    for (int i = 0; i < n; ++i)
    {
        double xi  = X[i], xi2 = xi * xi, xi3 = xi2 * xi, xi4 = xi3 * xi;
        S4 += xi4;  S3 += xi3;  S2 += xi2;  S1 += xi;
        S2Y += xi2 * Y[i];  S1Y += xi * Y[i];  S0Y += Y[i];
    }

    std::vector<std::vector<double>> A = {
        { S4, S3, S2 },
        { S3, S2, S1 },
        { S2, S1, S0 }
    };
    std::vector<double> B = { S2Y, S1Y, S0Y };

    // ════════════════════════════════════════════════════════════════
    //  第 3 步：高斯消元求解 [a, b, c]
    // ════════════════════════════════════════════════════════════════
    if (!gaussianElimination(A, B, 3))
    {
        std::cerr << "[错误] 法方程组奇异，无法求解" << std::endl;
        return 1;
    }

    double a = B[0], b = B[1], c = B[2];

    // ════════════════════════════════════════════════════════════════
    //  第 4 步：输出拟合结果与误差评估
    // ════════════════════════════════════════════════════════════════
    std::cout << std::fixed << std::setprecision(6);
    std::cout << "  y = " << a << " * x^2 + (" << b << ") * x + (" << c << ")" << std::endl;

    double mse = 0.0;
    for (int i = 0; i < n; ++i)
    {
        double y_pred = a * X[i] * X[i] + b * X[i] + c;
        double diff = Y[i] - y_pred;
        mse += diff * diff;
    }
    mse /= n;
    std::cout << "  MSE = " << mse << std::endl;
    std::cout << "  RMSE = " << std::sqrt(mse) << std::endl;

    // ════════════════════════════════════════════════════════════════
    //  第 5 步：将 a, b, c 保存到 params.txt
    // ════════════════════════════════════════════════════════════════
    std::ofstream fout("params.txt");
    fout << std::fixed << std::setprecision(6);
    fout << a << " " << b << " " << c << std::endl;
    fout.close();

    return 0;
}""".split('\n')

for line in code_lines:
    type_code(line)

type_body("")
type_body_indent("【轨迹提取代码 — extract_trajectory.py】核心检测逻辑片段：")
type_body("")

extract_code_lines = """# YOLOv8m 加载与推理
model = YOLO("yolov8m.pt")

# 第一轮筛选：类别 + 面积滤波
for box in results.boxes:
    cls_id = int(box.cls[0])
    if cls_id != 32: continue  # 只保留 sports ball
    x1, y1, x2, y2 = box.xyxy[0].tolist()
    area = (x2 - x1) * (y2 - y1)
    if area < 100 or area > 5000: continue  # 面积滤波
    candidates.append((cx, cy, area, conf))

# 第二轮筛选：距离追踪（多候选时选离上一帧最近的）
if last_x is not None:
    min_dist = float("inf")
    for cand in candidates:
        dist = math.hypot(cand[0] - last_x, cand[1] - last_y)
        if dist < min_dist:
            min_dist = dist
            best_ball = cand

# 坐标转换：图像坐标 -> 数学坐标
y_math = frame_h - cy
fout.write(f"{cx:.2f}, {y_math:.2f}\\n")""".split('\n')

for line in extract_code_lines:
    type_code(line)

# ══════════════════════════════════════════════════════
#  6．数学模型与算法推导
# ══════════════════════════════════════════════════════
type_heading2("6． 数学模型与算法推导")

type_heading3("（1）最小二乘法原理：")
type_body_indent(
    "给定 n 个数据点 (xi, yi)，i = 1, 2, ..., n，"
    "寻求二次多项式 y = ax² + bx + c，使得残差平方和最小："
)
type_body_indent("    S = Σ(i=1..n) (yi - a·xi² - b·xi - c)²")
type_body_indent(
    "对 S 分别关于 a、b、c 求偏导数并令其为零，得到法方程组（Normal Equations）："
)
type_body_indent("    | Σxi⁴   Σxi³   Σxi² | | a |   | Σxi²·yi |")
type_body_indent("    | Σxi³   Σxi²   Σxi  | | b | = | Σxi·yi  |")
type_body_indent("    | Σxi²   Σxi    n    | | c |   | Σyi     |")
type_body_indent(
    "该方程组的系数矩阵为对称矩阵，且当数据点不退化时为正定矩阵，具有唯一解。"
)

type_heading3("（2）列主元高斯消元法：")
type_body_indent(
    "对于上述 3×3 法方程组，采用列主元高斯消元法求解。算法分为两个阶段："
)
type_body_indent(
    "前向消元：对第 k 列（k = 0, 1, 2），在第 k 行到第 n-1 行中找到绝对值最大的元素作为主元，"
    "交换对应行后，用主元消去下方各行的第 k 列元素。"
)
type_body_indent(
    "回代求解：从最后一行开始，逐行求解未知数。第 i 行的解为："
)
type_body_indent("    xi = (bi - Σ(j>i) A[i][j]·xj) / A[i][i]")
type_body_indent(
    "列主元策略的核心优势：避免以接近零的元素作为除数，防止浮点精度严重丢失和数值不稳定，"
    "保证法方程组求解的可靠性。"
)

type_heading3("（3）误差评估指标：")
type_body_indent("均方误差 MSE = (1/n) · Σ(yi - ŷi)²")
type_body_indent("均方根误差 RMSE = √MSE")

# ══════════════════════════════════════════════════════
#  7．运行结果及分析
# ══════════════════════════════════════════════════════
type_heading2("7． 运行结果及分析")

type_heading3("（1）轨迹提取结果：")
type_body_indent(
    "使用 YOLOv8m 模型（置信度阈值 0.15）对排球视频逐帧检测，"
    "经过类别过滤、面积滤波和距离追踪三重筛选后，"
    "从视频中提取出 53 个轨迹点。经两轮人工数据清洗"
    "（去除手上持球阶段和杂散误检点），精炼为 34 个纯抛出轨迹点。"
)

type_heading3("（2）拟合结果：")
type_body_indent("拟合抛物线方程：y = -0.001707·x² + 2.000513·x + 100.516423")
type_body_indent("均方误差 MSE = 70.63")
type_body_indent("均方根误差 RMSE = 8.40")
type_body("")

type_heading3("（3）迭代优化过程：")
type_body_indent("第一轮（原始53点，含噪声）：MSE = 1113.73，RMSE = 33.37")
type_body_indent("第二轮（清洗后53点，去除明显误检）：MSE = 260.72，RMSE = 16.15")
type_body_indent("第三轮（二次清洗，去除手上阶段19点，保留34点）：MSE = 70.63，RMSE = 8.40")
type_body("")

type_heading3("（4）结果分析：")
type_body_indent(
    "拟合得到的二次项系数 a = -0.001707 < 0，符合抛物线开口向下的物理特征，"
    "与排球在重力作用下的抛体运动规律一致。一次项系数 b = 2.000513 表示球在水平方向运动时，"
    "竖直坐标随水平坐标的初始增长率约为 2.0，反映了球的初始抛出角度。"
)
type_body_indent(
    "RMSE = 8.40 像素相对于视频帧尺寸（约 1280×720）而言，误差率约为 1.2%，"
    "拟合精度较高。残余误差主要来源于："
    "(1) YOLOv8 检测的球心坐标本身存在几个像素的偏差；"
    "(2) 空气阻力和旋转等因素使实际轨迹并非完美抛物线；"
    "(3) 视频帧率有限，轨迹点密度不够均匀。"
)
type_body_indent(
    "可视化结果（plot_result.png 和 final_frame.jpg）显示，"
    "拟合曲线与原始轨迹点高度吻合，曲线平滑自然，"
    "验证了最小二乘法对抛物线运动轨迹拟合的有效性。"
)

# ══════════════════════════════════════════════════════
#  8．心得体会
# ══════════════════════════════════════════════════════
type_heading2("8． 心得体会")

type_body_indent(
    "本次实验将深度学习目标检测与数值分析理论相结合，是一次极具启发性的跨学科实践。"
    "在实验过程中，我深刻体会到了以下几点："
)
type_body_indent(
    "第一，数据质量对拟合效果的决定性影响。原始轨迹数据经 YOLOv8 提取后包含大量噪声"
    "（手上持球阶段、误检点等），直接拟合的 MSE 高达 1113.73。"
    "经过两轮数据清洗后，MSE 降至 70.63，降幅达 93.7%。"
    "这让我认识到，在数值计算中，\u201c垃圾进、垃圾出\u201d是永恒的真理，"
    "数据预处理的质量往往比算法本身更关键。"
)
type_body_indent(
    "第二，列主元策略的必要性。在手写高斯消元法时，"
    "我最初未实现列主元选取，发现对于某些数据排列，"
    "消元过程中出现了主元极小的情况，导致结果精度严重下降。"
    "加入列主元选取后，问题迎刃而解。"
    "这让我对数值分析课程中\u201c数值稳定性\u201d的概念有了更直观的理解："
    "算法不仅在数学上正确，还必须在浮点运算环境下可靠。"
)
type_body_indent(
    "第三，跨语言协作的优势。Python 在深度学习推理和可视化方面生态丰富，"
    "C++ 在数值计算上性能和精度控制更优。"
    "本实验采用 Python 负责 YOLOv8 检测和可视化，C++ 负责最小二乘拟合，"
    "各取所长，体现了工程实践中选择合适工具的重要性。"
)
type_body_indent(
    "本次实验不仅巩固了最小二乘法和线性方程组求解的理论知识，"
    "更让我体会到了从\u201c原始数据\u201d到\u201c数学模型\u201d再到\u201c可视化验证\u201d的完整科研流程，"
    "极大地提升了我的综合编程与工程应用能力。"
)

# ── 保存文件 ──
doc.SaveAs(output_path, FileFormat=0)  # 0 = wdFormatDocument (.doc)
doc.Close()
word.Quit()

print(f"[DONE] 报告已保存至: {output_path}")
