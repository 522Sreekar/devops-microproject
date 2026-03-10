import os
import sys
import hashlib
import shutil
import time

# --------- Configuration ---------
remote_dir = '.remote_sgit_repo'  # Simulated remote repository

users = {
    'user1': 'pass1',
    'user2': 'pass2',
    'user3': 'pass3',
    'admin': 'admin123'
}

# --------- Global User Context ---------
current_user = None


# --------- Helper Functions ---------
def get_user():
    global current_user

    if current_user is None:
        username = input("Enter your username : ").strip().lower()

        if username not in users:
            print("❌ Unauthorized user.")
            sys.exit(1)

        password = input(f"Enter password for {username}: ").strip()

        if password != users[username]:
            print("❌ Incorrect password.")
            sys.exit(1)

        current_user = username

    return current_user


def hash_file(file_path):
    """Create SHA1 hash of file contents."""
    hash_sha = hashlib.sha1()

    with open(file_path, 'rb') as f:
        chunk = f.read(128)

        while chunk:
            hash_sha.update(chunk)
            chunk = f.read(128)

    return hash_sha.hexdigest()


# --------- Core Git-Like Functions ---------

def init():
    os.makedirs('.sgit/refs/heads', exist_ok=True)
    os.makedirs('.sgit/objects', exist_ok=True)

    with open('.sgit/HEAD', 'w') as f:
        f.write('refs/heads/master\n')

    with open('.sgit/index', 'w') as f:
        f.write('')

    print("✅ Initialized Simple Git repository.")


def add(file_path):

    if not os.path.exists(file_path):
        print("❌ File not found.")
        return

    file_hash = hash_file(file_path)

    object_path = os.path.join('.sgit/objects', file_hash)

    shutil.copyfile(file_path, object_path)

    with open('.sgit/index', 'a') as f:
        f.write(f"{file_hash} {file_path}\n")

    print(f"📦 Added {file_path}.")


def commit(message):

    username = get_user()

    if not os.path.exists('.sgit/index'):
        print("❌ No files staged.")
        return

    commit_id = hashlib.sha1((message + str(time.time())).encode()).hexdigest()

    commit_time = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime())

    with open('.sgit/refs/heads/master', 'a') as f:
        f.write(f"commit {commit_id}\n")
        f.write(f"Author: {username}\n")
        f.write(f"Date: {commit_time}\n")
        f.write(f"Message: {message}\n\n")

    print("📝 Commit created.")


def status():

    if not os.path.exists('.sgit/index'):
        print("❌ No staging index.")
        return

    print("🗂 Staged files:")

    with open('.sgit/index', 'r') as f:
        for line in f:
            print(" -", line.strip())


def log():

    commit_file = '.sgit/refs/heads/master'

    if not os.path.exists(commit_file):
        print("❌ No commit history.")
        return

    print("📜 Commit History:")

    with open(commit_file, 'r') as f:
        print(f.read())


def push():

    username = get_user()

    if username != 'admin':
        print("❌ Only admin can push.")
        return

    if not os.path.exists(remote_dir):
        os.makedirs(remote_dir)

    # Sync .sgit files
    for root, dirs, files in os.walk('.sgit'):
        for file in files:

            src_path = os.path.join(root, file)
            rel_path = os.path.relpath(src_path, '.')
            dest_path = os.path.join(remote_dir, rel_path)

            os.makedirs(os.path.dirname(dest_path), exist_ok=True)
            shutil.copy2(src_path, dest_path)

    # Sync working directory files
    with open('.sgit/index', 'r') as f:
        for line in f:

            _, file_path = line.strip().split(' ', 1)

            if os.path.exists(file_path):
                shutil.copy2(file_path, os.path.join(remote_dir, file_path))

    print("🚀 Pushed changes to remote.")


def pull():

    username = get_user()

    if not os.path.exists(remote_dir):
        print("❌ Remote repo not found.")
        return

    # Sync .sgit files
    for root, dirs, files in os.walk(os.path.join(remote_dir, '.sgit')):
        for file in files:

            src_path = os.path.join(root, file)
            rel_path = os.path.relpath(src_path, remote_dir)
            dest_path = os.path.join('.', rel_path)

            os.makedirs(os.path.dirname(dest_path), exist_ok=True)
            shutil.copy2(src_path, dest_path)

    # Sync working directory files
    index_path = os.path.join(remote_dir, '.sgit/index')

    if os.path.exists(index_path):
        with open(index_path, 'r') as f:

            for line in f:
                _, file_path = line.strip().split(' ', 1)

                src = os.path.join(remote_dir, file_path)

                if os.path.exists(src):
                    shutil.copy2(src, file_path)

    print("⬇ Pulled changes from remote.")


# --------- CLI Entry Point ---------

if __name__ == "__main__":

    if len(sys.argv) < 2:
        print("❌ No command provided.")
        sys.exit(1)

    command = sys.argv[1]

    if command == 'init':
        init()

    elif command == 'add':

        if len(sys.argv) < 3:
            print("Usage: python simple_git.py add <filename>")
        else:
            add(sys.argv[2])

    elif command == 'commit':

        if len(sys.argv) < 3:
            print("Usage: python simple_git.py commit <message>")
        else:
            commit(sys.argv[2])

    elif command == 'status':
        status()

    elif command == 'log':
        log()

    elif command == 'push':
        push()

    elif command == 'pull':
        pull()

    else:
        print("❌ Unknown command.")