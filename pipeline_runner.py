import subprocess
import time
import webbrowser
import os

def run_script(script_name, args=None, delay=2):
    """Helper function to run a script and wait."""
    try:
        cmd = ['python', script_name]
        if args:
            cmd += args
        print(f"\n▶ Running: {' '.join(cmd)}")
        subprocess.run(cmd, check=True)
        time.sleep(delay)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error while running {script_name}: {e}")

def main():
    print("🚀 Starting Email Classification Pipeline...\n")

    # Step 1: Fetch emails using run.py
    run_script('run.py')

    # Step 2: Preprocess using emails_preprocessed.py
    run_script('emails_preprocessed.py')

    # Step 3: Predict categories using script.py
    run_script('script.py', args=['predict'])

    # Step 4: Launch frontend server
    print("\n🟢 Launching local server at http://localhost:8000 ...")
    webbrowser.open("http://localhost:8000")

    try:
        subprocess.run(['python', '-m', 'http.server', '8000'])
    except KeyboardInterrupt:
        print("\n⛔ Server stopped manually.")

if __name__ == "__main__":
    main()
