import time
import os
import logging
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from typing import Callable

class LogFileHandler(FileSystemEventHandler):
    def __init__(self, callback: Callable[[str, str], None]):
        self.callback = callback
        self.file_positions = {}

    def on_modified(self, event):
        if event.is_directory:
            return
        self._process(event.src_path)

    def on_created(self, event):
        if event.is_directory:
            return
        self.file_positions[event.src_path] = 0 # New file start at 0
        self._process(event.src_path)

    def _process(self, file_path):
        if not file_path.endswith(".log"):
            return
            
        try:
            # Simple tracking of file position to read only new lines
            current_pos = self.file_positions.get(file_path, 0)
            
            if not os.path.exists(file_path):
                return

            with open(file_path, 'r') as f:
                f.seek(0, 2) # Go to end
                size = f.tell()
                if size < current_pos:
                    current_pos = 0 # File truncated
                
                f.seek(current_pos)
                new_lines = f.readlines()
                self.file_positions[file_path] = f.tell()

            for line in new_lines:
                if line.strip():
                    try:
                        self.callback(file_path, line.strip())
                    except Exception as cb_e:
                        logging.error(f"Callback failed for {file_path}: {cb_e}")
                    
        except Exception as e:
            logging.error(f"Error reading {file_path}: {e}")

class LogIngestor:
    def __init__(self, log_dir: str, callback: Callable[[str, str], None]):
        self.log_dir = log_dir
        self.callback = callback
        self.observer = Observer()
        self.handler = LogFileHandler(callback)

    def start(self):
        logging.info(f"Starting ingestion on {self.log_dir}...")
        self.observer.schedule(self.handler, self.log_dir, recursive=False)
        self.observer.start()

    def stop(self):
        self.observer.stop()
        self.observer.join()
