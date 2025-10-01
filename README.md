# 情感识别系统环境安装指南

## 系统要求

- **操作系统**: Windows 10/11, macOS 10.15+, Ubuntu 18.04+ 或其他 Linux 发行版
- **Python**: 3.7 或更高版本
- **内存**: 至少 4GB RAM (推荐 8GB+)
- **存储空间**: 至少 2GB 可用空间

## 快速安装

### Windows 用户
1. 双击运行 `install.bat` 文件
2. 按照提示完成安装

### Linux/macOS 用户
1. 打开终端，进入项目目录
2. 给脚本添加执行权限: `chmod +x install.sh`
3. 运行安装脚本: `./install.sh`

## 手动安装步骤

### 1. 安装 Python
如果系统没有安装 Python，请从 [Python官网](https://www.python.org/downloads/) 下载并安装。

### 2. 安装依赖包
```bash
# 升级 pip
python -m pip install --upgrade pip

# 安装依赖包
pip install -r requirements.txt
```

## 依赖包说明

### 核心依赖
- **tensorflow**: 深度学习框架，用于模型训练和推理
- **keras**: 高级神经网络 API，简化模型构建

### 数据处理
- **numpy**: 数值计算库，处理数组和矩阵运算
- **pandas**: 数据分析库，处理结构化数据

### 图像处理
- **opencv-python**: 计算机视觉库，用于图像处理和人脸检测
- **Pillow**: Python 图像处理库

### Web框架
- **Flask**: 轻量级 Web 框架，用于构建 Web 应用

### 其他工具
- **requests**: HTTP 请求库，用于下载数据集
- **zipfile36**: 文件压缩解压工具

## 验证安装

安装完成后，可以运行以下命令验证环境是否配置正确：

```bash
python -c "import tensorflow as tf; import keras; import cv2; import flask; print('环境配置成功！')"
```

## 启动应用

```bash
python app.py
```

应用启动后，在浏览器中访问: http://localhost:5000

## 常见问题

### 1. 安装速度慢
- 使用国内镜像源加速安装：
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
```

### 2. TensorFlow 安装失败
- 确保 Python 版本兼容性
- 尝试安装 CPU 版本：
```bash
pip install tensorflow-cpu
```

### 3. OpenCV 安装问题
- 在某些系统上可能需要安装系统依赖：
```bash
# Ubuntu/Debian
sudo apt-get install libopencv-dev python3-opencv

# macOS
brew install opencv
```

### 4. 权限问题 (Linux/macOS)
- 使用虚拟环境避免权限问题：
```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
# 或 venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

## 虚拟环境推荐

建议使用虚拟环境来隔离项目依赖：

```bash
# 创建虚拟环境
python -m venv emotion_env

# 激活虚拟环境
# Windows:
emotion_env\Scripts\activate
# Linux/macOS:
source emotion_env/bin/activate

# 安装依赖
pip install -r requirements.txt

# 退出虚拟环境
deactivate
```

## 技术支持

如果遇到安装问题，请检查：
1. Python 版本是否符合要求
2. 网络连接是否正常
3. 系统权限是否足够
4. 磁盘空间是否充足

如需进一步帮助，请提供详细的错误信息。
