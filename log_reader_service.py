# This file will get used to start log_reader as windows service, 
# Some usefull commands for the same are 
# python log_reader_service.py install --startup=auto
# python log_reader_service.py start
# python log_reader_service.py stop
# python log_reader_service.py remove

import win32serviceutil
import win32service
import win32event
import servicemanager
import logging
import sys
import os
import time

class LogReaderService(win32serviceutil.ServiceFramework):
    _svc_name_ = "LogReaderService"
    _svc_display_name_ = "Log Reader Service"
    _svc_description_ = "Reads logs from Redis streams and writes to the database."

    def __init__(self, args):
        win32serviceutil.ServiceFramework.__init__(self, args)
        self.hWaitStop = win32event.CreateEvent(None, 0, 0, None)
        self.running = True

    def SvcStop(self):
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        self.running = False
        win32event.SetEvent(self.hWaitStop)

    def SvcDoRun(self):
        servicemanager.LogMsg(
            servicemanager.EVENTLOG_INFORMATION_TYPE,
            servicemanager.PYS_SERVICE_STARTED,
            (self._svc_name_, "")
        )
        self.main()

    def main(self):
        # Import your log_reader main function here
        from logging_utils.log_reader import main
        while self.running:
            try:
                main()
            except Exception as e:
                # Log the exception and restart after a delay
                servicemanager.LogErrorMsg(str(e))
                time.sleep(10)

if __name__ == '__main__':
    win32serviceutil.HandleCommandLine(LogReaderService)