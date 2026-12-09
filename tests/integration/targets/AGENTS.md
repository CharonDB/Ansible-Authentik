# Integration targets

- Name role directories after the module with underscores, such as
  `admin_file`. Put the role entry point in `tasks/main.yml`.
- Use a development Authentik instance and exercise the collection module
  through its fully qualified name. Use connection inputs from the existing
  integration configuration or environment variables.
- Use unique resource names. Snapshot shared settings before changes and
  restore them in an `always` block. Verify cleanup where the test mutates
  global state.
- For check mode, assert both the predicted change and the state read back
  from Authentik. Repeat operations to verify idempotence.
- From the collection root, run
  `.venv/bin/ansible-test integration <target> --local --python-interpreter "$PWD/.venv/bin/python"`.
