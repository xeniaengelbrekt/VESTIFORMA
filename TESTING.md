# VESTIFORMA automated checks

## Core tests

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
python -m pytest -q
```

The core suite exercises parsing, coordinate/event handling, geometry, rendering/export helpers and project archive validation. These are automated function-level tests, not browser UI tests.

## Windows smoke test

1. Run `start_windows.bat` and wait for Streamlit to open.
2. Load an image and a CSV/XLSX file; verify the detected columns and available modalities.
3. Create manual points and a polygon; export and re-import the annotations.
4. Open **PROJECT FILE**, save a `.gazemedia` archive, refresh the browser, then reopen the archive.
5. Confirm the image, table, annotation metadata and current workspace step are restored.
6. Change the image and confirm the annotation-image integrity warning is still enforced.
7. Create a composition and export a PNG/GIF/WAV where the selected source data supports it.

Record OS, Python version, browser, test file names, and any errors. Do not treat this manual checklist as passed until run on the target Windows installation.

## Дополнительные проверки версии 1.4

Новый набор `tests/test_regions.py` проверяет отрисовку ручных областей как отдельного геометрического слоя, в том числе в составе композиции. `tests/test_project_io.py` дополнен проверками повторяющихся имён файлов и небезопасных путей внутри архива проекта.
