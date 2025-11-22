import glob
import os

print("Starting file search...")

# List all .txt files in the current directory
files = glob.glob("*.txt")

print(f"File search complete. Found {len(files)} .txt files.")

for f in files:
    print(f"Found: {f}")