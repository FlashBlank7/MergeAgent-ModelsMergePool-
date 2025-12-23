import os
import sys
import subprocess

# test

# 获取当前目录
current_dir = os.path.dirname(os.path.abspath(__file__))

# 设置backend目录
backend_dir = os.path.join(current_dir, "src", "backend")

# 切换到backend目录
os.chdir(backend_dir)

# 检查requirements.txt是否存在
requirements_file = os.path.join(backend_dir, "requirements.txt")
if os.path.exists(requirements_file):
    print("Installing dependencies...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", requirements_file])

# 启动uvicorn服务器
print("Starting server...")
subprocess.call([sys.executable, "-m", "uvicorn", "main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"])