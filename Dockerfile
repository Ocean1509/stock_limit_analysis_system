# 使用官方Python运行时作为基础镜像
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 复制依赖项配置文件
COPY requirements.txt .

# 安装依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制项目文件
COPY . .

# 暴露应用端口
EXPOSE 8000

# 运行应用
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]