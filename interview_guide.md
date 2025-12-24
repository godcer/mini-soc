# Interview Guide: Mini SOC Project

Use this guide to explain the project during technical interviews.

## 1. The "Elevator Pitch" (1 Minute)
"I built a custom Mini-SOC and SIEM platform to understand the internals of security monitoring tools. It's a full-stack application that ingests raw server logs in real-time, normalizes them into a structured format, and passes them through a custom detection engine.

I implemented stateful correlation rules—like detecting brute-force attacks by tracking failure rates over a sliding time window—and built a React dashboard for analysts to triage and resolve alerts. It demonstrates my ability to work with event-driven architectures, data normalization, and full-stack Python/React development."

## 2. Key Technical Challenges & Solutions

### Challenge: Real-time Ingestion
*   **Problem**: Reading files efficiently as they grow without blocking the application.
*   **Solution**: I used `watchdog` to listen for file system events and implemented a generator-based reader that tracks file pointers (offsets) to only read new lines.

### Challenge: Stateful Detection
*   **Problem**: Detecting a brute force attack requires remembering the past (N failures in T seconds), not just looking at one log line.
*   **Solution**: I built a `DetectionEngine` class using `collections.deque` to maintain a sliding window of timestamps per IP address. This allows O(1) removal of old events and efficient threshold checking.

### Challenge: False Positives vs. Performance
*   **Design Choice**: I prioritized speed by using in-memory structures for the "Live" detection window but persisted alerts to SQLite for long-term storage and auditability.

## 3. Architecture Deep Dive

*   **Ingestor**: Decoupled from logic. Just reads bytes and emits strings.
*   **Normalizer**: The "Translation" layer. Uses Regex to convert unstructured text (Syslog/Auth) into a strongly-typed `UniEvent` object (Pydantic model).
*   **Detector**: The "Brain". Holds the rules. Stateless rules (Regex for Web Attacks) and Stateful rules (Frequency analysis).
*   **API/Storage**: FastAPI serves the data to the frontend. Database schema is optimized for write-heavy (logs) and read-heavy (dashboard) operations.

## 4. Security Considerations
*   **Input Validation**: Strict Pydantic models ensure internal data integrity.
*   **Sanitization**: Passwords are masked/scrubbed during the normalization phase to prevent leaking credentials in the SIEM logs.
*   **Passive Only**: The system never touches the attacker, avoiding legal/ethical risks.
