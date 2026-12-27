# Copyright 2026 Takayoshi Matsuyama
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import os
from pathlib import Path
import threading

from PySide6.QtCore import Signal

from txtscn.interfaces import ITextScanningService, IFileScanner, ILineScanner


class TextScanningService(ITextScanningService):
    """Implementation of the text scanning service."""

    def __init__(self):
        """Initializes the text scanning service."""
        self._file_scanner = None
        self._line_scanners = dict()
        self._mode_provider = None

        # Use threading.Event to manage cancellation between threads.
        # This allows the scanning operation to be canceled gracefully from another thread.
        self._cancel_threading_event = threading.Event()

    def register_mode_provider(self, provider) -> None:
        """Registers a mode provider.

        Args:
            provider (IModeProvider): The mode provider to be registered.
        Returns:
            None
        """
        self._mode_provider = provider

    def register_file_scanner(self, scanner: IFileScanner) -> None:
        """Registers a file scanner.

        Args:
            scanner (IFileScanner): The file scanner to be registered.
        Returns:
            None
        """
        self._file_scanner = scanner

    def register_line_scanner(self, file_type: str, scanner: ILineScanner) -> None:
        """Registers a line scanner for the given file type.

        Args:
            file_type (str): The type of the file for which the line scanner is registered.
            scanner (ILineScanner): The line scanner to be registered.
        Returns:
            None
        """
        self._line_scanners[file_type] = scanner

    def scan_files(
        self,
        root_path: str,
        pattern: str,
        ignore_case: bool,
        new_file_signal: Signal,
        line_scanned_signal: Signal,
        message_signal: Signal,
        progress_signal: Signal,
    ) -> None:
        """Scans all files under the given root path recursively.

        Args:
            root_path (str): The root path under which files are to be scanned.
            pattern (str): The pattern to search for in the files.
            ignore_case (bool): Whether to ignore case when searching.
            new_file_signal (Signal[str, str]): Indicates a new file scan (file name, path).
            line_scanned_signal (Signal[int, str]): Indicates a line has been scanned (line number, report).
            message_signal (Signal[str]): The signal to emit messages during scanning.
            progress_signal (Signal[int]): The signal to emit progress updates during scanning.
        Returns:
            None
        """
        message_signal.emit(f"Scanning files under: {root_path}")

        # Clear the cancellation event before starting a new scanning operation
        self._cancel_threading_event.clear()

        # Check if a mode provider is registered
        if self._mode_provider is None:
            raise ValueError("No mode provider registered.")

        # Get the analysis mode from the registered mode provider
        mode = self._mode_provider.get_mode()

        # Check if a file scanner is registered
        if self._file_scanner is None:
            raise ValueError("No file scanner registered.")

        # Check if the directory exists
        if not Path(root_path).exists():
            raise ValueError(f"Directory does not exist: {root_path}")
        if not Path(root_path).is_dir():
            raise ValueError(f"Path is not a directory: {root_path}")
        if not os.access(root_path, os.R_OK):
            raise ValueError(f"Directory is not readable: {root_path}")

        # Count total file number for progress tracking
        # Cancel scanning if the cancel event is set during counting
        total_file_num = 0
        for dir_path, _, filenames in os.walk(root_path):
            if self._cancel_threading_event.is_set():
                message_signal.emit("Scanning operation canceled during file counting.")
                return
            total_file_num += len(filenames)

        # Enumerate and scan files using the registered file scanner
        scanned_file_num = 0
        for dir_path, _, filenames in os.walk(root_path):
            for filename in filenames:
                try:
                    # Check if cancellation has been requested
                    if self._cancel_threading_event.is_set():
                        message_signal.emit("Scanning operation canceled.")
                        return

                    # The full file path (path and name)
                    file_path_name = str(Path(dir_path) / filename)
                    # Filter the file
                    is_target, file_type = self._file_scanner.filter_file(
                        file_path_name, mode
                    )

                    # Retrieve the line scanner for the file type, if available
                    line_scanner = self._line_scanners.get(file_type)
                    if not is_target:
                        message_signal.emit(f"File is not a target: {file_path_name}")
                        continue
                    if line_scanner is None:
                        message_signal.emit(
                            f"No line scanner registered for file type: {file_type}"
                        )
                        continue

                    # Scan lines
                    with open(file_path_name, "r", encoding="utf-8") as f:
                        # Notify UI with the file and path
                        new_file_signal.emit(filename, dir_path)
                        for line_index, line in enumerate(f):  # Zero based line index

                            # Check if cancellation has been requested during line scanning
                            if self._cancel_threading_event.is_set():
                                message_signal.emit(
                                    f"Scanning operation canceled"
                                    f" during line scanning of file: {file_path_name}"
                                )
                                return

                            report, matched_patterns = line_scanner.scan_line(
                                line,
                                pattern=pattern,
                                mode=mode,
                                ignore_case=ignore_case,
                            )
                            # Send report to UI.
                            if report:
                                line_scanned_signal.emit(
                                    line_index, report, matched_patterns
                                )

                finally:
                    # Report progress (Always executed even if continued or exception occurred)
                    if not self._cancel_threading_event.is_set():
                        scanned_file_num += 1

                        print(f"Progress: {scanned_file_num}/{total_file_num}")
                        message_signal.emit(
                            f"Progress: {scanned_file_num}/{total_file_num}"
                        )
                        progress_signal.emit(
                            int(scanned_file_num / total_file_num * 100)
                        )

    def cancel_scanning(self) -> None:
        """Cancels the ongoing scanning operation.

        Returns:
            None
        """
        self._cancel_threading_event.set()
