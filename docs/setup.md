# Setup Guide (macOS)

## 1. Core tools

```bash
xcode-select --install

/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

brew install git node python@3.12 openjdk@21 maven postgresql@16 redis
brew install --cask visual-studio-code docker
```

After Homebrew installs `openjdk@21`, it's "keg-only" and won't be on your
PATH automatically. Link it:

```bash
sudo ln -sfn /opt/homebrew/opt/openjdk@21/libexec/openjdk.jdk /Library/Java/JavaVirtualMachines/openjdk-21.jdk
echo 'export PATH="/opt/homebrew/opt/openjdk@21/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

## 2. Global CLI tools

```bash
npm install -g @angular/cli
brew services start postgresql@16
brew services start redis
```

## 3. Verify

```bash
node -v && npm -v && python3 --version && java -version && mvn -version && psql --version && git --version
```

## 4. Database setup

```bash
createdb rinl_db
psql rinl_db -c "CREATE USER rinl_user WITH PASSWORD 'rinl_pass';"
psql rinl_db -c "GRANT ALL PRIVILEGES ON DATABASE rinl_db TO rinl_user;"
psql rinl_db -c "ALTER DATABASE rinl_db OWNER TO rinl_user;"
```

## 5. VS Code extensions

Install from the Extensions panel:
- Python (Microsoft) + Pylance
- Angular Language Service
- ESLint, Prettier
- Extension Pack for Java
- Docker
- Thunder Client (or any REST client, for testing endpoints directly)

## 6. Per-service environment files

Every service has a `.env.example` — copy it to `.env` and fill in real
values before running:

```bash
cp services/auth-service/.env.example services/auth-service/.env
cp services/tracking-service/.env.example services/tracking-service/.env
cp .env.example .env   # for docker-compose
```

`JWT_SECRET_KEY` must be IDENTICAL across `auth-service`, `tracking-service`,
and `inventory-service` (the inventory service reads it from the
`JWT_SECRET_KEY` environment variable, mapped to `jwt.secret` in
`application.yml`). Generate one with:

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

## 7. Get the dataset

Download from Kaggle:
https://www.kaggle.com/datasets/datasetengineer/logistics-and-supply-chain-dataset

Place the CSV at `data/raw/logistics_dataset.csv`, then run:

```bash
pip install -r data/requirements.txt --break-system-packages
python3 data/seed.py --csv data/raw/logistics_dataset.csv
```

No Kaggle account handy? Run `python3 data/seed.py --synthetic` instead —
it generates a realistic fake dataset with the same column shape so you're
never blocked while building.
