package com.rinl.inventory.config;

import io.jsonwebtoken.Claims;
import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.security.Keys;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import javax.crypto.SecretKey;
import java.nio.charset.StandardCharsets;

/**
 * Verifies JWTs issued by the Python auth-service. Both services are
 * configured with the SAME secret (jwt.secret in application.yml /
 * JWT_SECRET_KEY env var), so a token signed by FastAPI's python-jose
 * library here is verified by Java's jjwt library with zero extra
 * coordination — that's the point of a shared-secret JWT architecture
 * across polyglot microservices.
 */
@Component
public class JwtUtil {

    private final SecretKey signingKey;

    public JwtUtil(@Value("${jwt.secret}") String secret) {
        // HS256 needs a key of sufficient length; pad defensively for short dev secrets.
        byte[] keyBytes = secret.getBytes(StandardCharsets.UTF_8);
        this.signingKey = Keys.hmacShaKeyFor(normalizeKey(keyBytes));
    }

    private byte[] normalizeKey(byte[] keyBytes) {
        if (keyBytes.length >= 32) return keyBytes;
        byte[] padded = new byte[32];
        System.arraycopy(keyBytes, 0, padded, 0, keyBytes.length);
        return padded;
    }

    public Claims validateAndExtractClaims(String token) {
        return Jwts.parser()
                .verifyWith(signingKey)
                .build()
                .parseSignedClaims(token)
                .getPayload();
    }

    public String extractRole(Claims claims) {
        Object role = claims.get("role");
        return role != null ? role.toString() : "operator";
    }

    public String extractUserId(Claims claims) {
        return claims.getSubject();
    }
}
