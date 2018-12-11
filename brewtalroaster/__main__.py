import os

# noinspection PyUnresolvedReferences
import brewtalroaster

if __name__ == "__main__":
    # subprocess.call('roaster.py', shell=True)
    # roster
    # # Change the working directory to the current path
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    exec(open('roaster.py').read())
