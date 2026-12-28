import logging
from fastapi.responses import JSONResponse

def pasang_handler(app):
    # Kesalahan sistem: detail hanya di log server, tidak dikirim ke pengguna.
    @app.exception_handler(Exception)
    async def sistem(request, exc):
        logging.getLogger("sistem").error("Kesalahan sistem: %s", type(exc).__name__)
        return JSONResponse({"detail": "Terjadi kesalahan pada sistem."}, status_code=500)
