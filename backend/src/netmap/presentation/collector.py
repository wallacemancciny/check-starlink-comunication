"""Coleta em segundo plano: alimenta as estatísticas mesmo com a página fechada."""

from __future__ import annotations

import asyncio
import logging

from netmap.application.use_cases import CollectAccessPointSamples

logger = logging.getLogger(__name__)


async def run_collector(collect: CollectAccessPointSamples, interval_s: float) -> None:
    while True:
        try:
            await collect.execute()
        except Exception:  # uma leitura que falha não pode parar a coleta
            logger.warning("Falha ao coletar amostra da rede", exc_info=True)
        await asyncio.sleep(interval_s)
