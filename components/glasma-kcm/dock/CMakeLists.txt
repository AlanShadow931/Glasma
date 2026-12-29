# SPDX-License-Identifier: GPL-3.0-or-later
kcmutils_add_qml_kcm(kcm_glasma_dock SOURCES dock.cpp)
target_link_libraries(kcm_glasma_dock PRIVATE glasmakcm)
