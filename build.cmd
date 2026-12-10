@echo off
rem Double-click to build Mods.BattletechUCU.MechCommander.Armory and install it into UCU.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0build.ps1" %*
