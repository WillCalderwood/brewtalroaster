import os

if __name__ == "__main__":
    # Change the working directory to the current path
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    exec(open('brewtalroaster/roaster.py').read())
