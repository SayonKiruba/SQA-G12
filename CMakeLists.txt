cmake_minimum_required(VERSION 4.3)
project(SQA_G12)

set(CMAKE_CXX_STANDARD 14)

find_package(Python3 REQUIRED COMPONENTS Interpreter)

include_directories(Phase04/Frontend)

add_executable(SQA_G12
        Phase04/Frontend/main.cpp
        Phase04/Frontend/BackendClient.cpp
        Phase04/Frontend/BackendClient.h
        Phase04/Frontend/FrontEnd.h
        Phase04/Frontend/User.h
        Phase04/Frontend/Game.h
        Phase04/Frontend/FrontEnd.cpp
        Phase04/Frontend/TransactionManager.cpp
        Phase04/Frontend/TransactionManager.h)

target_compile_definitions(SQA_G12 PRIVATE
        SQA_PYTHON_EXECUTABLE="${Python3_EXECUTABLE}"
        SQA_BACKEND_WORKER_PATH="${CMAKE_CURRENT_SOURCE_DIR}/Phase04/Backend/worker.py")
