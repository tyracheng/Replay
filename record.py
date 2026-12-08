from __future__ import annotations

import logging
import time
import sys
import os

import shutil
from datetime import datetime
from pathlib import Path

from watchdog import events
from watchdog.observers import Observer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MyEventHandler(events.FileSystemEventHandler):

    def on_moved(self, event: events.DirMovedEvent | events.FileMovedEvent) -> None:
        if event.is_directory:
            return
        if not event.dest_path.endswith(".kicad_pcb"):
            return
        if os.path.dirname(event.dest_path) != os.path.abspath(path): 
            # ignores board files inside subfolders. 
            # dirname gives the folder part of a path, 
            # abspath cleans up your watched folder
            return
        print("saved: ", event.dest_path)

        # print("test test test")
        logger.info("Moved: %s", event)

        # snapshots
        snapshot_dir = Path(path)/"snapshots"
        snapshot_dir.mkdir(exist_ok=True)

        now = datetime.now()
        formatted = now.strftime("%Y-%m-%d_%H-%M-%S")

        board_name = Path(event.dest_path).stem
        new_name = f"{board_name}_{formatted}.kicad_pcb"
        print(new_name)

        destination = snapshot_dir / new_name
        shutil.copy2(event.dest_path, destination)





path = sys.argv[1]

event_handler = MyEventHandler()
observer = Observer()
observer.schedule(event_handler, path, recursive=True)
observer.start()
try:
    while True:
        time.sleep(1)
finally:
    observer.stop()
    observer.join()