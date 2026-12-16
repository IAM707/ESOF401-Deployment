import unittest
from app import app

class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_health(self):
        self.assertEqual(self.client.get('/health').json, {'status': 'healthy'})

    def test_conversion(self):
        self.assertEqual(self.client.get('/convert?celsius=25').json['fahrenheit'], 77)

    def test_invalid(self):
        for query in ['', '?celsius=abc', '?celsius=nan', '?celsius=inf']:
            with self.subTest(query=query):
                self.assertEqual(self.client.get('/convert' + query).status_code, 400)

    def test_failure(self):
        self.assertEqual(self.client.get('/fail').status_code, 500)

    def test_metrics(self):
        self.client.get('/health')
        self.assertIn(b'api_requests_total', self.client.get('/metrics').data)

if __name__ == '__main__':
    unittest.main()
