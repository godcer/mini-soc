from datetime import datetime, timedelta
from typing import List, Dict, Optional
from collections import defaultdict, deque
import yaml
import os
import hashlib
from src.models import UniEvent, Alert, Severity, AlertStatus

class DetectionEngine:
    def __init__(self):
        # State tracking: IP -> List of (timestamp, event_type)
        self.failed_logins: Dict[str, deque] = defaultdict(deque)
        
        # Cooldown tracking: RuleID_Entity -> Timestamp
        self.cooldowns: Dict[str, datetime] = {}
        
        # Deduplication tracking: Token -> Count
        self.recent_alerts: Dict[str, int] = defaultdict(int)

        self._load_config()

        # Rule Base Metadata (Informational)
        self.rules = {
            "AUTH_01": {"name": "SSH Brute Force", "category": "Credential Access"},
            "AUTH_02": {"name": "Suspicious Success", "category": "Privilege Escalation"},
            "WEB_01": {"name": "Web Attack Signature", "category": "Initial Access"},
        }

    def _load_config(self):
        config_path = "config.yaml"
        if os.path.exists(config_path):
            with open(config_path, "r") as f:
                self.config = yaml.safe_load(f)
        else:
            # Defaults
            self.config = {
                "detection": {
                    "brute_force": {"threshold": 5, "window_seconds": 60, "cooldown_seconds": 300},
                    "web_recon": {"cooldown_seconds": 60}
                }
            }
        
        # Mapped aliases
        bf_conf = self.config.get("detection", {}).get("brute_force", {})
        self.BRUTE_FORCE_THRESHOLD = bf_conf.get("threshold", 5)
        self.BRUTE_FORCE_WINDOW = bf_conf.get("window_seconds", 60)
        self.BF_COOLDOWN = bf_conf.get("cooldown_seconds", 300)
        self.WEB_COOLDOWN = self.config.get("detection", {}).get("web_recon", {}).get("cooldown_seconds", 60)

    def process_event(self, event: UniEvent) -> Optional[Alert]:
        
        # 1. Check Web Reconnaissance
        if event.event_type == "WEB_ACCESS":
            alert = self._check_web_recon(event)
            if alert: return self._finalize_alert(alert)
        
        # 2. Check Brute Force
        if event.event_type == "SSH_FAILURE" and event.source_ip:
            alert = self._check_brute_force(event)
            if alert: return self._finalize_alert(alert)
                
        # 3. Check Suspicious Success
        if event.event_type == "SSH_SUCCESS" and event.source_ip:
            if len(self.failed_logins.get(event.source_ip, [])) > 2:
                alert = Alert(
                    rule_id="AUTH_02",
                    rule_name="Suspicious Success",
                    severity=Severity.CRITICAL,
                    description=f"Successful login for {event.user} from {event.source_ip} after failures.",
                    source_ip=event.source_ip,
                    related_events=[event.id],
                    confidence_score=90
                )
                return self._finalize_alert(alert)

        return None

    def _finalize_alert(self, alert: Alert) -> Optional[Alert]:
        """Applies Deduplication, Cooldown, and Metadata Enrichment"""
        
        # 1. Generate Dedup Token
        # Token = RuleID + SourceIP (Simple dedup per attacker per rule)
        dedup_str = f"{alert.rule_id}|{alert.source_ip}"
        alert.deduplication_token = hashlib.md5(dedup_str.encode()).hexdigest()
        
        # 2. Check Cooldown
        if self._check_cooldown(dedup_str):
            print(f"DEBUG: Suppressing alert {alert.rule_id} for {alert.source_ip} (Cooldown)")
            return None
            
        # 3. Add Metadata
        rule_meta = self.rules.get(alert.rule_id, {})
        alert.metadata.update({
            "category": rule_meta.get("category", "Unknown"),
            "original_threshold": self.BRUTE_FORCE_THRESHOLD
        })

        return alert

    def _check_cooldown(self, token: str) -> bool:
        """Returns True if should suppress"""
        last_time = self.cooldowns.get(token)
        now = datetime.utcnow()
        
        # Different cooldowns based on rule type embedded in token? 
        # For simplicity, map to generic or based on prefix
        cooldown_duration = 60 
        if "AUTH_01" in token: cooldown_duration = self.BF_COOLDOWN
        elif "WEB" in token: cooldown_duration = self.WEB_COOLDOWN
        
        if last_time:
            if (now - last_time).total_seconds() < cooldown_duration:
                return True # Suppress
        
        self.cooldowns[token] = now
        return False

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
                    related_events=[event.id],
                    confidence_score=85 # High confidence in signature match
                )
        return None

    def _check_brute_force(self, event: UniEvent) -> Optional[Alert]:
        source_ip = event.source_ip
        now = event.timestamp
        queue = self.failed_logins[source_ip]
        
        queue.append(now)
        
        # Prune
        while queue and (now - queue[0]).total_seconds() > self.BRUTE_FORCE_WINDOW:
            queue.popleft()
            
        if len(queue) >= self.BRUTE_FORCE_THRESHOLD:
            # Dynamic Confidence
            # More attempts = Higher confidence
            count = len(queue)
            conf = min(60 + (count * 2), 100)
            
            # Reset partly to allow new alerts after cooldown, or rely on cooldown logic?
            # If we rely on cooldown, we strictly don't need to clear queue, 
            # but clearing queue defines "batches" of attacks.
            queue.clear() 
            
            return Alert(
                rule_id="AUTH_01",
                rule_name="SSH Brute Force",
                severity=Severity.HIGH,
                description=f"Detected {self.BRUTE_FORCE_THRESHOLD}+ failed login attempts from {source_ip} in {self.BRUTE_FORCE_WINDOW}s.",
                source_ip=source_ip,
                related_events=[event.id], # In real DB, would link multiple
                confidence_score=conf
            )
        return None
