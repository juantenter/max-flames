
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

android.api = 33
android.minapi = 24
android.ndk = 25b
android.archs = arm64-v8a
android.accept_sdk_license = True
android.allow_backup = False
android.enable_androidx = True

icon.filename = assets/app_icon.png
android.permissions =

p4a.branch = v2024.01.21

[buildozer]
log_level = 2
warn_on_root = 1

