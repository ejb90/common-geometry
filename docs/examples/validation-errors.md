# Validation and capability errors

Invalid dimensions and malformed operations fail while authoring. Valid recipes using an
unsupported backend operation fail explicitly instead of being approximated.

```python
--8<-- "examples/validation_errors.py"
```
