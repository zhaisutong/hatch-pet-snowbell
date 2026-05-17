# Contributing

Thanks for considering a contribution to Snowbell.

## Development

```powershell
pip install -r requirements.txt
python snowbell_app.py
```

Before opening a pull request, please run:

```powershell
python -B -m py_compile .\snowbell_app.py .\desktop_pet_ime.py .\desktop_pet.py .\preview_actions.py .\debug_focus.py
```

## Pull Requests

- Keep changes focused.
- Avoid committing `build/`, `dist/`, zip files, screenshots, or local cache files.
- If you change sprite resources, update `pet_request.json` and include a short note about the animation change.
- Prefer small, readable UI changes over broad rewrites.
