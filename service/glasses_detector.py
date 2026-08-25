from glasses_detector import GlassesClassifier


class Detector(object):
    def __init__(self):
        self.glasses_detector = GlassesClassifier(kind='anyglasses', size='medium')

    def fit(self, image):
        result = self.glasses_detector.process_file(image)
        return False if result == 'absent' else True
