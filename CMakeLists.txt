cmake_minimum_required(VERSION 3.16)

project(fireable_portfolio LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_executable(fireable_portfolio
  src/main.cpp
)

if (WIN32)
  target_link_libraries(fireable_portfolio PRIVATE ws2_32)
endif()

if (MSVC)
  target_compile_options(fireable_portfolio PRIVATE /W4)
else()
  target_compile_options(fireable_portfolio PRIVATE -Wall -Wextra -Wpedantic)
endif()
