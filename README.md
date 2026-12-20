# Análise de sentimentos | Demonstração local

API e interface de demonstração para análise lexical de frases em **inglês**, com o VADER. O índice não é uma probabilidade calibrada. Não foi validado para classificar português e não é um serviço de produção de NLP/LLM.

![Fluxo animado: frase fictícia em inglês, regras lexicais e polaridade](docs/assets/local-sentiment.svg)

<details>
<summary><strong>Testar a jornada interativa</strong></summary>
Após iniciar a API, abra http://127.0.0.1:8000/demo, escolha um exemplo fictício e clique em Analisar. Veja a polaridade e a saída estruturada. O SVG explica o fluxo; o formulário local executa a análise de verdade, sem serviços externos ou CDN.
</details>

## Início rápido

Python 3.10+. Em um ambiente virtual:

```bash
pip install -r requirements-ci.txt
python main.py
python -m uvicorn src.sentiment_analysis.api.main:api --host 127.0.0.1 --port 8000
```

Acesse [demo local](http://127.0.0.1:8000/demo) ou [OpenAPI local](http://127.0.0.1:8000/docs). O formulário em /demo funciona offline após instalar as dependências. O esquema em /openapi.json é local; a interface Swagger em /docs carrega recursos da CDN por padrão. O formulário não precisa de conta, chave, serviço remoto nem arquivo de modelo. O pacote também contém integração BERT opcional em código experimental, mas a API local não a disponibiliza e os testes não baixam pesos.

## API e privacidade

- O endpoint de análise aceita até 512 caracteres; lote de 1 a 100 itens. Os resultados não devolvem o texto bruto.
- O histórico de sessão é **compartilhado no processo**, mantém até 10 mil registros de metadados e não guarda a frase. Limpa ao reiniciar ou ao chamar a rota de limpeza.
- Execute apenas no loopback. Há proteção de host/origem e semântica de não cachear, mas **não há autenticação multiusuário**. Não exponha a API na rede nem envie dados pessoais. O Docker Compose também vincula a porta ao loopback.
- Não há Redis, Celery, ingestão de redes, GPT/LLMs, autenticação, persistência de histórico ou qualidade em produção validados. A extensão Streamlit legada não é necessária para esta sequência.

## Verificação

```bash
ruff check --select E9,F63,F7,F82 src tests main.py
python -m pytest -q
```

Licença: [MIT](LICENSE).
