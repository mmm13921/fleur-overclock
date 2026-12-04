cmake_minimum_required(VERSION 3.22.1)
project(cpubench C ASM)
add_library(cpubench SHARED bridge.c workload.S)
target_compile_options(cpubench PRIVATE -O3)
