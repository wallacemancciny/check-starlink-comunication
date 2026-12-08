from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from netmap.domain.errors import DataSourceUnavailableError, InvalidTopologyError


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(DataSourceUnavailableError)
    async def _unavailable(_: Request, exc: DataSourceUnavailableError) -> JSONResponse:
        return JSONResponse(status_code=503, content={"detail": str(exc)})

    @app.exception_handler(InvalidTopologyError)
    async def _invalid(_: Request, exc: InvalidTopologyError) -> JSONResponse:
        return JSONResponse(status_code=500, content={"detail": str(exc)})
