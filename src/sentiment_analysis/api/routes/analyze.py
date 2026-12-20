"""
Rotas para análise de sentimentos.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ...models.sentiment_analyzer import SentimentAnalyzer
from .history import record

router = APIRouter()

# Cache de analisadores (ponytail: simple singleton)
_analyzers: dict[str, SentimentAnalyzer] = {}


def get_analyzer(model: str = "vader") -> SentimentAnalyzer:
    """Retorna ou cria um analisador (singleton por modelo)"""
    if model not in _analyzers:
        _analyzers[model] = SentimentAnalyzer(model=model)
    return _analyzers[model]


class AnalyzeRequest(BaseModel):
    """Requisição para análise de texto"""

    text: str = Field(..., description="Texto para analisar", min_length=1, max_length=512)
    model: str = Field(default="vader", description="A API local aceita apenas VADER")


class AnalyzeResponse(BaseModel):
    """Resposta da análise"""

    sentiment: str
    confidence: float
    scores: dict[str, float]
    model: str


@router.post("/", response_model=AnalyzeResponse)
async def analyze_text(request: AnalyzeRequest):
    """
    Analisa o sentimento de um texto.

    - **text**: Texto para analisar (1-512 caracteres)
    - **model**: Apenas VADER (léxico inglês); nenhuma chamada externa
    """
    if request.model != "vader":
        raise HTTPException(status_code=400, detail="A API local aceita somente VADER (inglês)")
    try:
        analyzer = get_analyzer(request.model)
        result = analyzer.analyze(request.text)
        record(result)

        return AnalyzeResponse(
            sentiment=result.sentiment.value,
            confidence=result.confidence,
            scores=result.scores,
            model=result.model_name,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception:
        raise HTTPException(status_code=500, detail="Não foi possível analisar o texto") from None


@router.get("/models")
async def list_models():
    """Lista modelos disponíveis"""
    return {"models": {"vader": SentimentAnalyzer.get_available_models()["vader"]}}