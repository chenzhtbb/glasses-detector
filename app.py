import base64
import os
import tempfile

import gunicorn.app.base
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from service.glasses_detector import Detector

app = FastAPI(title="眼镜检测服务")
detector = Detector()


class DetectRequest(BaseModel):
    image_base64: str


def guess_extension(data: bytes) -> str:
    if data.startswith(b'\xff\xd8\xff'):
        return '.jpg'
    if data.startswith(b'\x89PNG'):
        return '.png'
    if data.startswith(b'GIF8'):
        return '.gif'
    if data.startswith(b'BM'):
        return '.bmp'
    if data.startswith(b'RIFF') and data[8:12] == b'WEBP':
        return '.webp'
    return '.jpg'


@app.get("/")
def index():
    return {"message": "眼镜检测服务已启动"}


@app.post("/detect")
def detect(req: DetectRequest):
    b64 = req.image_base64.strip()
    if ',' in b64 and b64.startswith('data:'):
        b64 = b64.split(',', 1)[1]

    try:
        image_bytes = base64.b64decode(b64)
    except Exception:
        raise HTTPException(status_code=400, detail="base64 解码失败")

    if not image_bytes:
        raise HTTPException(status_code=400, detail="图片数据为空")

    with tempfile.NamedTemporaryFile(suffix=guess_extension(image_bytes), delete=False) as f:
        f.write(image_bytes)
        tmp_path = f.name
    try:
        worn = detector.fit(tmp_path)
    finally:
        os.remove(tmp_path)

    return {"result": worn}


class StandaloneApplication(gunicorn.app.base.BaseApplication):
    def __init__(self, app, options=None):
        self.options = options or {}
        self.application = app
        super().__init__()

    def load_config(self):
        for key, value in self.options.items():
            self.cfg.set(key.lower(), value)

    def load(self):
        return self.application


if __name__ == '__main__':
    workers = int(os.environ.get('WORKERS', max(1, os.cpu_count() or 1)))
    port = int(os.environ.get('PORT', 8200))
    StandaloneApplication(
        app,
        {
            'bind': f'0.0.0.0:{port}',
            'workers': workers,
            'worker_class': 'uvicorn.workers.UvicornWorker',
            'accesslog': None,
            'errorlog': '-',
            'loglevel': 'error',
        },
    ).run()
