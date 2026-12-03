# PharmaMobile · Unidad 2, Tarea 2

Catálogo REST y pruebas de conexión.

## Android

JDK 21 y Android SDK según la configuración Gradle del proyecto. Desde la raíz:

```powershell
.\gradlew.bat :androidApp:assembleDebug :shared:testAndroidHostTest --no-configuration-cache
```

## Conectividad REST y autenticación

[Proyecto del curso PharmaSoft](https://github.com/dreyna/pharmaSoft), versión de laboratorio `fff44f99c06d4ca0e71809b591c64435f25978d2`. El emulador usa `10.0.2.2:8080` y el simulador de iOS usa `localhost:8080`. Las pruebas definen datos ficticios y no imprimen tokens.


La comprobación local de rutas se ejecuta con `python laboratorio/validar_pharmasoft.py` desde el proyecto en Windows. El script trabaja solo contra loopback.
