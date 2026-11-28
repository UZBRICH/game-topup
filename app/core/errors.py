from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
class DomainError(Exception):
    def __init__(self,code:str,message:str,status_code:int=400): self.code=code; self.message=message; self.status_code=status_code
def install_error_handlers(app:FastAPI)->None:
    @app.exception_handler(DomainError)
    async def domain_error_handler(request:Request,exc:DomainError):
        return JSONResponse(status_code=exc.status_code,content={'error':{'code':exc.code,'message':exc.message,'request_id':getattr(request.state,'request_id',None)}})
