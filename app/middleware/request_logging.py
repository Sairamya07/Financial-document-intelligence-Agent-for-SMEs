import time
import logging
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("finance_agent")

class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        client_ip = request.client.host if request.client else "unknown"
        logger.info(f"API Request: {request.method} {request.url.path} from IP: {client_ip}")

        try:
            response = await call_next(request)
            latency = (time.time() - start_time) * 1000
            logger.info(
                f"API Response: {request.method} {request.url.path} - Status: {response.status_code} - Processed: {latency:.2f}ms"
            )
            return response
        except Exception as e:
            latency = (time.time() - start_time) * 1000
            logger.error(
                f"API Request Failure: {request.method} {request.url.path} - Error: {e} - Latency: {latency:.2f}ms"
            )
            raise e
