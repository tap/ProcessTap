# Copyright 2026 Timothy Place
#
#     cmake -S . -B build && cmake --build build && ctest --test-dir build --output-on-failure

cmake_minimum_required(VERSION 3.20)
project(gauge LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_library(gauge INTERFACE)
target_include_directories(gauge INTERFACE include)
target_compile_options(gauge INTERFACE -Wall -Wextra -Wpedantic -Wconversion -Werror)

enable_testing()
find_package(Python3 REQUIRED COMPONENTS Interpreter)

# A test prints its design's numbers from the code. It is run twice: once for its own verdict,
# and once to hold each line it prints to the design. Without the second, a number in the code
# can leave the design's and nothing fails.
add_executable(scale_numbers tests/scale_numbers.cpp)
target_link_libraries(scale_numbers PRIVATE gauge)
add_test(NAME scale_numbers COMMAND scale_numbers)
add_test(NAME scale_numbers_are_the_designs
    COMMAND Python3::Interpreter ${CMAKE_CURRENT_SOURCE_DIR}/tools/check_design.py
        --printed-by $<TARGET_FILE:scale_numbers> ${CMAKE_CURRENT_SOURCE_DIR}/design/scale.md)
