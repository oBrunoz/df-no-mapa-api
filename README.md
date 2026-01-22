# DF no Mapa - Backend Geoespacial

Backend em Python (FastAPI) integrado ao Google Earth Engine para processamento de imagens de satélite.

## Pré-requisitos

1.  Python 3.9+
2.  Conta no Google Cloud Platform (GCP) com acesso ao Earth Engine.

## Configuração do Ambiente

O projeto utiliza **uv** para gerenciamento de dependências.

1.  **Instale as dependências:**
    ```bash
    uv sync
    ```

2.  **Autenticação Google Earth Engine:**

    O backend precisa de permissão para falar com o Google. Existem duas formas:

    ### Opção A: Desenvolvimento Local (Rápido)
    Se você tem o GEE habilitado no seu email pessoal:
    1.  Rode no terminal:
        ```bash
        earthengine authenticate
        ```
    2.  Siga os passos no navegador e cole o código (se solicitado) ou confirme a autenticação.
    3.  O projeto tentará usar essas credenciais salvas localmente.

    ### Opção B: Service Account (Produção/Servidor)
    Para rodar em um servidor (AWS, DigitalOcean, Render) sem interface gráfica:
    
    1.  Acesse o [Google Cloud Console](https://console.cloud.google.com/iam-admin/serviceaccounts).
    2.  Selecione seu projeto (`df-no-mapa` ou similar).
    3.  Clique em **"Criar conta de serviço"**.
    4.  Dê um nome (ex: `gee-backend-sa`).
    5.  Na etapa de permissões, adicione o papel **"Earth Engine Resource Viewer"** (ou Editor).
    6.  Após criar, clique na conta criada -> Aba **"Chaves"** -> **"Adicionar Chave"** -> **"Criar nova chave"** -> **JSON**.
    7.  Baixe o arquivo `.json`.
    8.  **IMPORTANTE:** Você precisa registrar o email dessa Service Account (ex: `gee-backend-sa@....iam.gserviceaccount.com`) dentro do painel do Earth Engine (Code Editor) se estiver usando Assets privados. (Não necessário para Landsat público).
    
    **Configurando no Projeto:**
    1.  Renomeie o arquivo JSON para `credentials.json` e coloque na raiz do projeto.
    2.  Crie um arquivo `.env` baseado no `.env.example`.
    3.  Aponte a variável:
        ```
        GOOGLE_APPLICATION_CREDENTIALS=./credentials.json
        ```

## Rodando a API

```bash
uv run uvicorn main:app --reload
```

Acesse a documentação automática em: `http://localhost:8000/docs`

## Endpoints Disponíveis

- `GET /api/layers/lst?year=2024`: Retorna tiles de Temperatura de Superfície.
- `GET /api/layers/ndvi?year=2024`: Retorna tiles de Índice de Vegetação.

