# locustfile.py
# Load test

from locust import HttpUser, task, between
import random
import string

def random_code():

    return """
def add(a,b):
    return a+b
"""

def random_tests():

    return """
from solution import add

def test_add():
    assert add(1,2) == 3
"""

class SubmissionUser(HttpUser):

    wait_time = between(0.1, 0.5)

    @task
    def submit_solution(self):

        payload = {
            "team_id": str(random.randint(1, 10000)),
            "language": "python",
            "code": random_code(),
            "tests": random_tests()
        }

        self.client.post(
            "/submit",
            json=payload
        )