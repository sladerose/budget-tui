import subprocess

def run_git_status():
    try:
        result = subprocess.run(['git', 'status'], capture_output=True, text=True, check=True)
        print("STDOUT:")
        print(result.stdout)
        print("STDERR:")
        print(result.stderr)
    except subprocess.CalledProcessError as e:
        print(f"Error running git status: {e}")
        print("STDOUT:")
        print(e.stdout)
        print("STDERR:")
        print(e.stderr)
    except Exception as e:
        print(f"Unexpected error: {e}")

if __name__ == "__main__":
    run_git_status()
