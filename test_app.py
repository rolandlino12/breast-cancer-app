import unittest
from app import app, FEATURES

class AppTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
    def test_home(self):
        self.assertEqual(self.client.get('/').status_code, 200)
    def test_health(self):
        self.assertEqual(self.client.get('/health').json, {'status': 'ok'})
    def test_prediction(self):
        for score, expected in [(1, b'Benign'), (10, b'Malignant')]:
            response = self.client.post('/predict', data=dict.fromkeys(FEATURES, str(score)))
            self.assertEqual(response.status_code, 200)
            self.assertIn(expected, response.data)
    def test_invalid(self):
        for data in [{}, dict.fromkeys(FEATURES, '11'), dict.fromkeys(FEATURES, '2.5')]:
            self.assertEqual(self.client.post('/predict', data=data).status_code, 400)

if __name__ == '__main__':
    unittest.main()
