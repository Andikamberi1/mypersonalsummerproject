"""Local login/profile system — username-based save slots."""
import os, json

PROFILES_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "profiles")
os.makedirs(PROFILES_DIR, exist_ok=True)
INDEX_PATH = os.path.join(PROFILES_DIR, "index.json")

def load_index():
    if os.path.exists(INDEX_PATH):
        with open(INDEX_PATH) as f:
            return json.load(f)
    return {"last_user": "", "users": []}

def save_index(idx):
    with open(INDEX_PATH, "w") as f:
        json.dump(idx, f, indent=2)

def get_profiles():
    idx = load_index()
    return idx["users"]

def create_profile(username, password=""):
    idx = load_index()
    username = username.strip()
    if not username or len(username) > 20:
        return None
    if username.lower() in [u.lower() for u in idx["users"]]:
        return None  # already exists
    idx["users"].append(username)
    idx["last_user"] = username
    save_index(idx)
    return username

def login(username):
    idx = load_index()
    username = username.strip()
    if username.lower() in [u.lower() for u in idx["users"]]:
        idx["last_user"] = username
        save_index(idx)
        return True
    return False

def get_save_path(username):
    return os.path.join(PROFILES_DIR, f"{username}.json")

def get_last_user():
    idx = load_index()
    return idx.get("last_user", "")

def delete_profile(username):
    idx = load_index()
    idx["users"] = [u for u in idx["users"] if u.lower() != username.lower()]
    if idx["last_user"].lower() == username.lower():
        idx["last_user"] = idx["users"][0] if idx["users"] else ""
    save_index(idx)
    sp = get_save_path(username)
    if os.path.exists(sp):
        os.remove(sp)
