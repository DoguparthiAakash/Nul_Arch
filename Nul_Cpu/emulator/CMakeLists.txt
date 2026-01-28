cmake_minimum_required(VERSION 3.10)
project(GlacierCPU_Emulator)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Include directories
include_directories(include)

# Find SDL2
find_package(SDL2)

# Source files for basic emulator
set(SOURCES
    src/cpu_core.cpp
    src/main.cpp
)

# Basic emulator (no graphics)
add_executable(glacier_emu ${SOURCES})

if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
    target_compile_options(glacier_emu PRIVATE -Wall -Wextra -O2)
endif()

# Graphics emulator (requires SDL2)
if(SDL2_FOUND)
    message(STATUS "SDL2 found - building graphics emulator")
    
    set(GRAPHICS_SOURCES
        src/cpu_core.cpp
        src/display.cpp
        src/main_graphics.cpp
    )
    
    add_executable(glacier_emu_graphics ${GRAPHICS_SOURCES})
    target_link_libraries(glacier_emu_graphics SDL2::SDL2)
    
    if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
        target_compile_options(glacier_emu_graphics PRIVATE -Wall -Wextra -O2)
    endif()
    
    # CPU-driven graphics (CPU emulator renders pixels)
    set(CPU_GRAPHICS_SOURCES
        src/cpu_core.cpp
        src/display.cpp
        src/main_cpu_graphics.cpp
    )
    
    add_executable(glacier_emu_cpu_graphics ${CPU_GRAPHICS_SOURCES})
    target_link_libraries(glacier_emu_cpu_graphics SDL2::SDL2)
    target_compile_definitions(glacier_emu_cpu_graphics PRIVATE GLACIER_GRAPHICS_ENABLED)
    
    if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
        target_compile_options(glacier_emu_cpu_graphics PRIVATE -Wall -Wextra -O2)
    endif()
    
    # Pure CPU-driven graphics (shows step-by-step execution)
    set(CPU_PURE_SOURCES
        src/cpu_core.cpp
        src/display.cpp
        src/main_cpu_pure.cpp
    )
    
    add_executable(glacier_emu_cpu_pure ${CPU_PURE_SOURCES})
    target_link_libraries(glacier_emu_cpu_pure SDL2::SDL2)
    target_compile_definitions(glacier_emu_cpu_pure PRIVATE GLACIER_GRAPHICS_ENABLED)
    
    if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
        target_compile_options(glacier_emu_cpu_pure PRIVATE -Wall -Wextra -O2)
    endif()
    
    install(TARGETS glacier_emu_graphics glacier_emu_cpu_graphics glacier_emu_cpu_pure DESTINATION bin)
else()
    message(WARNING "SDL2 not found - graphics emulator will not be built")
    message(STATUS "Install SDL2: sudo apt-get install libsdl2-dev")
endif()

# Installation
install(TARGETS glacier_emu DESTINATION bin)
