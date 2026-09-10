# Guía de Configuración de API Keys

Esta guía te explica paso a paso cómo obtener las API keys necesarias para conectar tus cuentas de redes sociales y servicios de IA.

## Tabla de Contenidos

1. [Instagram (Meta Graph API)](#instagram)
2. [TikTok](#tiktok)
3. [Facebook](#facebook)
4. [WhatsApp (Twilio)](#whatsapp)
5. [Servicios de IA (Opcional)](#ia)

---

## Instagram (Meta Graph API)

### Paso 1: Crear una cuenta de desarrollador de Meta

1. Ve a [developers.facebook.com](https://developers.facebook.com/)
2. Haz clic en **"Get Started"** o **"Empezar"**
3. Crea una cuenta de desarrollador (puedes usar tu cuenta de Facebook personal)

### Paso 2: Crear una aplicación

1. En el panel de desarrollador, haz clic en **"Create App"**
2. Selecciona **"Business"** como tipo de aplicación
3. Completa el nombre de la aplicación y tu correo de contacto
4. Haz clic en **"Create App"**

### Paso 3: Configurar Instagram Graph API

1. En el panel de tu aplicación, busca **"Add Product"**
2. Encuentra **"Instagram"** y haz clic en **"Set up"**
3. En el menú lateral, ve a **"Instagram" > "Basic Display"**
4. Desplázate hasta **"User Token Generator"**
5. Haz clic en **"Add or Remove Instagram Testers"**
6. Agrega tu cuenta de Instagram como **"Instagram Tester"**
7. Ve a tu cuenta de Instagram > Configuración > Aplicaciones y sitios web > Invitaciones de testers
8. Acepta la invitación

### Paso 4: Generar el Access Token

1. Vuelve al panel de Meta > Instagram > Basic Display
2. En **"User Token Generator"**, selecciona tu cuenta de Instagram
3. Haz clic en **"Generate Token"**
4. Inicia sesión con tu cuenta de Instagram
5. Copia el token generado

### Paso 5: Obtener el Account ID

1. Ve a [developers.facebook.com/tools/explorer](https://developers.facebook.com/tools/explorer/)
2. Selecciona tu aplicación
3. En el campo de búsqueda, escribe: `me?fields=instagram_business_account`
4. Haz clic en **"Submit"**
5. Copia el ID que aparece en la respuesta

### Variables de entorno

```bash
INSTAGRAM_ACCESS_TOKEN=tu_token_aqui
INSTAGRAM_ACCOUNT_ID=tu_account_id_aqui
```

---

## TikTok

### Paso 1: Crear una cuenta de desarrollador

1. Ve to [developers.tiktok.com](https://developers.tiktok.com/)
2. Haz clic en **"Sign up"** o **"Registrarse"**
3. Completa el formulario con tu información
4. Verifica tu correo electrónico

### Paso 2: Crear una aplicación

1. En el panel de desarrollador, haz clic en **"Create an app"**
2. Completa el nombre de la aplicación
3. Selecciona **"Public app"** (aplicación pública)
4. Acepta los términos y condiciones
5. Haz clic en **"Create"**

### Paso 3: Configurar permisos

1. En el panel de tu aplicación, ve a **"Permissions"**
2. Habilita los siguientes permisos:
   - `video.upload` (subir videos)
   - `video.publish` (publicar videos)
   - `user.info.basic` (información básica del usuario)
3. Haz clic en **"Save"**

### Paso 4: Obtener el Access Token

1. Ve a **"Keys & Tokens"** en el panel de tu aplicación
2. Haz clic on **"Generate token"**
3. Inicia sesión con tu cuenta de TikTok
4. Acepta los permisos solicitados
5. Copia el token generado

### Paso 5: Obtener App Key y App Secret

1. En el panel de tu aplicación, ve a **"Keys & Tokens"**
2. Copia el **App Key** y **App Secret**

### Variables de entorno

```bash
TIKTOK_ACCESS_TOKEN=tu_token_aqui
TIKTOK_APP_KEY=tu_app_key_aqui
TIKTOK_APP_SECRET=tu_app_secret_aqui
```

---

## Facebook

### Paso 1: Crear una aplicación de Meta

1. Ve a [developers.facebook.com](https://developers.facebook.com/)
2. Haz clic en **"Create App"**
3. Selecciona **"Business"** como tipo de aplicación
4. Completa el nombre y correo de contacto
5. Haz clic en **"Create App"**

### Paso 2: Configurar Facebook Login

1. En el panel de tu aplicación, busca **"Add Product"**
2. Encuentra **"Facebook Login"** y haz clic en **"Set up"**
3. En el menú lateral, ve a **"Facebook Login" > "Settings"**
4. En **"Valid OAuth Redirect URIs"**, agrega: `http://localhost:8000/`
5. Haz clic en **"Save Changes"**

### Paso 3: Obtener el Page Access Token

1. Ve a [developers.facebook.com/tools/explorer](https://developers.facebook.com/tools/explorer/)
2. Selecciona tu aplicación
3. En el menú desplegable **"User or Page"**, selecciona **"Page Access Token"**
4. Selecciona tu página de Facebook
5. Haz clic en **"Generate Token"**
6. Copia el token generado

### Paso 4: Obtener el Page ID

1. Ve a tu página de Facebook
2. Ve a **"Settings" > "Page Info"**
3. Copia el **Page ID**

### Variables de entorno

```bash
FACEBOOK_ACCESS_TOKEN=tu_token_aqui
FACEBOOK_PAGE_ID=tu_page_id_aqui
```

---

## WhatsApp (Twilio)

### Paso 1: Crear una cuenta de Twilio

1. Ve a [twilio.com](https://www.twilio.com/)
2. Haz clic en **"Sign up"** o **"Registrarse"**
3. Completa el formulario con tu información
4. Verifica tu correo electrónico
5. Verifica tu número de teléfono

### Paso 2: Obtener el Account SID y Auth Token

1. En el panel de Twilio, ve a **"Console"**
2. Copia el **Account SID** y **Auth Token** que aparecen en la página principal

### Paso 3: Configurar WhatsApp Sandbox

1. En el panel de Twilio, ve to **"Messaging" > "Try it Out" > "Send a WhatsApp Message"**
2. Haz clic en **"Get Started"**
4. Envía el código que aparece en la pantalla a tu número de WhatsApp
5. Una vez verificado, el sandbox estará activo

### Variables de entorno

```bash
TWILIO_ACCOUNT_SID=tu_account_sid_aqui
TWILIO_AUTH_TOKEN=tu_auth_token_aqui
```

---

## Servicios de IA (Opcional)

### Agnes Video Generator (Local)

Agnes corre localmente en tu máquina. No necesitas API key, solo asegúrate de que el servidor esté corriendo:

```bash
cd agnes-source
python server.py
```

La API key por defecto es `free`.

### Ollama (Local)

Ollama corre localmente. No necesitas API key.

```bash
# Instalar Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Descargar un modelo
ollama pull llama3.2

# Iniciar el servidor
ollama serve
```

### OpenAI (Opcional)

Si quieres usar GPT para generar guiones:

1. Ve a [platform.openai.com](https://platform.openai.com/)
2. Crea una cuenta
3. Ve a **"API Keys"**
4. Haz clic en **"Create new secret key"**
5. Copia la clave

```bash
OPENAI_API_KEY=tu_clave_aqui
```

---

## Configuración Rápida

### 1. Crear archivo `.env`

En la raíz del proyecto, crea un archivo `.env` con tus credenciales:

```bash
# Instagram (requerido para publicar)
INSTAGRAM_ACCESS_TOKEN=tu_token
INSTAGRAM_ACCOUNT_ID=tu_account_id

# TikTok (requerido para publicar)
TIKTOK_ACCESS_TOKEN=tu_token
TIKTOK_APP_KEY=tu_app_key
TIKTOK_APP_SECRET=tu_app_secret

# Facebook (requerido para publicar)
FACEBOOK_ACCESS_TOKEN=tu_token
FACEBOOK_PAGE_ID=tu_page_id

# WhatsApp (requerido para difusión)
TWILIO_ACCOUNT_SID=tu_sid
TWILIO_AUTH_TOKEN=tu_token

# Agnes (local, opcional)
AGNES_API_KEY=free

# Ollama (local, opcional)
# No necesita configuración adicional
```

### 2. Verificar configuración

Una vez configurado, puedes verificar el estado de las conexiones:

```bash
curl http://localhost:8000/api/publish/config
```

### 3. Probar publicación

Para probar que todo funciona, puedes hacer una publicación de prueba:

```bash
curl -X POST http://localhost:8000/api/publish/instagram \
  -H "Content-Type: application/json" \
  -d '{
    "campaign_id": 1,
    "content_url": "https://ejemplo.com/imagen.jpg",
    "caption": "Publicación de prueba"
  }'
```

---

## Solución de Problemas

### Error: "Instagram no configurado"

- Verifica que `INSTAGRAM_ACCESS_TOKEN` y `INSTAGRAM_ACCOUNT_ID` estén en el archivo `.env`
- Asegúrate de que el token no haya expirado (los tokens de Meta expiran cada 60 días)

### Error: "TikTok no configurado"

- Verifica que `TIKTOK_ACCESS_TOKEN`, `TIKTOK_APP_KEY` y `TIKTOK_APP_SECRET` estén configurados
- Asegúrate de que tu aplicación de TikTok esté aprobada

### Error: "WhatsApp no configurado"

- Verifica que `TWILIO_ACCOUNT_SID` y `TWILIO_AUTH_TOKEN` estén configurados
- Asegúrate de que el sandbox de WhatsApp esté activo

### Error: "Failed to generate video"

- Verifica que ffmpeg esté instalado: `ffmpeg -version`
- Verifica que el directorio `data/videos` exista y tenga permisos de escritura

---

## Notas de Seguridad

- **Nunca** compartas tus API keys públicamente
- **Nunca** subas el archivo `.env` a Git (está en `.gitignore`)
- Si una key se compromete, regenerarla inmediatamente desde el panel de la plataforma
- Las keys de desarrollador tienen límites de uso; revisa las cuotas de cada plataforma

---

## Enlaces Útiles

- [Meta for Developers](https://developers.facebook.com/)
- [TikTok for Developers](https://developers.tiktok.com/)
- [Twilio Docs](https://www.twilio.com/docs)
- [Ollama](https://ollama.ai/)
- [Agnes Video Generator](https://github.com/agnes-ai)
