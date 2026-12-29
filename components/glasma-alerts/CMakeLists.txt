# SPDX-License-Identifier: GPL-3.0-or-later
# Glasma Alerts: draws the question windows of Qt apps like the alerts of macOS.
# A small loader, which every Qt app starts with, and three parts it loads where
# they are needed: one for apps with Qt Widgets, one for the glass of their
# menus, and one for KDE's authentication agent, whose window is written in QML.
cmake_minimum_required(VERSION 3.20)
project(glasma-alerts LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

find_package(Qt6 6.5 REQUIRED COMPONENTS Core Gui Widgets Qml)
find_package(KF6WindowSystem REQUIRED)

add_library(glasmaalerts MODULE src/loader.cpp)
target_link_libraries(glasmaalerts PRIVATE Qt6::Core Qt6::Gui)
# Where this Qt keeps its plugins, to tell it from a Qt an app brings along.
get_target_property(QT_QMAKE Qt6::qmake IMPORTED_LOCATION)
execute_process(COMMAND ${QT_QMAKE} -query QT_INSTALL_PLUGINS
    OUTPUT_VARIABLE QT_PLUGINS OUTPUT_STRIP_TRAILING_WHITESPACE COMMAND_ERROR_IS_FATAL ANY)
target_compile_definitions(glasmaalerts PRIVATE QT_PLUGINS="${QT_PLUGINS}")

add_library(glasmaalerts_widgets MODULE src/alerts.cpp src/alerts.h src/defaultbutton.cpp src/defaultbutton.h src/mark.h src/glass.cpp src/glass.h)
target_link_libraries(glasmaalerts_widgets PRIVATE Qt6::Core Qt6::Gui Qt6::Widgets KF6::WindowSystem)

add_library(glasmaalerts_menus MODULE src/menus.cpp src/menus.h src/mark.h src/glass.cpp src/glass.h)
target_link_libraries(glasmaalerts_menus PRIVATE Qt6::Core Qt6::Gui Qt6::Widgets KF6::WindowSystem)

add_library(glasmaalerts_auth MODULE src/auth.cpp src/glass.cpp src/glass.h)
target_link_libraries(glasmaalerts_auth PRIVATE Qt6::Core Qt6::Gui Qt6::Qml KF6::WindowSystem)
set(GLASMA_DOCK_QML ${CMAKE_CURRENT_SOURCE_DIR}/../glasma-dock/qml)
foreach(shared FrostedSheen AlertButton)
    set_source_files_properties(${GLASMA_DOCK_QML}/${shared}.qml PROPERTIES QT_RESOURCE_ALIAS ${shared}.qml)
endforeach()
set_source_files_properties(qml/QuickAuthDialog.qml PROPERTIES QT_RESOURCE_ALIAS QuickAuthDialog.qml)
qt_add_resources(glasmaalerts_auth glasmaauth PREFIX /glasma/alerts
    FILES ${GLASMA_DOCK_QML}/FrostedSheen.qml ${GLASMA_DOCK_QML}/AlertButton.qml)
# Qt's file selectors take a file in a folder named after the platform over
# the one beside that folder: here the agent's own window.
qt_add_resources(glasmaalerts_auth glasmaauthwindow PREFIX /qml/+linux
    FILES qml/QuickAuthDialog.qml)

set_target_properties(glasmaalerts glasmaalerts_widgets glasmaalerts_menus glasmaalerts_auth PROPERTIES PREFIX "" CXX_VISIBILITY_PRESET hidden)
