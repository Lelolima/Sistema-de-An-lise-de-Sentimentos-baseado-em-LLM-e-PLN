"""
Rotas para análise em lote.
"""

from collections import Counter
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Annotated, List

from .analyze import get_analyzer
from .history import record

router = APIRouter()
BatchText = Annotated[str, Field(min_length=1, max_length=512)]


class BatchAnalyzeRequest(BaseModel):
    """Requisição para análise em lote"""

    texts: List[BatchText] = Field(min_length=1, max_length=100)
    model: str = Field(default="vader", description="A API local aceita apenas VADER")


class AnalyzeResult(BaseModel):
    """Resultado de uma análise individual"""

    index: int
    sentiment: str
    confidence: float
    scores: dict[str, float]


class BatchAnalyzeResponse(BaseModel):
    """Resposta da análise em lote"""

    total: int
    results: List[AnalyzeResult]
    summary: dict[str, int]
    model: str


@router.post("/", response_model=BatchAnalyzeResponse)
async def analyze_batch(request: BatchAnalyzeRequest):
    """
    Analisa múltiplos textos em lote.

    - **texts**: De 1 a 100 textos, 1-512 caracteres cada
    - **model**: VADER em inglês
    """
    if request.model != "vader":
        raise HTTPException(status_code=400, detail="A API local aceita somente VADER (inglês)")

    try:
        analyzer = get_analyzer(request.model)
        results = analyzer.analyze_batch(request.texts)
        for r in results:
            record(r)

        # Converte resultados
        analyzed = [
            AnalyzeResult(
                index=i,
                sentiment=r.sentiment.value,
                confidence=r.confidence,
                scores=r.scores,
            )
            for i, r in enumerate(results)
        ]

        # Resumo (ponytail: simplificado com Counter)
        summary = dict(Counter(r.sentiment.value for r in results))
        # Garante todas as chaves presentes
        for key in ["positive", "negative", "neutral"]:
            summary.setdefault(key, 0)

        return BatchAnalyzeResponse(
            total=len(results),
            results=analyzed,
            summary=summary,
            model=results[0].model_name if results else request.model,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception:
        raise HTTPException(status_code=500, detail="Não foi possível analisar o lote") from None