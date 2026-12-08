import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from netmap.container import build_container
from netmap.infrastructure.config.settings import Settings
from netmap.presentation.api.errors import register_error_handlers
from netmap.presentation.api.routes import root_router, router
from netmap.presentation.collector import run_collector


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    container = app.state.container
    task = asyncio.create_task(
        run_collector(container.collect_samples, container.sample_interval_s)
    )
    yield
    task.cancel()
    with suppress(asyncio.CancelledError):
        await task


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    app = FastAPI(title="NetMap", version="0.1.0", lifespan=lifespan)
    app.state.container = build_container(settings)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET"],
        allow_headers=["*"],
    )
    register_error_handlers(app)
    app.include_router(root_router)
    app.include_router(router)
    return app


app = create_app()
