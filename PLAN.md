# Plan de b2b-auth

Actualizado: 2026-12-05.

## Objetivo

Un servicio propio de autorización que reemplace las firmas que hoy hace cada servicio:

1. Valida las credenciales de los usuarios y emite su token.
2. Emite tokens entre servicios (*client credentials*), uno por destino.

La web conserva su formulario de login y sigue hablando solo con `b2b-bff`.

## Cómo queda

```
app-web ──correo y clave──→ b2b-bff ──→ b2b-auth ──→ token de usuario

b2b-bff / b2b-oms ──client_id y secret──→ b2b-auth ──→ token de servicio
b2b-bff / b2b-oms ──Bearer token──→ b2b-oms / b2b-pim
b2b-oms / b2b-pim ──claves públicas──→ b2b-auth (/.well-known/jwks.json)
```

## Decisiones

| Tema | Decisión |
|---|---|
| Tecnología | Python 3.14 y FastAPI, con `uv`. Puerto 8083 |
| Base de datos | PostgreSQL de `infra`, esquema `auth`; SQL con `psycopg`, sin ORM |
| Capas | `controller`, `service`, `repository`, `model`, `config`, `exception` |
| Firma | RS256; solo la clave pública sale del servicio |
| Token de servicio | `iss=b2b-auth`, `sub`=cliente, un solo `aud`, `scope`, 2 minutos |
| Permisos | `clients.json` dice qué *audience* y *scopes* puede pedir cada cliente |
| Secretos | Variables de entorno; `.env` solo en local |
| Contrato | `contracts/`, verificado por las pruebas |

Permisos registrados hoy:

| Cliente | Destino | Permiso |
|---|---|---|
| `b2b-bff` | `b2b-pim` | `catalog:read` |
| `b2b-bff` | `b2b-oms` | `orders:read` |
| `b2b-oms` | `b2b-pim` | `stock:reserve` |
| `b2b-bff` | `b2b-cct` | `notifications:read notifications:write` |

## Partes

Cada parte se revisa antes de empezar la siguiente.

### Parte 1: tokens de servicio — hecha

- [x] `POST /oauth/token` y `GET /.well-known/jwks.json`.
- [x] Contrato `contracts/auth-token.yaml`.
- [x] Pruebas unitarias y de componente.
- [x] `dev-keys.sh`, `Dockerfile`, `Makefile` y `README.md`.

Ningún otro servicio lo usa todavía.

### Parte 2: login de usuarios — hecha

- [x] Esquema `auth` en el PostgreSQL de `infra`, con migraciones (`migrations/`, `yoyo` y `psycopg`).
- [x] `POST /users/token`: valida credenciales y emite un token con `aud=b2b-bff` y `sub`=UUID, 1 hora.
      Solo lo puede llamar `b2b-bff`, con su `client_id` y secreto (HTTP Basic).
- [x] Cinco claves erradas bloquean la cuenta 15 minutos.
- [x] `b2b-bff`: reenvía las credenciales, valida el token con `/.well-known/jwks.json` y, con `V4`,
      enlaza `app_user` por UUID y quita `password_hash`. La web no cambia.
- [x] Servicio en el Compose de `infra` (adelantado de la parte 5: sin él, el stack no permite entrar).
- [x] Flujo completo probado en Docker en un proyecto aparte.

### Parte 3: los servicios piden sus tokens — hecha

En `b2b-bff` y `b2b-oms`, una sola vez por servicio:

- [x] `AuthClient`: llama a `/oauth/token` (junto con las demás llamadas a `b2b-auth`).
- [x] `ServiceTokenProvider`: guarda el token por destino y pide otro 30 segundos antes de que venza.
- [x] `BearerInterceptor`: agrega `Authorization: Bearer`; cada cliente solo indica *audience* y *scope*.
- [x] Secretos en `infra/.env`; *audience* y *scope* en `application.yaml`, reemplazables por
      `PIM_AUDIENCE`, `PIM_SCOPE`, `OMS_AUDIENCE` y `OMS_SCOPE`.

### Parte 4: los servicios validan con b2b-auth — hecha

- [x] `b2b-pim` y `b2b-oms`: validan con `/.well-known/jwks.json` y el emisor `b2b-auth`.
- [x] Los permisos se limitan por cliente (`sub`).
- [x] Sin pares de claves en `bff` y `oms`: se quitaron sus firmas y `dev-keys.sh`.
- [x] Flujo completo probado en Docker, incluida la confirmación y una caída de `b2b-auth`.

Con `b2b-auth` caído, las llamadas entre servicios siguen funcionando mientras dure el token guardado
(hasta 90 segundos) y luego fallan; se recuperan solas pocos segundos después de que vuelve.

### Parte 5: cierre

- [x] Revisar `docs/` (autenticación).
- [ ] Integrar `feature/hu-05-auth` en `main`: hecho en `auth` e `infra`; `bff`, `oms` y `pim` por pull request.
- [x] Repositorio remoto en `colima-pe`.

## Por decidir

- Renovación del token de usuario (hoy dura 1 hora, sin renovación).
- Rotación de claves de firma.

## Riesgos que se aceptan

- La seguridad de contraseñas, intentos, claves y sesiones queda a cargo del proyecto.
- Si `b2b-auth` se cae, nadie puede entrar y los servicios no obtienen tokens nuevos.
