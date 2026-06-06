# 一键编译运行 main.cpp
$CMAKE = "C:\Program Files\Microsoft Visual Studio\18\Community\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin\cmake.exe"
$PROJECT_DIR = "D:\VSCode_OpenCV_Demo"

Set-Location $PROJECT_DIR

Write-Host "[1/3] 配置 CMake..." -ForegroundColor Cyan
& $CMAKE -B build -S .
if ($LASTEXITCODE -ne 0) { Write-Host "CMake 配置失败" -ForegroundColor Red; exit 1 }

Write-Host "[2/3] 编译..." -ForegroundColor Cyan
& $CMAKE --build build --config Debug
if ($LASTEXITCODE -ne 0) { Write-Host "编译失败" -ForegroundColor Red; exit 1 }

Write-Host "[3/3] 运行程序..." -ForegroundColor Cyan
& ".\build\Debug\VSCode_OpenCV_Demo.exe"
