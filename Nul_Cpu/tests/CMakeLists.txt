cmake_minimum_required(VERSION 3.10)
project(GlacierCPU_Tests)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Include directories
include_directories(../emulator/include)

# Source files
set(CPU_SOURCES
    ../emulator/src/cpu_core.cpp
)

# Factorial test
add_executable(factorial_test 
    factorial_test.cpp
    ${CPU_SOURCES}
)

# Compiler flags
if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
    target_compile_options(factorial_test PRIVATE -Wall -Wextra -O2)
endif()
