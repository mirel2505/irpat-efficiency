"""Coalesce concurrent or repeated requests for immutable hourly report summaries."""
import asyncio

class SummaryCache:
    def __init__(self):
        self.lock=asyncio.Lock()
        self.rows=None
        self.hour=None
        self.result=None

    async def get(self,rows,now,executor,compute):
        hour=int(now)//3600
        async with self.lock:
            # Keep original references, so object identity cannot be recycled.
            if self.rows is not None and hour==self.hour and len(rows)==len(self.rows) and all(a is b for a,b in zip(rows,self.rows)):
                return self.result
            result=await executor(compute,rows,now)
            self.rows=list(rows)
            self.hour=hour
            self.result=result
            return result
