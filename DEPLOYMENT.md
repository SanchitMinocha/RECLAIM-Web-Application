# VM deployment

The Contabo VM runs the `master` checkout in `/opt/reclaim` as the `reclaim` system user. The public site is `https://reclaim.saswe.net`. Nginx terminates HTTPS on ports 80/443 and proxies to Gunicorn on `127.0.0.1:8000`; the firewall also permits SSH on port 22. Nginx serves static files, limits request size and estimator traffic, and retains a localhost-only listener on port 8080. For SSH access from a machine with the VM SSH key:

```sh
ssh -L 8080:127.0.0.1:8080 root@185.176.229.207
```

The public hostname is required for normal HTTPS use; with HTTPS enforcement enabled, the localhost listener is not a substitute for the public site. The VM's `/etc/reclaim/app.env` holds the secret key and environment settings; do not commit it. The database, virtual environment, global datasets, map data, and sample inputs are outside Git tracking and must be retained separately. Back up the database and irreplaceable files before updates.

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

## HTTPS configuration

The public Nginx configuration is `/etc/nginx/sites-available/reclaim-acme`; the proxy snippet and rate limits are in `/etc/nginx/snippets/reclaim-proxy.conf` and `/etc/nginx/conf.d/reclaim-limits.conf`. `/etc/reclaim/app.env` sets the approved hostname, trusted CSRF origin, secure cookies, HTTPS redirect, and HSTS. Gunicorn must remain reachable only through the trusted proxy, which sets `X-Forwarded-Proto` from its own connection scheme. Certbot uses the webroot at `/var/www/letsencrypt`, with `certbot.timer` scheduling renewals and a deploy hook reloading Nginx after renewal. The certificate account has no notification email configured. Inspect `systemctl status certbot.timer` and `certbot certificates` when maintaining the deployment.

## CARTO basemap

CARTO's Positron basemap requires a CARTO Basemaps API key. Add `CARTO_BASEMAPS_API_KEY=...` to `/etc/reclaim/app.env` and restart `reclaim.service` to enable the layer. Without a key, the Positron option is hidden and the other basemaps remain available. The key is included in browser tile requests, so it is visible to users; apply appropriate domain and usage restrictions in the CARTO dashboard. The key must not be committed to Git. Check CARTO's current usage terms and quotas for the deployment.
