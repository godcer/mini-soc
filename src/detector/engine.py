from datetime import datetime, timedelta
from typing import List, Dict, Optional
from collections import defaultdict, deque
from src.models import UniEvent, Alert, Severity, AlertStatus

class DetectionEngine:
    def __init__(self):
        # State tracking: IP -> List of (timestamp, event_type)
        self.failed_logins: Dict[str, deque] = defaultdict(deque)
        
        # Configuration
        self.BRUTE_FORCE_THRESHOLD = 5
        self.BRUTE_FORCE_WINDOW = 60 # seconds

    def process_event(self, event: UniEvent) -> Optional[Alert]:
        alerts = []
        
        # 1. Check Web Reconnaissance (Stateless)
        if event.event_type == "WEB_ACCESS":
            alert = self._check_web_recon(event)
            if alert:
                return alert # Return immediately for simplicity, or collect list
        
        # 2. Check Brute Force (Stateful)
        if event.event_type == "SSH_FAILURE" and event.source_ip:
            alert = self._check_brute_force(event)
            if alert:
                return alert
                
        # 3. Check Suspicious Success (Stateful - simple version)
        if event.event_type == "SSH_SUCCESS" and event.source_ip:
            # If IP had recent failures, flag it.
            if len(self.failed_logins.get(event.source_ip, [])) > 2:
                return Alert(
                    rule_id="AUTH_02",
                    rule_name="Suspicious Success",
                    severity=Severity.CRITICAL,
                    description=f"Successful login for {event.user} from {event.source_ip} after multiple failures.",
                    source_ip=event.source_ip,
                    related_events=[event.id]
                )

        return None

    def _check_web_recon(self, event: UniEvent) -> Optional[Alert]:
        payloads = ["/etc/passwd", "<script>", "UNION SELECT", "eval(", "../.."]
        url = event.metadata.get("url", "")
        
        for p in payloads:
            if p in url:
                return Alert(
                    rule_id="WEB_01",
                    rule_name="Web Attack Signature",
                    severity=Severity.HIGH,
                    description=f"Detected potentially malicious URL pattern: '{p}'",
                    source_ip=event.source_ip,
                    related_events=[event.id]
                )
        return None

    def _check_brute_force(self, event: UniEvent) -> Optional[Alert]:
        source_ip = event.source_ip
        now = event.timestamp
        queue = self.failed_logins[source_ip]
        
        # Add current failure
        queue.append(now)
        
        # Prune old events
        while queue and (now - queue[0]).total_seconds() > self.BRUTE_FORCE_WINDOW:
            queue.popleft()
            
        # Check threshold
        if len(queue) >= self.BRUTE_FORCE_THRESHOLD:
            # Reset queue to avoid spamming alerts for the same burst? 
            # Or just keep alerting? Let's clear to avoid duplicate alerts for same 5 events.
            queue.clear() 
            
            return Alert(
                rule_id="AUTH_01",
                rule_name="SSH Brute Force",
                severity=Severity.HIGH,
                description=f"Detected {self.BRUTE_FORCE_THRESHOLD} failed login attempts from {source_ip} in {self.BRUTE_FORCE_WINDOW}s.",
                source_ip=source_ip,
                related_events=[event.id]
            )
        return None
