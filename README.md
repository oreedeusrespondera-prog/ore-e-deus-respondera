---
sdk: docker
app_port: 7860
---

# Ore e Deus Responderá — site para publicar

Site em Python puro (sem dependências), pronto para Hugging Face Spaces (Docker) ou Render.

## Testar localmente
```
cd site-online
python app.py
```
Abra http://localhost:7860

## Publicar no Hugging Face Space (gratuito)
1. Crie conta em https://huggingface.co
2. Crie um token de acesso com permissão **Write** (Settings → Access Tokens).
3. Me passe o token — eu crio o Space e envio os arquivos:
   -tipo: Docker SDK
   - nome: `ore-e-deus-respondera`
   - endereço: `https://huggingface.co/spaces/SEU-USUARIO/ore-e-deus-respondera`

## Variáveis
- `PORT`: porta (padrão 7860; Render define 10000 automaticamente).
- `ADMIN`: senha da área administrativa (padrão `admin`) — trocar antes de publicar.

## Dados
Ficam em `data/store.json`. Em planos gratuitos o disco pode ser reiniciado; para persistência garantida, conecte um banco externo gratuito depois.
