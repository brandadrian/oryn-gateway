# Portainer (Linux)

Web-UI für Docker auf brand-ubuntu. Nur lokal: https://localhost:9443 (selbstsigniertes Zertifikat).

```
docker compose up -d
```

Login: `admin`, Passwort steht in `admin-password.txt` (nicht im Git, wird per `--admin-password-file` gesetzt).
Dadurch gibt es keinen Setup-Token und keine 5-Minuten-Sperre. Neu aufsetzen: `docker compose down -v && docker compose up -d`.
