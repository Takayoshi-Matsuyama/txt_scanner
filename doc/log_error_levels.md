# Log and Error Levels

The log and error levels are defined as follows.
They conform to the Python `logging` module's standard level definitions
(`NOTSET` = 0 is omitted because it is only used for configuration).

| Level | Value | Description | Handled at | Behavior | App Continuation |
| --- | :---: | --- | --- | --- | --- |
| CRITICAL | 50 | A serious error indicating that the application can no longer continue running. | Application entry point |  Log / Notification | Cannot continue (abort or restart required). |
| ERROR | 40 | Failed to perform a specific operation due to an error. | Function entry point | Log / Notification | Continues running. |
| WARNING | 30 | An unexpected situation or potential issue occurred; attention may be needed. | Where the warning occurs | Log / Notification | Continues running. |
| INFO | 20 | General runtime information confirming normal operation for users. | Where the information is generated | Log / Notification | Continues running. |
| DEBUG | 10 | Detailed diagnostic information for developers (troubleshooting). | Where the information is generated | Log | Continues running. |


# Note

## Main

* main.py - entry_point - Unhandled exception - CRITICAL
* main.py - main() - FileNotFoundError (setting file missing) - ERROR
* main_window.py - init() - No error
* main_window.py - on_select_directory_button_clicked() - No error

