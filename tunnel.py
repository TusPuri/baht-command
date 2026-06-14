#!/usr/bin/env python3
"""Start localtunnel and write the public URL to a file."""
import subprocess
import re
import sys
import time

SUBDOMAIN = "mybaht123"
URL_FILE = "/home/hermes/webapps/expense-tracker/.tunnel_url"

def main():
    proc = subprocess.Popen(
        ["npx", "--yes", "localtunnel", "--port", "8080", "--subdomain", SUBDOMAIN],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )
    
    url = None
    deadline = time.time() + 30
    while time.time() < deadline and url is None:
        line = proc.stdout.readline()
        if not line:
            time.sleep(0.5)
            continue
        print(line, end='', flush=True)
        m = re.search(r'https://[a-z0-9-]+\.loca\.lt', line)
        if m:
            url = m.group(0)
            with open(URL_FILE, 'w') as f:
                f.write(url + '\n')
            print(f"\nTUNNEL_URL={url}", flush=True)
    
    if url is None:
        print("ERROR: Could not get tunnel URL within 30s", flush=True)
        proc.terminate()
        sys.exit(1)
    
    try:
        while True:
            line = proc.stdout.readline()
            if not line:
                break
            print(line, end='', flush=True)
    except KeyboardInterrupt:
        pass
    finally:
        proc.terminate()
        proc.wait()

if __name__ == '__main__':
    main()
