# lab01-agents: рівні ізоляції транзакцій SQL (варіант 10)

- `manual-agent/` — власний агент (Observe, Reason, Act, Evaluate) без framework
- `adk-agent/` — той самий агент на Google ADK
- `experiment/` — 5 запитів і скрипти порівняння трьох систем

## 1. Середовище (один раз)

PowerShell від адміністратора, потім перезавантаження:

    wsl --install -d Ubuntu

VS Code для Windows + розширення **WSL**. Далі все в терміналі Ubuntu:

    sudo apt update && sudo apt install -y git unzip curl
    curl -LsSf https://astral.sh/uv/install.sh | sh
    source ~/.local/bin/env
    uv python install 3.12
    uv tool install google-agents-cli

Версії для звіту (знімок):

    lsb_release -a; uv --version; agents-cli --version; git --version; code --version
    (cd ~/lab01-agents/manual-agent && uv run python --version)   # після розпакування
    wsl --version                                                 # у PowerShell

## 2. Розпакування і ключ

    cp /mnt/c/Users/<ім'я_Windows>/Downloads/lab01-agents.zip ~/
    cd ~ && unzip lab01-agents.zip && cd lab01-agents
    cp manual-agent/.env.example manual-agent/.env
    cp adk-agent/.env.example adk-agent/.env
    code .

Ключ: https://aistudio.google.com/apikey. Вставте його в обидва `.env` у `GEMINI_API_KEY`.

    git init -b main
    git check-ignore -v manual-agent/.env adk-agent/.env   # обидва мають показати правило

## 3. Власний агент

    cd ~/lab01-agents/manual-agent
    uv sync
    uv run pytest -q                    # 20 passed, ключ не потрібен
    uv run python demo_failures.py      # дві відмови, ключ не потрібен

З ключем:

    uv run python main.py "Які аномалії допускають Read Committed, Repeatable Read і Serializable?"
    uv run python main.py "Які аномалії допускають Read Committed, Repeatable Read і Serializable?" --mode oneshot
    uv run python main.py "Порівняй Read Committed, Repeatable Read і Serializable" --max-steps 2   # max_steps
    uv run python main.py "Яку аномалію допускає Repeatable Read? Поясни цю аномалію."             # обидві дії

Трасування: `manual-agent/traces/*.json`.

## 4. ADK-агент

    cd ~/lab01-agents/adk-agent
    agents-cli install
    agents-cli playground               # http://localhost:8080, виберіть app; Ctrl+C щоб зупинити

Чотири перевірки (запити — пропозиція, звірте з таблицею 5.2 МВ):

1. Яка сьогодні погода в Києві?  (без інструмента)
2. Що таке phantom read?  (lookup_anomaly)
3. Що таке snapshot isolation?  (NOT_FOUND)
4. Порівняй Read Committed, Repeatable Read і Serializable.

Далі:

    agents-cli run "Що таке phantom read?"
    agents-cli lint
    uv run pytest tests/unit            # 3 passed, ключ не потрібен
    uv run pytest tests/integration     # з ключем, витрачає квоту; порт 8000 має бути вільний

## 5. Експеримент

    cd ~/lab01-agents/manual-agent && uv run python ../experiment/run_experiment.py
    cd ~/lab01-agents/adk-agent && uv run python ../experiment/run_experiment_adk.py

Для відтворюваності (крок 19) додайте `--repeats 3`; якщо впираєтесь у ліміт запитів, `--pause 20`.
Результати: `experiment/results_manual.json`, `experiment/results_adk.json`.
Якщо в рядку є `error` або `stop_reason: api_error`, перезапустіть: це не відповідь моделі.

## 6. GitHub

Створіть на github.com порожній репозиторій `lab01-agents`, потім:

    cd ~/lab01-agents
    git add .
    git status                          # .env і .venv тут бути не повинно
    git commit -m "Lab 01: manual agent loop and ADK agent"
    git remote add origin https://github.com/<логін>/lab01-agents.git
    git push -u origin main

Замість пароля GitHub просить token (або увійдіть через вікно, яке відкриє VS Code).

ZIP без секретів:

    git archive --format=zip -o ~/lab01-agents-submit.zip HEAD

## Якщо щось не працює

| Симптом | Що робити |
|---|---|
| `Немає GEMINI_API_KEY` | перевірте файл `.env` у теці проєкту |
| помилка 429 | ліміт безкоштовного рівня: зачекайте, збільште `--pause` |
| помилка 404 про модель | змініть `GEMINI_MODEL` в `.env` на доступну у вашому AI Studio |
| Playground вимагає Google Cloud | у `adk-agent/.env` не має бути `GOOGLE_GENAI_USE_ENTERPRISE` і `GOOGLE_CLOUD_PROJECT` |
| порт 8080 зайнятий | `lsof -i :8080`, потім `kill <PID>` |
