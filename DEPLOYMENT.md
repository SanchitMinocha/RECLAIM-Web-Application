# VM deployment

The Contabo VM runs the `master` checkout in `/opt/reclaim` as the `reclaim` system user. Gunicorn listens on `127.0.0.1:8000`; Nginx serves static assets and proxies the application on `127.0.0.1:8080`. Neither service is publicly exposed. For private access from a machine with the VM SSH key:

```sh
ssh -L 8080:127.0.0.1:8080 root@185.176.229.207
```

Visit `http://localhost:8080/` while the tunnel is open. The VM's `/etc/reclaim/app.env` holds the secret key and environment settings; do not commit it. The database, virtual environment, global datasets, map data, and sample inputs are outside Git tracking and must be retained separately. Back up the database and irreplaceable files before updates.

## Updates

After testing and pushing `master`, SSH to the VM and run:

```sh
cd /opt/reclaim
sudo -u reclaim git pull --ff-only origin master
sudo /opt/reclaim/.reclaim_webapp_env/bin/pip install -r requirements.txt
set -a; . /etc/reclaim/app.env; set +a
sudo --preserve-env=DJANGO_DEBUG,DJANGO_SECRET_KEY,DJANGO_ALLOWED_HOSTS,DJANGO_HTTPS_ENABLED,DJANGO_CSRF_TRUSTED_ORIGINS,DJANGO_HSTS_SECONDS -u reclaim /opt/reclaim/.reclaim_webapp_env/bin/python manage.py migrate --noinput
sudo --preserve-env=DJANGO_DEBUG,DJANGO_SECRET_KEY,DJANGO_ALLOWED_HOSTS,DJANGO_HTTPS_ENABLED,DJANGO_CSRF_TRUSTED_ORIGINS,DJANGO_HSTS_SECONDS -u reclaim /opt/reclaim/.reclaim_webapp_env/bin/python manage.py collectstatic --noinput
sudo systemctl restart reclaim
sudo systemctl status reclaim --no-pager
```

Run these commands as root (the environment file is not world-readable). Git pulls do not update ignored data. Verify the service and a representative inference after updates.

## Future HTTPS configuration

Public exposure requires a security review, approved hostname, DNS and a certificate. Set `DJANGO_ALLOWED_HOSTS` to the approved hostname, `DJANGO_CSRF_TRUSTED_ORIGINS` to its `https://` origin, and `DJANGO_HTTPS_ENABLED=true` in `/etc/reclaim/app.env`. Configure Nginx to terminate HTTPS and overwrite `X-Forwarded-Proto` from its own connection scheme before restarting the app. Only trust this header when Gunicorn is reachable exclusively through that trusted proxy. `DJANGO_HSTS_SECONDS` is optional and defaults to zero; enable HSTS only when HTTPS is confirmed permanent. Run Django's deployment checks with the actual environment and verify secure cookies, redirect behavior, upload limits, backups, resource limits, and application security before opening access. No domain or certificate is provisioned by this configuration.
