#!/usr/bin/env python3
"""
Simple HTTPS server for testing Facebook Login locally.
This creates a self-signed certificate and serves the HTML file over HTTPS.
"""

import http.server
import socketserver
import ssl
import os
import subprocess
import sys
from pathlib import Path

def create_self_signed_cert():
    """Create a self-signed certificate for local HTTPS testing."""
    cert_file = "localhost.pem"
    key_file = "localhost-key.pem"
    
    if not (os.path.exists(cert_file) and os.path.exists(key_file)):
        print("Creating self-signed certificate...")
        try:
            # Use mkcert if available (better for local development)
            result = subprocess.run(['mkcert', 'localhost'], capture_output=True, text=True)
            if result.returncode == 0:
                print("✓ Certificate created with mkcert")
                return
        except FileNotFoundError:
            pass
        
        # Fallback to openssl
        try:
            cmd = [
                'openssl', 'req', '-x509', '-newkey', 'rsa:4096',
                '-keyout', key_file, '-out', cert_file,
                '-days', '365', '-nodes',
                '-subj', '/C=US/ST=State/L=City/O=Organization/CN=localhost'
            ]
            subprocess.run(cmd, check=True)
            print("✓ Certificate created with OpenSSL")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("❌ Could not create certificate. Please install mkcert or OpenSSL.")
            print("   mkcert: https://github.com/FiloSottile/mkcert")
            print("   OpenSSL: Usually pre-installed on macOS/Linux")
            sys.exit(1)
    else:
        print("✓ Certificate already exists")

def start_https_server():
    """Start HTTPS server on localhost:8443"""
    port = 8443
    
    # Change to the directory containing this script
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    # Create certificate if needed
    create_self_signed_cert()
    
    # Create HTTPS server
    handler = http.server.SimpleHTTPRequestHandler
    
    with socketserver.TCPServer(("", port), handler) as httpd:
        # Wrap socket with SSL
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain('localhost.pem', 'localhost-key.pem')
        
        httpd.socket = context.wrap_socket(httpd.socket, server_side=True)
        
        print(f"🚀 HTTPS server running at https://localhost:{port}")
        print(f"📁 Serving files from: {os.getcwd()}")
        print(f"🌐 Open https://localhost:{port}/facebook_login_test.html in your browser")
        print("⚠️  Accept the self-signed certificate warning in your browser")
        print("🛑 Press Ctrl+C to stop the server")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 Server stopped")

if __name__ == "__main__":
    start_https_server() 