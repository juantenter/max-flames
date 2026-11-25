[app]
title = MAX FLAMES
package.name = maxflames
package.domain = com.maxstudios
source.dir = .
source.include_exts = py,kv,png,wav,txt,md,json
source.exclude_dirs = tests,.git,.venv,venv,__pycache__
source.exclude_patterns = ui.py
version = 1.0.0
requirements = python3,kivy,plyer
orientation = portrait
fullscreen = 0
android.api = 36
android.minapi = 24
android.ndk = 28c
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.allow_backup = False
android.enable_androidx = True
android.release_artifact = aab
icon.filename = assets/app_icon.png
android.permissions =

[buildozer]
log_level = 2
warn_on_root = 1
