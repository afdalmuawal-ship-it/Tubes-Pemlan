import uvicorn
from app_config import AppSettings
if __name__=="__main__":
    cfg=AppSettings(); cfg.display_status()
    uvicorn.run("presentation.routes:app",host="127.0.0.1",port=cfg.app_port,reload=True)
