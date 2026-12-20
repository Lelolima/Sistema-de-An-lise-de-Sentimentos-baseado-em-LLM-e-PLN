"""
Script inicial para teste rápido do sistema.

Uso: python main.py
"""

from src.sentiment_analysis.models import SentimentAnalyzer
from src.sentiment_analysis.preprocessors import TextCleaner


def main():
    """Demo do sistema de análise de sentimentos"""
    print("=" * 60)
    print("DEMONSTRAÇÃO LOCAL · VADER (LÉXICO INGLÊS)")
    print("=" * 60)

    # Inicializa componentes
    cleaner = TextCleaner()
    analyzer = SentimentAnalyzer(model="vader")

    # Textos de exemplo
    exemplos = [
        "I love this service!",
        "Terrible experience.",
        "The package arrived on Tuesday.",
    ]

    print("\n📊 Analisando exemplos:\n")

    for texto in exemplos:
        # Limpa o texto
        texto_limpo = cleaner.clean(texto)

        # Analisa
        resultado = analyzer.analyze(texto_limpo)

        # Exibe resultado
        emoji = {"positive": "😊", "negative": "😞", "neutral": "😐"}
        print(f"Texto: {texto[:50]}...")
        print(f"  → Sentimento: {emoji.get(resultado.sentiment.value, '?')} {resultado.sentiment.value}")
        print(f"  → Índice do modelo: {resultado.confidence:.1%}")
        print()

    print("=" * 60)
    print("Demo concluída!")
    print("Para iniciar a API: uvicorn src.sentiment_analysis.api.main:api --host 127.0.0.1")
    print("Após iniciar a API, abra http://127.0.0.1:8000/demo")
    print("=" * 60)


if __name__ == "__main__":
    main()