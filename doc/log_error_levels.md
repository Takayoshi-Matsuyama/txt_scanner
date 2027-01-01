# Log and Error Levels

The log and error levels are defined as follows.
They conform to the Python `logging` module's standard level definitions
(`NOTSET` = 0 is omitted because it is only used for configuration).

| Level | Value | Description | App Continuation |
| --- | :---: | --- | --- |
| CRITICAL | 50 | A serious error indicating that the application can no longer continue running. | Cannot continue (abort or restart required). |
| ERROR | 40 | Failed to perform a specific operation due to an error. | Continues running. |
| WARNING | 30 | An unexpected situation or potential issue occurred; attention may be needed. | Continues running. |
| INFO | 20 | General runtime information confirming normal operation for users. | Continues running. |
| DEBUG | 10 | Detailed diagnostic information for developers (troubleshooting). | Continues running. |


# Note

## Main

* main.py - entry_point - Unhandled exception - CRITICAL
* main.py - main() - FileNotFoundError (setting file missing) - ERROR
* main_window.py - init() - No error
* main_window.py - on_select_directory_button_clicked() - No error

