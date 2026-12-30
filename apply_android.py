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

patch("scribus/CMakeLists.txt", "add_executable(${EXE_NAME}", "qt_add_executable(${EXE_NAME} MANUAL_FINALIZATION")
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
