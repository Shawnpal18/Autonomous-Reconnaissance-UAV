cmake_minimum_required(VERSION 3.8)
project(recon_f450_description)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY launch models worlds config
  DESTINATION share/${PROJECT_NAME}
)

ament_package()