# scripts

## Реализовано

- **`validate.py`** — валидация `club.yaml` по `club.schema.json`

```powershell
# [PowerShell]
pip install -r requirements-dev.txt
python scripts/validate.py club.example.yaml
pytest tests/test_validate.py
```

Exit 0 = valid, 1 = schema errors, 2 = missing PyYAML/jsonschema.

## Планируется (v1)

- `setup`
- `seed`
- `test`
- `launch`
- `backup`
- `restore`

Переиспользовать runbooks Site/Ruza там, где возможно.
