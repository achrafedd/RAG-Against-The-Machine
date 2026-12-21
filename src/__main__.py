import ast

code = """
import os

MAX_USERS = 100

def login():
    return True

class User:
    def logout(self):
        return True
"""

tree = ast.parse(code)
