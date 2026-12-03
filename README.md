# PharmaMobile · Unidad 2, Tarea 8

Verificación de cierre de sesión y olvido del token.

## Android

JDK 21 y Android SDK según la configuración Gradle del proyecto. Desde la raíz:

```powershell
.\gradlew.bat :androidApp:assembleDebug :shared:testAndroidHostTest --no-configuration-cache
```

## Conectividad REST y autenticación

[Proyecto del curso PharmaSoft](https://github.com/dreyna/pharmaSoft), versión de laboratorio `fff44f99c06d4ca0e71809b591c64435f25978d2`. El emulador usa `10.0.2.2:8080` y el simulador de iOS usa `localhost:8080`. Las pruebas definen datos ficticios y no imprimen tokens.

Para reproducir el perfil H2 aislado, clona PharmaSoft en otra carpeta y ejecuta `python laboratorio/configurar_backend.py ruta/al/backend`. Desde el backend:

```powershell
$env:PHARMALAB_JWT_SECRET=[Convert]::ToBase64String([Security.Cryptography.RandomNumberGenerator]::GetBytes(64))
$env:SPRING_PROFILES_ACTIVE='laboratorio'
.\mvnw.cmd -DskipTests spring-boot:run
```

El laboratorio conserva las reglas de seguridad del backend y usa una base H2 temporal. Los tres usuarios sembrados por la guía están descritos en la migración V3 del proyecto de referencia. No se requiere publicar credenciales ni secretos.

La comprobación local de rutas se ejecuta con `python laboratorio/validar_pharmasoft.py` desde el proyecto en Windows. El script trabaja solo contra loopback.
