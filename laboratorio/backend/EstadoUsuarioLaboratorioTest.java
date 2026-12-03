package pe.edu.upeu.PharmaBackend;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.Base64;
import java.security.SecureRandom;
import java.util.regex.Pattern;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import static org.junit.jupiter.api.Assertions.*;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@ActiveProfiles("laboratorio")
class EstadoUsuarioLaboratorioTest {
    @LocalServerPort int port;
    @Autowired JdbcTemplate jdbc;

    @DynamicPropertySource
    static void configurarFirma(DynamicPropertyRegistry properties) {
        byte[] key = new byte[64];
        new SecureRandom().nextBytes(key);
        properties.add("app.jwt.secret", () -> Base64.getEncoder().encodeToString(key));
    }

    @Test
    void rechazaLaSesionDeUnUsuarioDeshabilitadoYPermiteReactivarlo() throws Exception {
        String base = "http://127.0.0.1:" + port + "/api/v1";
        var client = HttpClient.newHttpClient();
        var login = HttpRequest.newBuilder(URI.create(base + "/auth/login"))
            .header("Content-Type", "application/json")
            .POST(HttpRequest.BodyPublishers.ofString("{\"username\":\"almacen\",\"password\":\"Almacen123\"}"))
            .build();
        var response = client.send(login, HttpResponse.BodyHandlers.ofString());
        assertEquals(200, response.statusCode());
        var matcher = Pattern.compile("\"token\"\\s*:\\s*\"([^\"]+)\"").matcher(response.body());
        assertTrue(matcher.find());
        var perfil = HttpRequest.newBuilder(URI.create(base + "/auth/me"))
            .header("Authorization", "Bearer " + matcher.group(1)).build();
        try {
            assertEquals(1, jdbc.update("update usuarios set estado = false where username = ?", "almacen"));
            var bloqueado = client.send(perfil, HttpResponse.BodyHandlers.ofString());
            assertEquals(401, bloqueado.statusCode());
            assertTrue(bloqueado.body().contains("El usuario está deshabilitado"));
            System.out.println("Usuario de prueba deshabilitado | 401 | El usuario está deshabilitado");
        } finally {
            jdbc.update("update usuarios set estado = true where username = ?", "almacen");
        }
        assertEquals(200, client.send(perfil, HttpResponse.BodyHandlers.ofString()).statusCode());
        System.out.println("Usuario de prueba reactivado | 200");
    }
}

