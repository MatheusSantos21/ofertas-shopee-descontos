# Shopee Deals API 🚀

API para capturar ofertas relâmpago da Shopee Brasil.

## Rodar localmente
```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Acesse em: http://127.0.0.1:8000/ofertas?categoria=beleza

## Deploy no Railway
1. Crie um novo projeto em https://railway.app
2. Conecte este repositório (ou faça upload do ZIP)
3. Railway detectará o Procfile automaticamente
4. Após deploy, acesse:
   https://seu-projeto.up.railway.app/ofertas?categoria=beleza
