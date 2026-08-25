import os

import uvicorn

from app import app as fastapi_app

DEFAULT_PORT = 8200


def main():
    # 本服务使用 GPU (CUDA) 推理, 不能使用 gunicorn 多进程:
    # gunicorn 通过 fork 创建 worker, 而 master 进程 import app 时已初始化 CUDA,
    # fork 后的子进程无法再使用 CUDA ("Cannot re-initialize CUDA in forked subprocess")。
    # uvicorn 单进程不 fork, CUDA 无此限制;
    # 并发由 uvicorn 内部线程池承担 (FastAPI 的 def 端点自动在线程池中执行)。
    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', DEFAULT_PORT))
    uvicorn.run(fastapi_app, host=host, port=port, access_log=False, log_level='error')


if __name__ == '__main__':
    main()
