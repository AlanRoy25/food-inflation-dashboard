# Food Inflation Dashboard

![CI](https://github.com/AlanRoy25/food-inflation-dashboard/actions/workflows/ci.yml/badge.svg)

An interactive dashboard tracking global food commodity prices, geopolitical risk and country-level inflation from 2000 to 2026. Built with Python and Streamlit, packaged with Docker, and tested automatically with GitHub Actions.

![Dashboard screenshot](docs/dashboard.png)

## Tech stack

- **App:** Python, Streamlit, Plotly, pandas
- **Container:** Docker (non-root user, health check, layer caching)
- **CI:** GitHub Actions (automated test, image build, container health check)
- **Environment:** Ubuntu Linux (WSL), Git

## Run it with Docker

```bash
docker build -t food-inflation-dashboard .
docker run -d -p 8501:8501 --restart unless-stopped --name dashboard food-inflation-dashboard
```

Then open http://localhost:8501

## Run it without Docker

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## How the CI pipeline works

On every push to `main` and every pull request:

1. **Test:** installs the packages and runs a smoke test that loads the app and fails on any error.
2. **Docker:** builds the image, starts a container and checks the health endpoint responds. Runs only if the tests pass.

Broken code is caught before it reaches `main`.

## Project structure

```
.
├── app.py                    # Streamlit dashboard
├── data/cleaned/             # Cleaned datasets used by the app
├── tests/test_app.py         # Smoke test
├── Dockerfile                # Container build steps
├── .dockerignore             # Files kept out of the image
├── requirements.txt          # Pinned Python packages
└── .github/workflows/ci.yml  # CI pipeline
```

## Data sources

- [FAO Food Price Index](https://www.fao.org/worldfoodsituation/foodpricesindex/en/)
- [FAOSTAT Consumer Price Indices](https://www.fao.org/faostat/en/)
- [World Bank inflation data](https://data.worldbank.org/indicator/FP.CPI.TOTL.ZG) / [Our World in Data](https://ourworldindata.org/grapher/inflation-of-consumer-prices)
- [Caldara and Iacoviello Geopolitical Risk Index](https://www.matteoiacoviello.com/gpr.htm)

## Known limitations

- Country-level figures currently show overall consumer price inflation, not food-specific inflation. A fix is planned.

## Roadmap

- [x] Containerise with Docker
- [x] CI pipeline with GitHub Actions
- [ ] Push the image to Amazon ECR
- [ ] Provision AWS infrastructure with Terraform
- [ ] Deploy on AWS ECS Fargate
- [ ] Monitoring and alerts with CloudWatch
