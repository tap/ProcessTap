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

set(MONITOR_SANITIZE "" CACHE STRING "A sanitizer to build under: thread, address or undefined")
if(MONITOR_SANITIZE)
    target_compile_options(monitor INTERFACE -fsanitize=${MONITOR_SANITIZE} -fno-sanitize-recover=all -g)
    target_link_options(monitor INTERFACE -fsanitize=${MONITOR_SANITIZE})
endif()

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
monitor_numbers(threads_numbers threads.md)

# The code beside real threads. -DMONITOR_SANITIZE=thread builds everything under the thread
# sanitizer, which is how CI runs this a second time.
find_package(Threads REQUIRED)
add_executable(threads_stress tests/threads_stress.cpp)
target_link_libraries(threads_stress PRIVATE monitor Threads::Threads)
add_test(NAME threads_stress COMMAND threads_stress)

# The monitor's calls on one thread, where each count is exact.
add_executable(monitor_calls tests/monitor_calls.cpp)
target_link_libraries(monitor_calls PRIVATE monitor)
add_test(NAME monitor_calls COMMAND monitor_calls)

# MON-010, from the compiler's own account: what the monitor's object needs from outside itself
# has no allocator, exception or run-time type information in it. The second object allocates,
# and its test must fail, so the first one's pass means something.
function(monitor_image name)
    add_library(${name} OBJECT tests/${name}.cpp)
    target_link_libraries(${name} PRIVATE monitor)
    add_test(NAME ${name}_needs_no_heap
        COMMAND Python3::Interpreter ${CMAKE_CURRENT_SOURCE_DIR}/../tools/check_no_heap.py
            --nm ${CMAKE_NM} $<TARGET_OBJECTS:${name}>)
endfunction()

monitor_image(monitor_image)
monitor_image(image_that_allocates)
set_tests_properties(image_that_allocates_needs_no_heap PROPERTIES WILL_FAIL TRUE)
