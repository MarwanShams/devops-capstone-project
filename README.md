# Customer Accounts Microservice — DevOps Capstone Project

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![CI Build](https://github.com/MarwanShams/devops-capstone-project/actions/workflows/ci-build.yaml/badge.svg?branch=main)](https://github.com/MarwanShams/devops-capstone-project/actions/workflows/ci-build.yaml)
[![Python 3.9](https://img.shields.io/badge/Python-3.9-green.svg)](https://shields.io/)

This project extends the official IBM starter code for [**IBM-CD0285EN-SkillsNetwork DevOps Capstone Project**](https://www.coursera.org/learn/devops-capstone-project?specialization=devops-and-software-engineering) which is part of the [**IBM DevOps and Software Engineering Professional Certificate**](https://www.coursera.org/professional-certificates/devops-and-software-engineering)

## Project overview

This Flask microservice manages customer accounts using REST endpoints. It
uses the IBM starter's data model, with automated route tests, GitHub Actions,
Talisman security headers, CORS, a Docker image, Kubernetes manifests and a
Tekton delivery pipeline.

| Method | Endpoint | Result |
|---|---|---|
| GET | / | API metadata |
| GET | /health | Health status |
| POST | /accounts | 201 Created |
| GET | /accounts | 200 OK; optional name filter |
| GET | /accounts/{id} | 200 OK or 404 |
| PUT | /accounts/{id} | 200 OK or 404 |
| DELETE | /accounts/{id} | 204 No Content |

The application uses PostgreSQL in the course environment. Automated unit
tests may use a separate disposable SQLite database. Never run the supplied
tests against real customer data; the tests clear their test table.

HTTPS is required by default. Only set FORCE_HTTPS=false inside a local
isolated course lab, not on an Internet-facing service. The lab CORS policy
does not provide authentication or authorization. For a real deployment,
review all security settings and upgrade the legacy lab dependencies.

## Development Environment

These labs are designed to be executed in the IBM Developer Skills Network Cloud IDE with OpenShift. Please use the links provided in the Coursera Capstone project to access the lab environment.

Once you are in the lab environment, you can initialize it with `bin/setup.sh` by sourcing it. (*Note: DO NOT run this program as a bash script. It sets environment variable and so must be sourced*):

```bash
source bin/setup.sh
```

This will install Python 3.9, make it the default, modify the bash prompt, create a Python virtual environment and activate it.

After sourcing it you prompt should look like this:

```bash
(venv) theia:project$
```

## Useful commands

Under normal circumstances you should not have to run these commands. They are performed automatically at setup but may be useful when things go wrong:

### Activate the Python 3.9 virtual environment

You can activate the Python 3.9 environment with:

```bash
source ~/venv/bin/activate
```

### Installing Python dependencies

These dependencies are installed as part of the setup process but should you need to install them again, first make sure that the Python 3.9 virtual environment is activated and then use the `make install` command:

```bash
make install
```

### Starting the Postgres Docker container

The labs use Postgres running in a Docker container. If for some reason the service is not available you can start it with:

```bash
make db
```

You can use the `docker ps` command to make sure that postgres is up and running.

## Project layout

The code for the microservice is contained in the `service` package. All of the test are in the `tests` folder. The code follows the **Model-View-Controller** pattern with all of the database code and business logic in the model (`models.py`), and all of the RESTful routing on the controller (`routes.py`).

```text
├── service         <- microservice package
│   ├── common/     <- common log and error handlers
│   ├── config.py   <- Flask configuration object
│   ├── models.py   <- code for the persistent model
│   └── routes.py   <- code for the REST API routes
├── setup.cfg       <- tools setup config
└── tests                       <- folder for all of the tests
    ├── factories.py            <- test factories
    ├── test_cli_commands.py    <- CLI tests
    ├── test_models.py          <- model unit tests
    └── test_routes.py          <- route unit tests
```

## Data Model

The Account model contains the following fields:

| Name | Type | Optional |
|------|------|----------|
| id | Integer| False |
| name | String(64) | False |
| email | String(64) | False |
| address | String(256) | False |
| phone_number | String(32) | True |
| date_joined | Date | False |

## Implemented functionality

The READ, UPDATE, DELETE and LIST endpoints extend the original CREATE
endpoint. The tests exercise successful requests, missing records, malformed
payloads, validation, security headers and cross-origin responses.

## Verification

Run from the project directory, using a **disposable** test database:

```bash
DATABASE_URI=sqlite:///:memory: FORCE_HTTPS=false nosetests
flake8 . --count --max-complexity=10 --max-line-length=127 --statistics
```

The CI badge shows the actual GitHub Actions status; it only becomes passing
after a successful workflow run. The Docker and Tekton configurations are
intended for the dedicated Skills Network lab and require its registry,
namespace, installed tasks and database resources.

## Local Kubernetes Development

This repo can also be used for local Kubernetes development. It is not advised that you run these commands in the Cloud IDE environment. The purpose of these commands are to simulate the Cloud IDE environment locally on your computer. 

At a minimum, you will need [Docker Desktop](https://www.docker.com/products/docker-desktop) installed on your computer. For the full development environment, you will also need [Visual Studio Code](https://code.visualstudio.com) with the [Remote Containers](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers) extension from the Visual Studio Marketplace. All of these can be installed manually by clicking on the links above or you can use a package manager like **Homebrew** on Mac of **Chocolatey** on Windows.

Please only use these commands for working stand-alone on your own computer with the VSCode Remote Container environment provided.

1. Bring up a local K3D Kubernetes cluster

    ```bash
    $ make cluster
    ```

2. Install Tekton

    ```bash
    $ make tekton
    ```

3. Install the ClusterTasks that the Cloud IDE has

    ```bash
    $ make clustertasks
    ```

You can now perform Tekton development locally, just like in the Cloud IDE lab environment.

## Author

[John Rofrano](https://www.coursera.org/instructor/johnrofrano), Senior Technical Staff Member, DevOps Champion, @ IBM Research, and Instructor @ Coursera

## License

Licensed under the Apache License. See [LICENSE](LICENSE)

## <h3 align="center"> © IBM Corporation 2022. All rights reserved. <h3/>
