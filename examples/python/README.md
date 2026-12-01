# Python example

This example uses only the Python standard library and calls the hosted HTTP API.

```sh
python main.py
python -m unittest
```

The client keeps `numeric_id` as the exact decimal string returned by the API. It does not retry generation requests automatically.
