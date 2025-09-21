#!/usr/bin/env python3

import os
import shutil
import subprocess

# Constants
PACKAGE_NAME = "ISOCreator"
BUILD_DIR = os.path.abspath(PACKAGE_NAME)
BASENAME = "ISOCreator"

def get_next_deb_filename():
    i = 1
    while True:
        deb_name = f"{BASENAME}_{i}.deb"
        full_path = os.path.join(BUILD_DIR, deb_name)
        if not os.path.exists(full_path):
            return deb_name
        i += 1

def build_deb():
    print("Building .deb package...")
    result = subprocess.run(["dpkg-deb", "--build", PACKAGE_NAME], capture_output=True, text=True)
    if result.returncode != 0:
        print("Error building the .deb file:")
        print(result.stderr)
        exit(1)
    else:
        print("Temporary .deb package created.")

def rename_deb(target_name):
    src = PACKAGE_NAME + ".deb"
    dst = os.path.join(BUILD_DIR, target_name)
    if os.path.exists(src):
        shutil.move(src, dst)
        print(f"Moved and renamed to: {dst}")
    else:
        print("Error: Expected .deb not found after build.")

if __name__ == "__main__":
    deb_filename = get_next_deb_filename()
    build_deb()
    rename_deb(deb_filename)
