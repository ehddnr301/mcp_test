import os

# Base directory
BASE_DIR = os.getcwd()

# Contracts directory
CONTRACTS_DIR = os.getenv("CONTRACTS_DIR", os.path.join(BASE_DIR, "contracts"))

# Ensure contracts directory exists
os.makedirs(CONTRACTS_DIR, exist_ok=True)
