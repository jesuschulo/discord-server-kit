# Guía de despliegue / Deployment guide

Cómo dejar el bot funcionando 24/7 en tu PC o en un VPS barato.

## Opción A — En tu propio PC (para probar)

1. Instala Python 3.10 o superior.
2. En la carpeta del proyecto:

   ```bash
   python -m venv venv
   # Windows: venv\Scripts\activate   ·   Linux/macOS: source venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env   # y pon tu DISCORD_TOKEN dentro
   python run.py
   ```

3. El bot estará en línea mientras el PC y el programa sigan encendidos.

## Opción B — En un VPS (recomendado, 24/7)

Un VPS básico (1 vCPU / 1 GB RAM) es más que suficiente.

```bash
# En el servidor (Ubuntu/Debian)
sudo apt update && sudo apt install -y python3 python3-venv git
git clone https://github.com/[USUARIO_GITHUB]/discord-server-kit.git
cd discord-server-kit
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
nano .env   # pega tu DISCORD_TOKEN
```

### Dejarlo corriendo con systemd

Crea `/etc/systemd/system/discord-kit.service`:

```ini
[Unit]
Description=Discord Server Kit bot
After=network-online.target

[Service]
Type=simple
User=TU_USUARIO
WorkingDirectory=/ruta/a/discord-server-kit
ExecStart=/ruta/a/discord-server-kit/venv/bin/python run.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now discord-kit
sudo systemctl status discord-kit     # comprobar que está activo
journalctl -u discord-kit -f          # ver los logs en directo
```

## Notas

- **Datos del bot** (niveles y avisos): se guardan en `data/bot_data.json`.
  Haz copia de ese archivo si migras de servidor.
- **Seguridad**: el token del bot es como una contraseña. Nunca lo subas a
  GitHub ni lo compartas; si se filtra, regenéralo en el Portal de
  Desarrolladores de Discord.
- **Actualizaciones**: `git pull` y reinicia el servicio
  (`sudo systemctl restart discord-kit`).
