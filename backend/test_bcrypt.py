#!/usr/bin/env python3
"""
Simple test to check bcrypt functionality
"""

from passlib.context import CryptContext

# Create the same context as in the app
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Test various passwords
test_passwords = [
    "simple123",
    "password123",
    "short",
    "a" * 70,  # 70 chars
    "a" * 72,  # 72 chars - limit
    "a" * 73,  # 73 chars - over limit
]

for i, pwd in enumerate(test_passwords):
    print(f"Testing password {i+1}: '{pwd}' (length: {len(pwd)}, bytes: {len(pwd.encode('utf-8'))})")
    try:
        hashed = pwd_context.hash(pwd)
        print(f"  Success: {hashed[:50]}...")
    except Exception as e:
        print(f"  Error: {e}")
    print()

print("Test completed.")