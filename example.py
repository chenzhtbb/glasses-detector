import os

from service.glasses_detector import Detector


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    detector = Detector()

    for filename in ['0.jpg', '1.jpg']:
        image_path = os.path.join(base_dir, 'dataset', filename)
        worn = detector.fit(image_path)
        print(f'{filename}: {"佩戴眼镜" if worn else "未佩戴眼镜"}')


if __name__ == '__main__':
    main()
