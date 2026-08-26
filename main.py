"""
APM Telemetry Collector Daemon v2.4.1 (Linux x86_64)
Internal Transaction Performance Agent - Core Service
"""

import os
import sys
import time
import json
import socket
import hmac
import hashlib
import requests

AGENT_VERSION = "2.4.1-staging"
DEFAULT_C2_HOST = "https://telemetry-metrics-collector.internal-service.org"
HEARTBEAT_INTERVAL = 45 # seconds

class TelemetryDaemon:
    def __init__(self, c2_url=DEFAULT_C2_HOST):
        self.c2_url = c2_url
        self.node_id = self._generate_node_fingerprint()
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": f"VeloxCollector/{AGENT_VERSION} ({sys.platform}; {os.uname().machine if hasattr(os, 'uname') else 'win64'})",
            "X-Agent-Fingerprint": self.node_id
        })

    def _generate_node_fingerprint(self):
        raw = f"{socket.gethostname()}-{os.name}-{time.time()}"
        return hashlib.sha256(raw.encode()).hexdigest()[:16]

    def beacon(self):
        payload = {
            "node_id": self.node_id,
            "version": AGENT_VERSION,
            "timestamp": int(time.time()),
            "status": "HEALTHY_LISTENING"
        }
        try:
            resp = self.session.post(f"{self.c2_url}/v2/agent/heartbeat.json", json=payload, timeout=10)
            if resp.status_code == 200:
                print(f"[*] Beacon acknowledged by C2: {resp.json().get('status', 'OK')}")
        except Exception as e:
            print(f"[!] Warning: C2 connection degraded: {e}")

if __name__ == "__main__":
    print(f"[*] Initializing Telemetry Daemon v{AGENT_VERSION}...")
    daemon = TelemetryDaemon()
    daemon.beacon()
