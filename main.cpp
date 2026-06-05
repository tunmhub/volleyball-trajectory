/*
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
    //  第 1 步：读取 trajectory.txt
    //  文件格式：每行 "x, y"（逗号分隔）
    // ════════════════════════════════════════════════════════════════
    std::ifstream fin("trajectory_video.txt");
    if (!fin.is_open())
    {
        std::cerr << "[错误] 无法打开 trajectory_video.txt，请确认文件存在于当前目录" << std::endl;
        return 1;
    }

    std::vector<double> X, Y;
    std::string line;
    while (std::getline(fin, line))
    {
        // 跳过空行
        if (line.empty()) continue;

        // 将逗号替换为空格，方便 stringstream 解析
        for (char& ch : line)
        {
            if (ch == ',') ch = ' ';
        }

        std::istringstream iss(line);
        double x, y;
        if (iss >> x >> y)
        {
            X.push_back(x);
            Y.push_back(y);
        }
    }
    fin.close();

    int n = static_cast<int>(X.size());
    if (n < 3)
    {
        std::cerr << "[错误] 数据点不足 3 个，无法进行二次拟合（当前 " << n << " 个）" << std::endl;
        return 1;
    }
    std::cout << "[信息] 成功读取 " << n << " 个轨迹点" << std::endl;

    // ════════════════════════════════════════════════════════════════
    //  第 2 步：构建法方程组（Normal Equations）
    //
    //  目标：对 y = a*x^2 + b*x + c 进行最小二乘拟合
    //
    //  最小化残差平方和：  S = Σ(yi - a*xi^2 - b*xi - c)^2
    //
    //  对 a, b, c 分别求偏导并令其为 0，得到法方程组：
    //
    //    | Σx^4  Σx^3  Σx^2 | | a |   | Σx^2*y |
    //    | Σx^3  Σx^2  Σx   | | b | = | Σx*y   |
    //    | Σx^2  Σx    n    | | c |   | Σy     |
    //
    // ════════════════════════════════════════════════════════════════
    double S4 = 0, S3 = 0, S2 = 0, S1 = 0, S0 = n;  // Σx^4, Σx^3, Σx^2, Σx, n
    double S2Y = 0, S1Y = 0, S0Y = 0;                // Σx^2*y, Σx*y, Σy

    for (int i = 0; i < n; ++i)
    {
        double xi  = X[i];
        double xi2 = xi * xi;
        double xi3 = xi2 * xi;
        double xi4 = xi3 * xi;

        S4  += xi4;
        S3  += xi3;
        S2  += xi2;
        S1  += xi;

        S2Y += xi2 * Y[i];
        S1Y += xi  * Y[i];
        S0Y += Y[i];
    }

    // 构建 3x3 系数矩阵 A 和 3x1 右端向量 B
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
        std::cerr << "[错误] 法方程组奇异，无法求解（数据可能共线或退化）" << std::endl;
        return 1;
    }

    double a = B[0];
    double b = B[1];
    double c = B[2];

    // ════════════════════════════════════════════════════════════════
    //  第 4 步：打印拟合结果
    // ════════════════════════════════════════════════════════════════
    std::cout << std::fixed << std::setprecision(6);
    std::cout << "\n════════════════ 拟合结果 ════════════════" << std::endl;
    std::cout << "  a = " << a << std::endl;
    std::cout << "  b = " << b << std::endl;
    std::cout << "  c = " << c << std::endl;
    std::cout << "\n  拟合抛物线方程：" << std::endl;
    std::cout << "  y = " << a << " * x^2 + (" << b << ") * x + (" << c << ")" << std::endl;

    // ════════════════════════════════════════════════════════════════
    //  第 5 步：计算均方误差 MSE = (1/n) * Σ(yi - ŷi)^2
    // ════════════════════════════════════════════════════════════════
    double mse = 0.0;
    for (int i = 0; i < n; ++i)
    {
        double y_pred = a * X[i] * X[i] + b * X[i] + c;
        double diff = Y[i] - y_pred;
        mse += diff * diff;
    }
    mse /= n;
    std::cout << "\n  均方误差 MSE = " << mse << std::endl;
    std::cout << "  均方根误差 RMSE = " << std::sqrt(mse) << std::endl;
    std::cout << "══════════════════════════════════════════\n" << std::endl;

    // ════════════════════════════════════════════════════════════════
    //  第 6 步：将 a, b, c 保存到 params.txt
    //  格式：空格分隔的三个浮点数
    // ════════════════════════════════════════════════════════════════
    std::ofstream fout("params.txt");
    if (!fout.is_open())
    {
        std::cerr << "[错误] 无法写入 params.txt" << std::endl;
        return 1;
    }
    fout << std::fixed << std::setprecision(6);
    fout << a << " " << b << " " << c << std::endl;
    fout.close();

    std::cout << "[完成] 参数已保存至 params.txt" << std::endl;

    return 0;
}
