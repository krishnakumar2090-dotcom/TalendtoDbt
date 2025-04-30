import logging
import os

def get_logger(name: str = __name__) -> logging.Logger:
    log = logging.getLogger(name)
    if not log.handlers:
        log.setLevel(logging.INFO)

        # console handler
        ch = logging.StreamHandler()
        ch.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
        log.addHandler(ch)

        # file handler
        os.makedirs("logs", exist_ok=True)
        fh = logging.FileHandler("logs/agent.log", encoding="utf-8")
        fh.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
        log.addHandler(fh)

    # Prevent log messages from being propagated to the root logger
    log.propagate = False
        
    return log
