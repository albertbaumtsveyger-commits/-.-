# Каркас автодайджеста

Обновление дайджеста делается через загрузку новых Excel-файлов в папку месяца.

## Структура

- `input/YYYY-MM/` - сюда загружать Excel за нужный месяц
- `templates/metrics_map.json` - правила, из какого файла/листа/ячейки брать метрику
- `scripts/build_digest.py` - разовая сборка `dist/data.json`
- `scripts/watch_and_build.py` - автосборка при появлении/замене Excel
- `dist/index.html` - HTML-презентация (читает `dist/data.json`)

## Быстрый старт

1. Создайте папку месяца, например `input/2026-04/`.
2. Сложите туда Excel-файлы из дашборда.
3. Настройте `templates/metrics_map.json` (по именам файлов, листам и ячейкам).
4. Соберите данные:

```bash
python3 scripts/build_digest.py --month 2026-04
```

5. Откройте презентацию:

```bash
python3 -m http.server 8020 --directory .
```

Далее в браузере: `http://localhost:8020/dist/`

## Автообновление при загрузке Excel

Запустите watcher:

```bash
python3 scripts/watch_and_build.py --month 2026-04
```

Скрипт отслеживает изменения в `input/2026-04/*.xlsx` и пересобирает `dist/data.json`.

## Публичная ссылка через GitHub Pages

`localhost` работает только локально. Для свободного доступа используйте GitHub Pages.

1. Инициализируйте git и создайте репозиторий на GitHub:

```bash
git init
git add .
git commit -m "Initial digest scaffold"
git branch -M main
git remote add origin <YOUR_GITHUB_REPO_URL>
git push -u origin main
```

2. В репозитории на GitHub:
- Settings -> Pages -> Build and deployment -> Source: **GitHub Actions**

3. После push в `main` workflow `.github/workflows/deploy-pages.yml`:
- соберет `dist/data.json`,
- опубликует папку `dist` в GitHub Pages.

4. Публичный URL будет:

`https://<github-username>.github.io/<repo-name>/`

### Как обновлять месяц публично

- Вариант 1 (простой): локально обновили Excel + запустили сборку + `git push`.
- Вариант 2 (без локальной сборки): запустите workflow вручную в GitHub Actions и укажите `month` (например, `2026-05`), если файлы этого месяца уже лежат в репозитории в `input/YYYY-MM/`.
