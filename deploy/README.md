# Despliegue: ejecutar el vigilante cada 6 horas

Elige UNA opción.

## systemd timer (Linux)

```bash
mkdir -p ~/.config/systemd/user ~/.local/share/cazaofertas
cp deploy/cazaofertas.service deploy/cazaofertas.timer ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now cazaofertas.timer
systemctl --user list-timers | grep cazaofertas      # próxima ejecución
journalctl --user -u cazaofertas.service -n 30       # resultado de la última
```

Ajusta `WorkingDirectory` si clonaste el repositorio en otra ruta.

## cron

```cron
0 */6 * * * cd $HOME/cazaofertas-ia && PYTHONPATH=src python3 -m cazaofertas --estado $HOME/.cazaofertas.json >> $HOME/.cazaofertas.log 2>&1
```

## GitHub Actions (sin servidor propio)

Copia `deploy/vigilante.yml.ejemplo` a `.github/workflows/vigilante.yml` en tu repositorio. El estado se
guarda en la caché de Actions. Si usas `--ntfy`, guarda el tema como *secret* (nunca en el código).

## Buenas maneras

Con tiendas reales: respeta `robots.txt` y los términos de uso, no hagas más peticiones de las necesarias
(cada 6 h es razonable; cada segundo es un ataque), identifícate con un `User-Agent` honesto y cachea.
