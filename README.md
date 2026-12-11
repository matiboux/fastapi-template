# FastAPI Template

Template project for a FastAPI web application.

Learn more about the FastAPI framework on [fastapi.tiangolo.com](https://fastapi.tiangolo.com).

The application lives in [api/](api/).


## Using this template

Rename the project with `sh scripts/init_template.sh <project-name> ["description"]`, then follow the manual steps it prints. Optionally install the hooks with `pre-commit install`.


## Getting started

### Development

Use this command to run the API locally for development:

```sh
docker compose watch
# or: docker compose up -d
```

Using `watch`, you'll benefit from file changes watching for sync & rebuild.

Use [DockerC](https://github.com/matiboux/dockerc) for shortened commands: `dockerc - @w`.

The API will be available at [http://localhost:8000](http://localhost:8000) (health check: `/health`, interactive docs: `/docs`).


### Production

Use this command to run the API locally for production:

```sh
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
# or: docker compose -f docker-compose.yml up -d
```

Use [DockerC](https://github.com/matiboux/dockerc) for shortened commands: `dockerc prod`.

The API will be available at [http://localhost:8000](http://localhost:8000).


### Tests & checks

```sh
make test-unit    # Run unit tests (Docker)
make format       # Format Python code with Ruff
make lint         # Lint Python code with Ruff and ty (Docker)
make lint-docker  # Lint Dockerfiles with hadolint
make audit        # Audit Python dependencies
make secrets      # Scan git history for secrets
make ci           # Run everything
```

Run `make help` for the full list.


## License

Copyright (c) 2026 [Matiboux](https://github.com/matiboux) ([matiboux.me](https://matiboux.me))

Licensed under the [MIT No Attribution License (MIT-0)](https://opensource.org/license/MIT-0). You can see a copy in the [LICENSE](LICENSE) file.
