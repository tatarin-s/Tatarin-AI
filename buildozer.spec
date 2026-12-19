[app]
title = Tatarin-AI
package.name = tatarinai
package.domain = org.tatarinai
source.dir = .
source.include_exts = py,kv,png,jpg,atlas,txt,md
version = 0.1.0
requirements = python3,kivy
orientation = portrait
fullscreen = 0

[buildozer]
log_level = 2
warn_on_root = 1

[app:android]
android.permissions = INTERNET
android.api = 33
android.minapi = 23
android.archs = arm64-v8a
