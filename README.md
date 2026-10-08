# CUDL Search API

## Prerequisites

1. Docker installed
2. `SOLR_HOST`, `SOLR_PORT` and `API_PORT` environment variables set in shell or in `.env` file.

## Running locally

    docker compose --env-file .env up --build --force-recreate

### With a local Solr

To run the API alongside a local Solr from [manuscript-catalogue-solr](../manuscript-catalogue-solr) (checked out as a sibling of this repo, with its `external-vol` directory created):

    docker compose -f docker-compose.local-search.yml --env-file .env up --build --force-recreate

To allow a local frontend on `http://localhost:5173`, set `CORS_ALLOW_LOCALHOST=true` in `.env`. It defaults to `false`. The origin is only added when the variable is exactly `true` (case-insensitive); if it is unset or has any other value, it is left out.

## Accessing the API

The API will be available on port defined in `API_PORT`. If set to 90, it would be available at [http://localhost:90/items?q=*](http://localhost:90/items?q=*).If set to 80, it would be available at [http://localhost/items?q=*](http://localhost/items?q=*)
