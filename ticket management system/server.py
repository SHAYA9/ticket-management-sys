import http.server
import json
import socketserver
import os
from urllib.parse import parse_qs
import time
import datetime

# Data storage file
DATA_FILE = 'tickets.json'

def load_tickets():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r') as f:
                return json.load(f)
        except:
            return []
    return []

def save_tickets(tickets):
    with open(DATA_FILE, 'w') as f:
        json.dump(tickets, f, indent=2)

class TicketHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        # Custom log to show client IP and timestamp
        client_ip = self.client_address[0]
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"[{timestamp}] Client {client_ip} - {format % args}")
    
    def get_client_ip(self):
        """Get client IP address"""
        if 'X-Forwarded-For' in self.headers:
            return self.headers['X-Forwarded-For'].split(',')[0].strip()
        return self.client_address[0]
    
    def do_GET(self):
        client_ip = self.get_client_ip()
        print(f"📱 User connected from: {client_ip}")
        
        if self.path == '/api/tickets':
            # Add CORS headers
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type')
            self.end_headers()
            
            tickets = load_tickets()
            self.wfile.write(json.dumps(tickets).encode())
            
        elif self.path == '/':
            # Serve index.html by default
            self.path = '/index.html'
            super().do_GET()
        else:
            super().do_GET()
    
    def do_POST(self):
        client_ip = self.get_client_ip()
        
        if self.path == '/api/tickets':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            ticket_data = json.loads(post_data.decode())
            
            # Add ID, timestamp, and client IP
            ticket_data['id'] = 'T' + str(int(time.time() * 1000))[-6:]
            ticket_data['createdAt'] = time.strftime('%Y-%m-%d %H:%M:%S')
            ticket_data['clientIP'] = client_ip  # Store the client's IP
            
            tickets = load_tickets()
            tickets.append(ticket_data)
            save_tickets(tickets)
            
            print(f"🎫 New ticket created by {ticket_data.get('name', 'Unknown')} from IP: {client_ip}")
            print(f"   Ticket ID: {ticket_data['id']}, Issue: {ticket_data.get('issueType', 'Unknown')}")
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'status': 'success', 'id': ticket_data['id']}).encode())
            
        else:
            super().do_GET()
    
    def do_PUT(self):
        client_ip = self.get_client_ip()
        
        if self.path.startswith('/api/tickets/'):
            ticket_id = self.path.split('/')[-1]
            content_length = int(self.headers['Content-Length'])
            put_data = self.rfile.read(content_length)
            update_data = json.loads(put_data.decode())
            
            tickets = load_tickets()
            for ticket in tickets:
                if ticket['id'] == ticket_id:
                    ticket.update(update_data)
                    print(f"✏️ Ticket {ticket_id} updated by {client_ip}")
                    break
            
            save_tickets(tickets)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'status': 'success'}).encode())
            
        else:
            super().do_GET()
    
    def do_DELETE(self):
        client_ip = self.get_client_ip()
        
        if self.path.startswith('/api/tickets/'):
            ticket_id = self.path.split('/')[-1]
            
            tickets = load_tickets()
            deleted_ticket = None
            for ticket in tickets:
                if ticket['id'] == ticket_id:
                    deleted_ticket = ticket
                    break
            
            tickets = [t for t in tickets if t['id'] != ticket_id]
            save_tickets(tickets)
            
            if deleted_ticket:
                print(f"🗑️ Ticket {ticket_id} deleted by {client_ip}")
                print(f"   Was created by: {deleted_ticket.get('name', 'Unknown')} from {deleted_ticket.get('clientIP', 'Unknown IP')}")
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'status': 'success'}).encode())
            
        else:
            super().do_GET()
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

PORT = 8000
print(f"🚀 Starting Infinity Shipping Ticket System...")
print(f"📧 Server running at: http://localhost:{PORT}")
print(f"🌐 Access from other devices: http://[YOUR_IP]:{PORT}")
print(f"💾 Data file: {DATA_FILE}")
print(f"📊 Client IP tracking: ENABLED")
print("=" * 50)
print("Client Connection Log:")
print("=" * 50)

with socketserver.TCPServer(("", PORT), TicketHandler) as httpd:
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Server stopped")