import os
import ee
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from google.oauth2 import service_account
from contextlib import asynccontextmanager

from app.routes.views import router as api_router

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        project_id = os.environ.get("GOOGLE_PROJECT_ID")
        creds_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")

        if creds_path:
            # Verifica existência do arquivo
            if not os.path.exists(creds_path):
                print(f"⚠️ ERRO: Arquivo de credenciais não encontrado: {creds_path}")
            
            if os.path.exists(creds_path):
                print(f"🔑 Autenticando com Service Account: {creds_path}")
                credentials = service_account.Credentials.from_service_account_file(
                    creds_path,
                    scopes=["https://www.googleapis.com/auth/earthengine"]
                )
                ee.Initialize(credentials=credentials, project=project_id)
                print(f"✅ Google Earth Engine inicializado com sucesso! (Projeto: {project_id})")
            else:
                raise FileNotFoundError(f"Arquivo de credenciais impossível de localizar: {creds_path}")
        else:
            print("👤 Tentando autenticação padrão de usuário (gcloud/browser)...")
            ee.Initialize(project=project_id)
            print(f"✅ GEE inicializado via Usuário Padrão. (Projeto: {project_id})")

    except Exception as e:
        print(f"❌ ERRO CRÍTICO ao inicializar GEE: {e}")
        print("As rotas geoespaciais retornarão erro 500.")
    
    yield

app = FastAPI(title="DF no Mapa API", lifespan=lifespan)

# Configuração de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Ajustar em produção
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
