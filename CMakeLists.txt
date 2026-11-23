cmake_minimum_required(VERSION 3.16)

project(busy_loop_experiment LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_executable(busy_loop
    src/busy_loop.cpp
)

add_executable(delayed_loop
    src/delayed_loop.cpp
)

