# Portainer (Linux)

Web-UI für Docker auf brand-ubuntu. Nur lokal: https://localhost:9443 (selbstsigniertes Zertifikat).

```
docker compose up -d
```

Beim ersten Öffnen innerhalb von ~5 Minuten ein Admin-Passwort setzen, sonst sperrt sich Portainer.
Dann `docker restart portainer` und erneut öffnen.
