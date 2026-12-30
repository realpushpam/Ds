"""Run from the Scribus source root: python3 apply_android.py"""
from pathlib import Path

def patch(file, old, new):
    p = Path(file)
    s = p.read_text(encoding="utf-8")
    if new in s:
        return
    if old not in s:
        raise SystemExit(f"Not found in {file}: {old!r}")
    p.write_text(s.replace(old, new), encoding="utf-8")
    print("patched", file)

# Plugins link against the main target. Android plugins cannot link a MODULE
# library (what qt_add_executable makes), so build it as SHARED there.
MACRO = """macro(scribus_add_app name)
\tif(ANDROID)
\t\tset(_srcs ${ARGN})
\t\tlist(REMOVE_ITEM _srcs WIN32 MACOSX_BUNDLE)
\t\tadd_library(${name} SHARED ${_srcs})
\t\tset_target_properties(${name} PROPERTIES
\t\t\tC_VISIBILITY_PRESET default
\t\t\tCXX_VISIBILITY_PRESET default
\t\t\t_qt_is_android_executable TRUE)
\t\tqt6_android_apply_arch_suffix(${name})
\telse()
\t\tqt_add_executable(${name} MANUAL_FINALIZATION ${ARGN})
\tendif()
endmacro()
"""
f = Path("scribus/CMakeLists.txt")
t = f.read_text(encoding="utf-8")
if "scribus_add_app" not in t:
    if "add_executable(${EXE_NAME}" not in t:
        raise SystemExit("add_executable not found in scribus/CMakeLists.txt")
    f.write_text(MACRO + t.replace("add_executable(${EXE_NAME}", "scribus_add_app(${EXE_NAME}"), encoding="utf-8")
    print("patched", f)
p = Path("scribus/CMakeLists.txt")
s = p.read_text(encoding="utf-8")
if "qt_finalize_target" not in s:
    p.write_text(s + """
if(ANDROID)
	set_target_properties(${EXE_NAME} PROPERTIES
		QT_ANDROID_PACKAGE_SOURCE_DIR "${CMAKE_SOURCE_DIR}/android"
		QT_ANDROID_MIN_SDK_VERSION 28
		QT_ANDROID_EXTRA_LIBS "${Python3_LIBRARY}")
endif()
qt_finalize_target(${EXE_NAME})
""", encoding="utf-8")

patch("CMakeLists_Dependencies.cmake", "if(NOT WIN32 AND NOT HAIKU)\n\tfind_package(Cups",
      "if(NOT WIN32 AND NOT HAIKU AND NOT ANDROID)\n\tfind_package(Cups")
m = "scribus/main_nix.cpp"
patch(m, "#if !defined(Q_OS_MACOS)\n", "#if !defined(Q_OS_MACOS) && !defined(Q_OS_ANDROID)\n")
patch(m, "\tScribusQApp app(argc, argv);\n", """	ScribusQApp app(argc, argv);
#ifdef Q_OS_ANDROID
	// Bigger touch targets for tablets
	app.setStyleSheet("QToolButton{min-width:40px;min-height:40px;}"
		"QMenu::item{padding:12px 24px;} QScrollBar:vertical{width:24px;}"
		"QScrollBar:horizontal{height:24px;}");
#endif
""")
