cmake_minimum_required(VERSION 3.20)
project(VSCode_OpenCV_Demo LANGUAGES CXX)

# ====== 就是这三行！专门对付微软编译器的中文乱码 ======
if(MSVC)
    add_compile_options(/utf-8)
endif()
# ========================================================

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# 新版 main.cpp 仅使用 C++ 标准库，无需 OpenCV
add_executable(${PROJECT_NAME} main.cpp)
