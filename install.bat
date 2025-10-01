@echo off
echo ============================================
echo   情感识别系统环境安装脚本
echo ============================================
echo.

echo 检查Python环境...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未检测到Python环境，请先安装Python 3.7+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo Python环境检测通过
echo.

echo 检查pip版本...
python -m pip install --upgrade pip
if %errorlevel% neq 0 (
    echo 警告: pip升级失败，尝试继续安装...
)

echo.
echo 开始安装依赖包...
echo ============================================

python -m pip install -r requirements.txt

if %errorlevel% equ 0 (
    echo.
    echo ============================================
    echo   环境安装完成！
    echo ============================================
    echo.
    echo 启动应用命令: python app.py
    echo 访问地址: http://localhost:5000
    echo.
) else (
    echo.
    echo ============================================
    echo   环境安装失败！
    echo ============================================
    echo 请检查网络连接或手动安装依赖包
    echo.
)

pause
