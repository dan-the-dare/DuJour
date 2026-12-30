# DuJour

 "It's the soup of the day."

DuJour is a Django web app designed to collect lunch orders around the office.


## Tech Stack

* [Django 6.1.4](https://docs.djangoproject.com/en/6.1/)
* [Python 3.13](https://docs.python.org/3.13/)
* [nginx](https://nginx.org/en/docs/)
* [SQLite](https://www.sqlite.org/docs.html)

See [Pipfile](Pipfile) for direct dependencies and [Pipfile.lock](Pipfile.lock) for all resolved versions.

## Local development

1. Install Python 3.13 and Pipenv.
2. From the repository root, run `pipenv install --deploy` to create the virtual environment and install the locked dependencies.
3. Enable debug mode in your current shell with `export DJANGO_DEBUG=1` on macOS or Linux, or `$env:DJANGO_DEBUG = "1"` in PowerShell.
4. Set up the SQLite database with `pipenv run python manage.py migrate`.
5. Start the server with `pipenv run python manage.py runserver`.

If you need to build `pymssql` from source on Ubuntu, install the development headers with `sudo apt-get install python3-dev freetds-dev`.

The temporary Pillow Git pin builds from source and requires Git, a C compiler, and the JPEG and zlib development headers. On Ubuntu, install `libjpeg-dev` and `zlib1g-dev`. See [Pillow’s build instructions](https://pillow.readthedocs.io/en/latest/installation/building-from-source.html) for other platforms.

In production, leave debug mode off and set `DJANGO_SECRET_KEY` and `DJANGO_ALLOWED_HOSTS`. Set `DJANGO_HTTPS=1` if served over HTTPS.

## Running tests

With debug mode enabled in your shell, run `pipenv run python manage.py test`.

Tests also run in [GitHub Actions](.github/workflows/ci.yml).
