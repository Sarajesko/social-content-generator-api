# Generador de contenidos para redes sociales con IA

API REST desarrollada con **FastAPI** que permite gestionar publicaciones para redes sociales (CRUD) y generar contenido automáticamente mediante **Azure OpenAI**. Los datos se almacenan en una base de datos **MySQL**.

**Autor:** Pablo García Márquez  
**Actividad:** M4 — Actividad 3

---

## Requisitos previos

- Python 3.10 o superior
- MySQL (local o en Azure)
- Cuenta de Azure OpenAI con un deployment activo

---

## Instalación

### 1. Clonar o descargar el proyecto

```powershell
cd M4_ACT3_Pablo_GarciaMarquez
```

### 2. Crear y activar el entorno virtual

```powershell
python -m venv .venv_clean
.\.venv_clean\Scripts\Activate.ps1
```

### 3. Instalar dependencias

```powershell
pip install -r requirements.txt
```

Dependencias principales:

| Paquete | Uso |
|---|---|
| `fastapi` | Framework de la API |
| `uvicorn` | Servidor ASGI |
| `sqlalchemy` | ORM y conexión a MySQL |
| `pydantic` | Validación de schemas |
| `openai==0.28.0` | Cliente Azure OpenAI |
| `pymysql` | Driver MySQL |
| `python-dotenv` | Variables de entorno |

### 4. Configurar variables de entorno

Crear un archivo `.env` en la raíz del proyecto:

```env
DATABASE_URL=mysql+pymysql://usuario:contraseña@localhost:3306/task_manager_api
OPENAI_API_KEY=tu_clave_de_azure_openai
AZURE_OPENAI_ENDPOINT=https://tu-recurso.openai.azure.com
AZURE_OPENAI_API_VERSION=2025-01-01-preview
AZURE_OPENAI_DEPLOYMENT=nombre-de-tu-deployment
```

> **Nota:** No subas el archivo `.env` a repositorios públicos. Contiene credenciales sensibles.

### 5. Crear la base de datos en MySQL

```sql
CREATE DATABASE task_manager_api;
```

La tabla `social_media_posts` se crea automáticamente al arrancar la aplicación.

---

## Ejecución

```powershell
.\.venv_clean\Scripts\Activate.ps1
python -m uvicorn m3_pablo_garciaMarquez:app --reload --host 127.0.0.1 --port 8000
```

Documentación interactiva (Swagger): [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## Modelo de datos — `SocialMediaPost`

| Campo | Tipo | Descripción |
|---|---|---|
| `id` | Integer | Clave primaria (autogenerada) |
| `platform` | String | Red social (Instagram, LinkedIn, X, etc.) |
| `title` | String | Título o tema del post |
| `tone` | String | Estilo (formal, informal, divertido…) |
| `content` | String | Texto del contenido |
| `hashtags` | String | Hashtags sugeridos |
| `link` | String | Enlace externo (opcional) |
| `created_at` | DateTime | Fecha de creación |

---

## Endpoints

### `GET /`

Comprueba que la API está activa.

**Response 200:**
```json
{
  "message": "API para generación de contenidos con IA está en funcionamiento."
}
```

---

### `GET /api/contents`

Devuelve todos los registros almacenados.

**Response 200:**
```json
{
  "contents": [
    {
      "id": 1,
      "platform": "Instagram",
      "title": "Mi primer post",
      "tone": "divertido",
      "content": "Contenido del post...",
      "hashtags": "#python #api",
      "link": null,
      "created_at": "2026-06-08T19:57:23"
    }
  ]
}
```

---

### `GET /api/contents/{id}`

Devuelve un registro por su ID.

**Response 200:** Objeto `SocialMediaPost`  
**Response 404:** `{"detail": "Content not found"}`

---

### `POST /api/contents`

Crea un nuevo registro manualmente.

**Request:**
```json
{
  "platform": "LinkedIn",
  "title": "Ventajas de Python",
  "tone": "profesional",
  "content": "Python es uno de los lenguajes más demandados del mercado...",
  "hashtags": "#Python #Programacion",
  "link": "https://www.python.org"
}
```

**Response 201:** Objeto `SocialMediaPost` creado.

---

### `PUT /api/contents/{id}`

Actualiza un registro existente.

**Request:** Mismo formato que `POST /api/contents`  
**Response 200:** Objeto actualizado  
**Response 404:** `{"detail": "Content not found"}`

---

### `DELETE /api/contents/{id}`

Elimina un registro por su ID.

**Response 204:** Sin contenido  
**Response 404:** `{"detail": "Content not found"}`

---

### `POST /api/contents/generate`

Genera un nuevo post mediante IA a partir de un prompt y lo guarda en la base de datos.

**Request:**
```json
{
  "prompt": "Crea un post divertido para Instagram sobre un perro golden retriever que se cree influencer y posa con gafas de sol en la playa"
}
```

**Response 201:**
```json
{
  "id": 2,
  "platform": "Instagram",
  "title": "El influencer de cuatro patas",
  "tone": "divertido",
  "content": "Cuando tu perro tiene más seguidores que tú...",
  "hashtags": "#PerroInfluencer #GoldenRetriever #Playa",
  "link": null,
  "created_at": "2026-06-08T20:15:00"
}
```

**Response 400:** Formato de contenido generado inválido  
**Response 500:** Error en la llamada a Azure OpenAI

---

## Estructura del proyecto

```
M4_ACT3_Pablo_GarciaMarquez/
├── m3_pablo_garciaMarquez.py  # Archivo de entrega (aplicación completa)
├── main.py                    # Copia de trabajo (equivalente al de entrega)
├── requirements.txt           # Dependencias del proyecto
├── .env                       # Variables de entorno (no compartir)
├── README.md                  # Este archivo
├── checklist.md               # Lista de tareas de la actividad
└── actividad.md               # Enunciado de la actividad
```

---

## Notas técnicas

- La librería `openai` debe estar en la versión **0.28.0** para compatibilidad con Azure OpenAI (`openai.api_type = "azure"`).
- Usa siempre el entorno virtual `.venv_clean` para evitar conflictos de versiones con el Python del sistema.
- El endpoint de generación solicita a la IA una respuesta en formato JSON estructurado, que se valida con Pydantic antes de guardarse.
