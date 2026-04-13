from fastapi import Request, status
from fastapi.responses import JSONResponse



async def global_execption_handler(request: Request, exc: Exception):
    print(f"Error occurred: {str(exc)}") 
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"message": "An unexpected error occurred. Our team has been notified."},
    )