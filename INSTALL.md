# Installing humanoid-crud

This package is **not yet published to PyPI** — `pip install humanoid-crud`
won't work globally until it's uploaded there. Here's how to install it
right now, and how to actually publish it later if you want the real
`pip install humanoid-crud` to work for anyone.

## Option A — install locally from this folder (works right now)

From inside this `humanoid_crud_pkg/` folder:

```bash
pip install .
```

Or, if you're actively developing the package and want code changes to take
effect immediately without reinstalling:

```bash
pip install -e .
```

Either way, this is then available in any Python file in that environment:

```python
import humanoid_crud
humanoid_crud.register(MyModel)
```

## Option B — install from the prebuilt wheel

A wheel is already built in `dist/humanoid_crud-0.1.0-py3-none-any.whl`.
You can copy just that one file to another machine/project and install it
directly, no source code needed:

```bash
pip install humanoid_crud-0.1.0-py3-none-any.whl
```

This was tested by installing it into a completely fresh virtual
environment and running full CRUD against it — it works.

## Option C — publish to PyPI for real (so `pip install humanoid-crud` works for everyone)

This is the actual path to make the command from your original question
work exactly as typed, for you or anyone else, anywhere:

1. **Pick a name that's actually free on PyPI.** `humanoid-crud` may
   already be taken — check at https://pypi.org/project/humanoid-crud/
   before going further. If taken, you'll need a different name (PyPI names
   are global and first-come).
2. Create a PyPI account: https://pypi.org/account/register/
3. Create an API token under Account Settings → API tokens.
4. Install the upload tool:
   ```bash
   pip install twine
   ```
5. Build fresh artifacts (if you've changed anything):
   ```bash
   python -m build
   ```
6. Upload:
   ```bash
   twine upload dist/*
   ```
   It'll prompt for a username (use `__token__`) and password (paste your
   API token).
7. Once that succeeds, **anyone** can run:
   ```bash
   pip install humanoid-crud
   ```
   and it'll work — pulling from the real PyPI index, no local files needed.

### Before publishing, you should also:
- Update the `authors` field in `pyproject.toml` with your real name/email.
- Update the `Homepage`/`Repository` URLs in `pyproject.toml` if you put
  this in a real GitHub repo.
- Consider testing on **TestPyPI** first (https://test.pypi.org) — it's a
  sandbox copy of PyPI made exactly for trying out the upload process before
  doing it for real.
