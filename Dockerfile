# ============================================================
# 眼镜检测服务 Docker 镜像
# 目标平台: NVIDIA DGX Spark (aarch64 / arm64, Blackwell GPU)
# 构建:     docker build -t glasses-detector .
# 运行:     docker run --gpus all -p 8200:8200 glasses-detector
# ============================================================
FROM nvcr.io/nvidia/pytorch:26.06-py3

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# 2) 安装项目其余依赖 (glasses-detector 检测到已装 torch 后不会重复下载)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 3) 复制项目代码
COPY . .

# 4) 预置预训练模型权重, 避免首次运行联网下载
#    glasses-detector 通过 torch.hub 加载权重, 缓存目录为 /root/.cache/torch/hub/checkpoints
COPY weights/classification_anyglasses_shufflenet_v2_x1_0.pth \
    /root/.cache/torch/hub/checkpoints/classification_anyglasses_shufflenet_v2_x1_0.pth

EXPOSE 8200

# 默认生产模式: uvicorn 单进程 (CUDA 推理, 并发由 uvicorn 线程池承担)
CMD ["python", "main.py"]
