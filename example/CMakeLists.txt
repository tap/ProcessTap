# Copyright 2026 Timothy Place
#
# The signal level monitor: header-only C++17, built as its targets are, with no exceptions and
# no run-time type information (MON-010), and with every warning an error.
#
#     cmake -S example -B build && cmake --build build && ctest --test-dir build --output-on-failure

cmake_minimum_required(VERSION 3.20)
project(monitor LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
if(NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release)
endif()

add_library(monitor INTERFACE)
target_include_directories(monitor INTERFACE include)
target_compile_options(monitor INTERFACE
    -fno-exceptions -fno-rtti -Wall -Wextra -Wpedantic -Wconversion -Wshadow -Werror)

enable_testing()
find_package(Python3 REQUIRED COMPONENTS Interpreter)

# A test prints its design's numbers from the code. It is run twice: once for its own verdict,
# each row against what its requirement allows, and once to hold each line to the design.
function(monitor_numbers name design)
    add_executable(${name} tests/${name}.cpp)
    target_link_libraries(${name} PRIVATE monitor)
    add_test(NAME ${name} COMMAND ${name})
    add_test(NAME ${name}_are_the_designs
        COMMAND Python3::Interpreter ${CMAKE_CURRENT_SOURCE_DIR}/../tools/check_design.py
            --printed-by $<TARGET_FILE:${name}> ${CMAKE_CURRENT_SOURCE_DIR}/design/${design})
endfunction()

monitor_numbers(level_numbers level.md)
