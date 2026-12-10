# CUDL Search API

## Prerequisites

1. Docker installed
2. **Make:** Used for the local dev stack and for building/pushing the image. Run `make help` to list the targets.
3. **AWS CLI:** Only needed to push images to ECR.
4. `SOLR_HOST`, `SOLR_PORT` and `API_PORT` environment variables set in shell or in `dev.env` file.

The API runs in a container, so `SOLR_HOST=localhost` would point at the API's own container rather than at Solr. Use `host.docker.internal` to reach a Solr instance published on your machine; `docker-compose.yml` maps it to the host on Linux as well as on Docker Desktop.

## Running locally

### API and Solr together

If the `manuscript-catalogue-solr` repository is checked out alongside this repository, with its `external-vol` directory created, one command builds and starts both:

```bash
make dev-up              # build and start Solr, then the API (in the background)
make dev-up ARCH=arm64   # the same, running natively on Apple Silicon
make dev-down            # stop both
```

Each project runs from its own `docker-compose.yml`. Solr reads its settings from its own repository, exactly as when you run it there. Both containers run in the background; use `docker logs -f mscat-search-api` or `docker logs -f mscat-solr` to follow their output.

| Parameter  | Default             | Description |
|------------|---------------------|-------------|
| `ARCH`     | `DOCKER_DEFAULT_PLATFORM`, else your machine's architecture | `amd64` or `arm64`. Deployed images are `amd64`; `arm64` runs faster locally on Apple Silicon. |
| `API_ENV`  | `dev.env`           | Env file for the API, e.g. `make dev-up API_ENV=staging.env`. |
| `SOLR_DIR` | `../manuscript-catalogue-solr` | Path to the manuscript-catalogue-solr checkout. |

`API_ENV` is relative to this repository.

### API only

To run just the API against a Solr instance you have started separately:

    docker compose --env-file dev.env up --build --force-recreate

### CORS for a local frontend

To allow a local frontend on `http://localhost:5173`, set `CORS_ALLOW_LOCALHOST=true` in `dev.env`. It defaults to `false`. The origin is only added when the variable is exactly `true` (case-insensitive); if it is unset or has any other value, it is left out.

## Accessing the API

The API will be available on port defined in `API_PORT`. If set to 90, it would be available at [http://localhost:90/items?q=*](http://localhost:90/items?q=*).If set to 80, it would be available at [http://localhost/items?q=*](http://localhost/items?q=*)

## Building and Pushing the Image

`make push` logs in to ECR, builds a `linux/amd64` image and pushes it with three tags:

| Tag               | Example          | Purpose |
|-------------------|------------------|---------|
| `<branch>`        | `main` | Latest image built from that branch (`/` becomes `-`). Moves with each push. Omitted on a detached `HEAD` unless you set `BRANCH`. |
| `git_<short sha>` | `git_1a2b3c4`    | The commit the image was built from. |
| `by_<user>`       | `by_an_other`      | Latest image pushed by that user, so teammates can see who pushed what. Moves with each push. |

Commit your changes before pushing: the `git_` tag records `HEAD`, not uncommitted changes in your working tree.

### Deployment settings

Each deployment has its own settings file, `<name>.env.make`, in the repository root. These files are gitignored; create one for each deployment you push to. For example, `production.env.make`:

```make
AWS_ACCOUNT_ID=<aws-account-id>
REGION=<aws-region>
IMAGE=<ecr-namespace>/<repository-name>
```

Then select it with `DEPLOY`:

```bash
make push DEPLOY=production
```

If no file exists for the name you give, `make` stops with an error rather than pushing to the wrong account. Without `DEPLOY`, `.env.make` is used if it exists.

### Commands

```bash
make push DEPLOY=production          # log in, build and push all three tags
make push DEPLOY=production FRESH=0  # the same, reusing Docker's build cache
make build DEPLOY=production         # build and tag locally without pushing
make login DEPLOY=production         # log Docker in to ECR only
```

### Parameters

Set these in a deployment file or on the command line (command-line values win).

| Parameter        | Default              | Description |
|------------------|----------------------|-------------|
| `DEPLOY`         | none                 | Name of the deployment settings file to load (`<DEPLOY>.env.make`). |
| `AWS_ACCOUNT_ID` | looked up with `aws sts get-caller-identity` | AWS account that owns the ECR repository. |
| `REGION`         | `eu-west-1`          | AWS region of the ECR repository. |
| `IMAGE`          | `mscat/solr-api` | ECR repository namespace and name. |
| `REGISTRY`       | `<AWS_ACCOUNT_ID>.dkr.ecr.<REGION>.amazonaws.com` | Full registry host. Setting this skips the account lookup. |
| `FRESH`          | `1`                  | `1` builds with `--pull --no-cache`; `0` reuses cached layers and local base images. |
| `AWS`            | `aws`                | Command used to call the AWS CLI. `make` runs commands in a non-interactive bash shell, so shell aliases and functions are not available. If you normally reach AWS through one, set this to a command that works without them. |
| `BRANCH`, `SHA`, `WHO` | current branch, short commit, `whoami` | Command line only: override the values used in the three tags. |
