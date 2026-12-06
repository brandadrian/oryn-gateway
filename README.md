# oryn-gateway

Öffentliche Docker-Apps auf einem Windows-Rechner hosten, mit **Traefik** als Reverse Proxy und automatischem HTTPS (Let's Encrypt).

## Inhalt

- [System Context](#system-context)
- [Struktur](#struktur)
- [Voraussetzungen](#voraussetzungen)
- [Quickstart](#quickstart)
- [Dokumentation](#dokumentation)

## System Context

```mermaid
flowchart LR
    user([Benutzer / Browser])
    le[Let's Encrypt]

    subgraph ionos[IONOS]
        dns["DNS<br/>CNAME *.oryn →<br/>brandadrian.internet-box.ch"]
    end

    subgraph home[Zuhause]
        router["Router<br/>Port-Forwarding 80/443"]
        subgraph pc[Windows-PC]
            fw[Windows-Firewall]
            ollama[(Ollama nativ · GPU · nur intern)]
            subgraph docker["Docker Desktop · Netzwerk: proxy"]
                traefik[Traefik<br/>Reverse Proxy]
                whoami[whoami]
                website[website]
                gw["oryn-ai-portal (eigenes Repo)<br/>API · Monitoring · Open WebUI"]
                swl[Shopware-Launcher]
                sw[(sw-* Instanzen)]
                app[weitere Apps]
            end
        end
        nas[(Synology-NAS<br/>192.168.1.120 · DSM :5001)]
    end

    user -- "1. app.oryn.brandadrian.com?" --> dns
    user -- "2. HTTPS :443" --> router
    router --> fw --> traefik
    traefik -- "Host-Regel (Labels)" --> whoami
    traefik --> website
    traefik -- "*.oryn.brandadrian.com" --> gw
    gw --> ollama
    traefik --> swl
    swl -- "Docker-API" --> sw
    traefik --> sw
    traefik --> app
    traefik -- "File-Provider<br/>traefik/dynamic/" --> nas
    le -- "HTTP-Challenge :80" --> router
    traefik -. "Zertifikat anfordern" .-> le
```

## Struktur

```
docker-compose.yml  Traefik (Projekt oryn-gateway), Zertifikate in traefik/letsencrypt/
traefik/dynamic/    Routen zu Geräten ausserhalb von Docker (z.B. nas.yml)
whoami/    Beispiel-App (zeigt Request-Infos)
website/   Beispiel-App (statische HTML-Seite mit nginx)
shopware-launcher/  Web-App zum Starten von Shopware-Instanzen (dockware)
shopware-launcher-dotnet/  dasselbe in ASP.NET Core 10 (nur eine Variante laufen lassen)
portainer/ Nur Linux-PC: Portainer CE (Docker-Web-UI), https://localhost:9443, nur lokal
docs/      Detail-Dokumentation
```

Die LLM-API von aussen (API-Key, eigene Modelle, Monitoring) und Open WebUI liegen im eigenen Repo [oryn-ai-portal](https://github.com/brandadrian/oryn-ai-portal)
und hängt wie die Apps hier am Docker-Netz `proxy`.

## Voraussetzungen

- Windows mit Docker Desktop (WSL2)
- Domain `brandadrian.com` bei IONOS
- Swisscom Internet-Box mit DynDNS-Name `brandadrian.internet-box.ch`
- Echte öffentliche IPv4 (kein DS-Lite, sonst funktioniert Port-Forwarding nicht)

## Quickstart

1. **DNS:** IONOS-CNAME `*.oryn` → `brandadrian.internet-box.ch` → [docs/dns-ionos.md](docs/dns-ionos.md)
2. **Router:** feste IP `192.168.1.117`, Portweiterleitung 80/443 → [docs/router-swisscom.md](docs/router-swisscom.md)
3. **DynDNS:** in der Internet-Box aktiv → [docs/dyndns.md](docs/dyndns.md)
4. **Windows-Firewall** 80/443 öffnen → [docs/windows-docker.md](docs/windows-docker.md)
5. **Starten:**

```bash
docker network create proxy        # einmalig, vor dem ersten Start!

docker compose up -d               # Traefik, im Hauptordner
cd whoami && docker compose up -d
cd ../website && docker compose up -d
```

6. **Testen:** Handy ohne WLAN → https://website.oryn.brandadrian.com, lokal → https://website.localhost

Nach Änderungen an Labels immer: `docker compose up -d --force-recreate`

## Dokumentation

| Thema | Datei |
|-------|-------|
| IONOS DNS | [docs/dns-ionos.md](docs/dns-ionos.md) |
| Router / Portweiterleitung | [docs/router-swisscom.md](docs/router-swisscom.md) |
| DynDNS | [docs/dyndns.md](docs/dyndns.md) |
| Firewall, Docker-Netzwerk, Konfiguration, Starten, Testen | [docs/windows-docker.md](docs/windows-docker.md) |
| Lokal testen (`*.localhost`) | [docs/lokal-testen.md](docs/lokal-testen.md) |
| Neue App hinzufügen | [docs/neue-app.md](docs/neue-app.md) |
| Geräte ausserhalb von Docker (Synology-NAS) | [docs/externe-geraete.md](docs/externe-geraete.md) |
| LLM-API von aussen, Modelle, Monitoring, Open WebUI | Repo [oryn-ai-portal](https://github.com/brandadrian/oryn-ai-portal) |
| Shopware-Launcher | [docs/shopware-launcher.md](docs/shopware-launcher.md) |
| Shopware-Launcher (.NET) | [docs/shopware-launcher-dotnet.md](docs/shopware-launcher-dotnet.md) |
| Portainer (Linux, Docker-Web-UI) | [portainer/README.md](portainer/README.md) |
| Troubleshooting | [docs/troubleshooting.md](docs/troubleshooting.md) |
