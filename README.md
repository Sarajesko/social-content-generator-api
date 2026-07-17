# Social Content Generator API — M4 Act. 3

[![CI](https://github.com/Sarajesko/social-content-generator-api/actions/workflows/ci.yml/badge.svg)](https://github.com/Sarajesko/social-content-generator-api/actions/workflows/ci.yml)

API REST con **FastAPI** para gestionar publicaciones de redes sociales (CRUD) y generar contenido automáticamente con **Azure OpenAI**. Persistencia en **MySQL**.

**Repositorio:** [github.com/Sarajesko/social-content-generator-api](https://github.com/Sarajesko/social-content-generator-api)

---

## Índice

1. [¿Para qué sirve?](#para-qué-sirve)
2. [Qué incluye](#qué-incluye)
3. [Arquitectura](#arquitectura)
4. [Estructura](#estructura)
5. [Requisitos](#requisitos)
6. [Arranque rápido](#arranque-rápido)
7. [Modelo de datos](#modelo-de-datos)
8. [API REST](#api-rest)
9. [Ejemplos curl](#ejemplos-curl)
10. [Stack](#stack)
11. [Solución de problemas](#solución-de-problemas)
12. [Roadmap](#roadmap)
13. [Licencia](#licencia)

---

## ¿Para qué sirve?

Prototipar un generador de posts para redes:

- CRUD de contenidos (plataforma, tono, título, cuerpo, hashtags, enlace);
- un endpoint de IA que, a partir de un prompt libre, crea un post estructurado y lo guarda en MySQL.

Útil para demos de marketing / content ops con Azure OpenAI.

---

## Qué incluye

| Área | Estado |
|------|--------|
| CRUD `/api/contents` | Listo |
| Generación IA `POST /api/contents/generate` | Listo |
| Persistencia MySQL (`social_media_posts`) | Listo |
| Validación Pydantic | Listo |
| CORS abierto (`*`) | Listo |
| Swagger `/docs` | Listo |
| CI GitHub Actions (syntax check en push/PR) | Listo |

---

## Arquitectura

```mermaid
flowchart LR
  client[Cliente / Swagger] --> api[FastAPI]
  api --> mysql[(MySQL social_content_db)]
  api --> azure[Azure OpenAI]
```

---

## Estructura

```
social-content-generator-api/
├── m3_pablo_garciaMarquez.py   Aplicación completa (API + modelos + IA)
├── requirements.txt
├── .env.example
├── .gitignore
├── LICENSE
└── README.md
```

La app vive en un único módulo de entrega: `m3_pablo_garciaMarquez.py`.

---

## Requisitos

| Herramienta | Para qué |
|-------------|----------|
| **Python 3.10+** | Runtime |
| **MySQL** | Persistencia |
| **Azure OpenAI** | `POST /api/contents/generate` |

> Usa `openai==0.28.0` (API legacy Azure: `openai.api_type = "azure"`). Conviene un venv limpio para evitar conflictos con SDKs nuevos.

---

## Arranque rápido

```powershell
cd social-content-generator-api
python -m venv .venv_clean
.\.venv_clean\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Crea la base:

```sql
CREATE DATABASE social_content_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Edita `.env`:

```env
DATABASE_URL=mysql+pymysql://usuario:contraseña@localhost:3306/social_content_db
OPENAI_API_KEY=tu_clave_de_azure_openai
AZURE_OPENAI_ENDPOINT=https://tu-recurso.openai.azure.com
AZURE_OPENAI_API_VERSION=2025-01-01-preview
AZURE_OPENAI_DEPLOYMENT=nombre-de-tu-deployment
```

La tabla `social_media_posts` se crea al arrancar.

```powershell
python -m uvicorn m3_pablo_garciaMarquez:app --reload --host 127.0.0.1 --port 8000
```

| Recurso | Valor |
|---------|--------|
| API | [http://127.0.0.1:8000](http://127.0.0.1:8000) |
| Swagger | [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) |

No subas `.env` al repositorio.

---

## Modelo de datos

Tabla `social_media_posts`:

| Campo | Tipo | Notas |
|-------|------|--------|
| `id` | Integer | PK auto |
| `platform` | String(50) | Instagram, LinkedIn, X… |
| `title` | String(255) | Tema del post |
| `tone` | String(50) | formal, divertido… |
| `content` | String(1000) | Cuerpo |
| `hashtags` | String(255) | Opcional |
| `link` | String(255) | Opcional |
| `created_at` | DateTime | UTC |

---

## API REST

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/` | Health / mensaje de arranque |
| GET | `/api/contents` | Lista todos → `{ "contents": [...] }` |
| GET | `/api/contents/{id}` | Uno por id (404 si no existe) |
| POST | `/api/contents` | Alta manual (201) |
| PUT | `/api/contents/{id}` | Actualización completa |
| DELETE | `/api/contents/{id}` | Borrado (204) |
| POST | `/api/contents/generate` | Prompt → IA → guarda post (201) |

### Body de alta manual

```json
{
  "platform": "LinkedIn",
  "title": "Ventajas de Python",
  "tone": "profesional",
  "content": "Python es uno de los lenguajes más demandados...",
  "hashtags": "#Python #Programacion",
  "link": "https://www.python.org"
}
```

### Body de generación IA

```json
{
  "prompt": "Crea un post divertido para Instagram sobre un perro golden retriever influencer en la playa"
}
```

Errores: **400** (JSON generado inválido), **404** (id inexistente), **500** (fallo Azure OpenAI).

---

## Ejemplos curl

```powershell
# Health
curl -s http://127.0.0.1:8000/

# Listar
curl -s http://127.0.0.1:8000/api/contents

# Crear manual
curl -s -X POST http://127.0.0.1:8000/api/contents `
  -H "Content-Type: application/json" `
  -d "{\"platform\":\"Instagram\",\"title\":\"Demo\",\"tone\":\"divertido\",\"content\":\"Hola mundo del content AI\",\"hashtags\":\"#demo\"}"

# Generar con IA
curl -s -X POST http://127.0.0.1:8000/api/contents/generate `
  -H "Content-Type: application/json" `
  -d "{\"prompt\":\"Post profesional en LinkedIn sobre CI/CD con Azure DevOps\"}"
```

---

## Stack

| Capa | Tecnología |
|------|------------|
| API | FastAPI + Uvicorn |
| Model | SQLAlchemy + MySQL (pymysql) |
| Validación | Pydantic |
| IA | `openai==0.28.0` (Azure legacy) |
| Config | python-dotenv |

---

## Solución de problemas

| Problema | Qué revisar |
|----------|-------------|
| Error de conexión MySQL | Servicio MySQL; `DATABASE_URL`; BD creada |
| Fallo al generar | Endpoint, key, deployment; versión `openai==0.28.0` |
| Conflicto de SDK openai | Usa el venv `.venv_clean`, no el Python global |
| Puerto 8000 ocupado | `--port 8002` |

---

## Roadmap

- Tests pytest (CRUD + generate mockeado).
- Separar en módulos (`models`, `routes`, `services`) como el resto del portfolio.
- Migrar al SDK `openai` moderno / `AzureOpenAI`.

---

## Licencia

[MIT](LICENSE) — software libre: puedes usar, modificar y redistribuir con la atribución correspondiente.

---

## Autor

**Pablo García Márquez**
