@echo off
chcp 65001 >nul 2>&1
title 中医助理刷题 - 开发模式
cd /d "%~dp0"

echo ========================================
echo   开发模式 - 热更新启动
echo ========================================
echo.
echo   Vite:  http://localhost:5173
echo   按 Ctrl+C 停止
echo ========================================
echo.

call npm run dev

pause
