"""
SILENTVOICE - Startup Runner
Helper script to start the local application server with port detection.
"""

import sys
import socket
import webbrowser
import threading
import time

def is_port_in_use(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('127.0.0.1', port)) == 0

def find_available_port(start_port: int = 5000, max_attempts: int = 10) -> int:
    for offset in range(max_attempts):
        port = start_port + offset
        if not is_port_in_use(port):
            return port
    return start_port

def open_browser(url: str, delay: float = 1.0):
    time.sleep(delay)
    try:
        webbrowser.open(url)
    except Exception:
        pass

if __name__ == "__main__":
    from app import app, APP_INFO
    
    port = find_available_port(5000)
    url = f"http://127.0.0.1:{port}"
    
    print("=" * 60)
    print(f"  {APP_INFO['name']} - {APP_INFO['tagline']}")
    print(f"  Version: {APP_INFO['version']} (Phase {APP_INFO['phase']})")
    print("=" * 60)
    print(f"\n[+] Local Server URL: {url}")
    print("[+] Press Ctrl+C in terminal to stop server.\n")
    
    # Launch browser after a short delay
    threading.Thread(target=open_browser, args=(url,), daemon=True).start()
    
    app.run(host="127.0.0.1", port=port, debug=False)
