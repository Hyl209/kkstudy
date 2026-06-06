@echo off
chcp 65001 >nul 2>&1
title 中医助理技能刷题
cd /d "%~dp0"

echo ========================================
echo   中医助理技能刷题 - 启动中...
echo ========================================
echo.

:: 检查 node_modules
if not exist "node_modules" (
    echo [1/3] 首次运行，安装依赖中...
    call npm install
    echo.
)

:: 构建主进程
echo [2/3] 编译主进程...
call npx tsc -p tsconfig.main.json
if errorlevel 1 (
    echo 编译失败，请检查代码错误
    pause
    exit /b 1
)

:: 构建渲染进程
echo [3/3] 构建前端...
call npx vite build
if errorlevel 1 (
    echo 构建失败，请检查代码错误
    pause
    exit /b 1
)

echo.
echo ========================================
echo   启动应用
echo ========================================
echo.
call npx electron .

pause
