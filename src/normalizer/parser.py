import re
from datetime import datetime
from src.models import UniEvent

class LogParser:
    def __init__(self):
        # Basic patterns for demo
        self.patterns = [
            # SSH Failed Password
            (r"Failed password for (invalid user )?(\w+) from (\d+\.\d+\.\d+\.\d+)", "SSH_FAILURE"),
            # SSH Accepted Password
            (r"Accepted password for (\w+) from (\d+\.\d+\.\d+\.\d+)", "SSH_SUCCESS"),
            # Generic Web Log (Apache/Nginx style)
            (r"(\d+\.\d+\.\d+\.\d+) - - \[.*\] \"(\w+) (.*?) HTTP.*\" (\d+) .*", "WEB_ACCESS")
        ]

    def normalize(self, raw_log: str) -> UniEvent:
        """
        Convert raw log line into UniEvent
        """
        for pattern, event_type in self.patterns:
            match = re.search(pattern, raw_log)
            if match:
                return self._create_event(event_type, match, raw_log)
        
        # Fallback for unknown logs associated with current source
        return UniEvent(
            timestamp=datetime.utcnow(),
            event_type="UNKNOWN",
            raw_content=raw_log,
            metadata={}
        )

    def _create_event(self, event_type: str, match: re.Match, raw_content: str) -> UniEvent:
        metadata = {}
        source_ip = None
        user = None

        if event_type == "SSH_FAILURE":
            # Group 2 is user, Group 3 is IP. Group 1 is "invalid user " optionally
            user = match.group(2)
            source_ip = match.group(3)
        
        elif event_type == "SSH_SUCCESS":
            user = match.group(1)
            source_ip = match.group(2)

        elif event_type == "WEB_ACCESS":
            source_ip = match.group(1)
            method = match.group(2)
            url = match.group(3)
            status = match.group(4)
            metadata = {"method": method, "url": url, "status": status}

        return UniEvent(
            timestamp=datetime.utcnow(),
            event_type=event_type,
            source_ip=source_ip,
            user=user,
            raw_content=raw_content,
            metadata=metadata
        )
