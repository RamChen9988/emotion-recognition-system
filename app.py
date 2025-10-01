import os
import sys
import time
import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.preprocessing.image import img_to_array, load_img
from tensorflow.keras.callbacks import EarlyStopping
import cv2
from flask import Flask, render_template, Response, request, jsonify
import base64
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
import requests
from zipfile import ZipFile
import shutil

app = Flask(__name__)

# 配置
FER2013_URL = "https://www.dropbox.com/s/opuvvdv3uligypx/fer2013.csv?dl=1"
MODEL_PATH = "model/emotion_model.h5"
DATA_PATH = "data/fer2013.csv"
IMAGE_SIZE = (48, 48)

# 表情类别中文映射
EMOTION_LABELS = {
    0: "愤怒",
    1: "厌恶",
    2: "恐惧",
    3: "开心",
    4: "悲伤",
    5: "惊讶",
    6: "中性"
}

# 全局模型变量
model = None

def download_file(url, destination):
    """下载文件并显示进度"""
    try:
        response = requests.get(url, stream=True)
        total_size = int(response.headers.get('content-length', 0))
        block_size = 1024
        wrote = 0
        
        with open(destination, 'wb') as f:
            for data in response.iter_content(block_size):
                wrote += len(data)
                f.write(data)
                done = int(50 * wrote / total_size)
                sys.stdout.write("\r[{}{}] {:.2f}%".format('=' * done, ' ' * (50 - done), (wrote / total_size) * 100))
                sys.stdout.flush()
        print("\n下载完成")
        return True
    except Exception as e:
        print(f"下载失败: {e}")
        return False

def load_and_preprocess_data():
    """加载并预处理FER2013数据集"""
    if not os.path.exists(DATA_PATH):
        print("正在下载FER2013数据集...")
        if not download_file(FER2013_URL, DATA_PATH):
            raise Exception("无法下载数据集，请检查网络连接")
    
    # 读取数据
    data = pd.read_csv(DATA_PATH)
    
    # 分割训练集、验证集和测试集
    train_data = data[data['Usage'] == 'Training']
    val_data = data[data['Usage'] == 'PublicTest']
    test_data = data[data['Usage'] == 'PrivateTest']
    
    # 处理图像数据
    def process_images(data):
        images = []
        labels = []
        for index, row in data.iterrows():
            # 将像素字符串转换为数组
            pixels = np.array(row['pixels'].split(), dtype='uint8')
            # 重塑为48x48图像
            image = pixels.reshape(IMAGE_SIZE[0], IMAGE_SIZE[1], 1)
            images.append(image)
            labels.append(row['emotion'])
        
        # 归一化
        images = np.array(images) / 255.0
        # 转换标签为独热编码
        labels = to_categorical(np.array(labels), num_classes=7)
        return images, labels
    
    print("正在预处理数据...")
    x_train, y_train = process_images(train_data)
    x_val, y_val = process_images(val_data)
    x_test, y_test = process_images(test_data)
    
    return (x_train, y_train), (x_val, y_val), (x_test, y_test)

def build_model():
    """构建表情识别模型"""
    model = Sequential([
        # 第一个卷积块
        Conv2D(32, (3, 3), activation='relu', input_shape=(IMAGE_SIZE[0], IMAGE_SIZE[1], 1)),
        MaxPooling2D((2, 2)),
        Dropout(0.25),
        
        # 第二个卷积块
        Conv2D(64, (3, 3), activation='relu'),
        MaxPooling2D((2, 2)),
        Dropout(0.25),
        
        # 第三个卷积块
        Conv2D(128, (3, 3), activation='relu'),
        MaxPooling2D((2, 2)),
        Dropout(0.25),
        
        # 全连接层
        Flatten(),
        Dense(128, activation='relu'),
        Dropout(0.5),
        Dense(7, activation='softmax')
    ])
    
    model.compile(
        optimizer='adam',
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    return model

def train_model():
    """训练模型"""
    # 加载数据
    (x_train, y_train), (x_val, y_val), (x_test, y_test) = load_and_preprocess_data()
    
    # 构建模型
    model = build_model()
    
    # 设置早停策略
    early_stopping = EarlyStopping(
        monitor='val_loss',
        patience=5,
        restore_best_weights=True
    )
    
    # 训练模型
    print("开始训练模型...")
    history = model.fit(
        x_train, y_train,
        epochs=30,
        batch_size=64,
        validation_data=(x_val, y_val),
        callbacks=[early_stopping]
    )
    
    # 评估模型
    test_loss, test_acc = model.evaluate(x_test, y_test)
    print(f"测试集准确率: {test_acc:.4f}")
    
    # 保存模型
    model.save(MODEL_PATH)
    print(f"模型已保存至 {MODEL_PATH}")
    
    return model

def load_emotion_model():
    """加载模型，如果本地没有则训练"""
    global model
    if model is None:
        if os.path.exists(MODEL_PATH):
            print(f"加载本地模型 {MODEL_PATH}")
            model = load_model(MODEL_PATH)
        else:
            print("本地模型不存在，开始训练新模型...")
            model = train_model()
    return model

def preprocess_image(image):
    """预处理图像以适应模型输入"""
    # 转换为灰度图
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    # 调整大小
    resized = cv2.resize(gray, IMAGE_SIZE)
    # 归一化
    normalized = resized / 255.0
    # 调整形状以匹配模型输入
    reshaped = normalized.reshape(1, IMAGE_SIZE[0], IMAGE_SIZE[1], 1)
    return reshaped

def predict_emotion(image):
    """预测图像中的表情"""
    # 确保模型已加载
    load_emotion_model()
    
    # 预处理图像
    processed = preprocess_image(image)
    
    # 预测
    prediction = model.predict(processed)
    emotion_idx = np.argmax(prediction)
    confidence = np.max(prediction)
    
    return EMOTION_LABELS[emotion_idx], confidence

# 人脸检测
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

def detect_faces(image):
    """检测图像中的人脸"""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
    return faces

def get_chinese_font():
    """获取中文字体，优先使用系统字体"""
    # 尝试常见的中文字体路径
    font_paths = [
        # Windows 系统字体
        "C:/Windows/Fonts/simhei.ttf",  # 黑体
        "C:/Windows/Fonts/simsun.ttc",  # 宋体
        "C:/Windows/Fonts/msyh.ttc",    # 微软雅黑
        "C:/Windows/Fonts/msyhbd.ttc",  # 微软雅黑粗体
    ]
    
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                print(f"尝试加载字体: {font_path}")
                font = ImageFont.truetype(font_path, 20)
                print(f"字体加载成功: {font_path}")
                return font
            except Exception as e:
                print(f"字体加载失败 {font_path}: {e}")
                continue
    
    # 如果找不到系统字体，尝试使用默认字体
    print("使用默认字体")
    return ImageFont.load_default()

def draw_chinese_text(image, text, position, font_size=20, color=(0, 255, 0)):
    """在图像上绘制中文文本"""
    # 将OpenCV图像转换为PIL图像
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(image_rgb)
    
    # 创建绘图对象
    draw = ImageDraw.Draw(pil_image)
    
    # 获取字体
    font = get_chinese_font()
    
    # 绘制文本
    draw.text(position, text, font=font, fill=color)
    
    # 转换回OpenCV格式
    return cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)

def add_text_to_image(image, text, position, font_scale=0.9, color=(0, 255, 0), thickness=2):
    """在图像上添加文本，支持中英文混合"""
    # 强制使用PIL绘制中文文本，因为OpenCV不支持中文
    return draw_chinese_text(image, text, position, int(font_scale * 20), color)

def generate_frames():
    """生成摄像头视频流帧，带有表情识别"""
    camera = cv2.VideoCapture(0)  # 0表示默认摄像头
    
    if not camera.isOpened():
        raise Exception("无法打开摄像头")
    
    while True:
        success, frame = camera.read()
        if not success:
            break
        
        # 检测人脸
        faces = detect_faces(frame)
        
        # 对每个人脸进行表情识别
        for (x, y, w, h) in faces:
            # 提取人脸区域
            face = frame[y:y+h, x:x+w]
            
            # 预测表情
            emotion, confidence = predict_emotion(face)
            
            # 在画面上绘制矩形
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            
            # 使用支持中文的文本绘制函数
            # 调整文本位置，确保显示在边框上方
            label = f"{emotion} ({confidence:.2f})"
            text_y = max(y - 25, 25)  # 确保文本不会超出图像顶部
            frame = add_text_to_image(frame, label, (x, text_y), 0.9, (0, 255, 0), 2)
        
        # 转换为JPEG格式
        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        
        # 使用yield返回视频流
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
    
    camera.release()

# 路由
@app.route('/')
def index():
    """主页"""
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    """视频流路由"""
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/predict_image', methods=['POST'])
def predict_image():
    """处理上传的图片并预测表情"""
    if 'image' not in request.files:
        return jsonify({'error': '未上传图片'})
    
    file = request.files['image']
    
    if file.filename == '':
        return jsonify({'error': '未选择图片'})
    
    if file:
        # 读取图片
        image = Image.open(file.stream)
        image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        
        # 检测人脸
        faces = detect_faces(image)
        
        results = []
        # 对每个人脸进行表情识别
        for (x, y, w, h) in faces:
            face = image[y:y+h, x:x+w]
            emotion, confidence = predict_emotion(face)
            results.append({
                'emotion': emotion,
                'confidence': float(confidence),
                'position': (int(x), int(y), int(w), int(h))
            })
        
        # 绘制结果并转换为base64
        for result in results:
            x, y, w, h = result['position']
            cv2.rectangle(image, (x, y), (x+w, y+h), (0, 255, 0), 2)
            label = f"{result['emotion']} ({result['confidence']:.2f})"
            # 调整文本位置，确保显示在边框上方
            text_y = max(y - 15, 15)  # 确保文本不会超出图像顶部
            image = add_text_to_image(image, label, (x, text_y), 0.9, (0, 255, 0), 2)
        
        # 转换为base64
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(image_rgb)
        buf = BytesIO()
        pil_img.save(buf, format='JPEG')
        img_str = base64.b64encode(buf.getvalue()).decode('utf-8')
        
        return jsonify({
            'results': results,
            'image': img_str
        })

@app.route('/health')
def health_check():
    """健康检查接口"""
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    # 确保模型已加载
    load_emotion_model()
    # 启动Flask应用
    app.run(host='0.0.0.0', port=5000, debug=True)
