from functools import wraps
import logging, time
logger=logging.getLogger(__name__)

def log_execution(func):
    @wraps(func)
    def wrapper(*args,**kwargs):
        started=time.perf_counter()
        try: return func(*args,**kwargs)
        finally: logger.info("%s completed in %.4fs",func.__name__,time.perf_counter()-started)
    return wrapper

class transaction_context:
    def __init__(self,name): self.name=name
    def __enter__(self): logger.info("BEGIN %s",self.name); return self
    def __exit__(self,exc_type,exc,tb):
        logger.info("ROLLBACK %s",self.name) if exc else logger.info("COMMIT %s",self.name)
        return False
