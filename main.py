import os
import shutil

# Automatically move kaggle.json from Downloads if needed
source = r"C:\Users\Semio\Downloads\kaggle.json"
target_dir = os.path.expanduser("~/.kaggle")
os.makedirs(target_dir, exist_ok=True)
shutil.copy(source, os.path.join(target_dir, "kaggle.json"))

# Set permissions (safe default for Windows)
os.chmod(os.path.join(target_dir, "kaggle.json"), 0o600)

print("✅ kaggle.json moved and permissions set.")

