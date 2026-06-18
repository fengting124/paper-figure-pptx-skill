# Contributing

Contributions are welcome when they improve the skill's reliability, portability, or reconstruction quality.

## Scope

Good contributions include:

- clearer reconstruction rules;
- better validation workflows;
- safer crop and transparency policies;
- cross-platform renderer configuration;
- small deterministic helper scripts;
- documentation fixes.

Avoid committing private reconstruction outputs, user reference images, generated crop assets, or local configuration files.

## Development Workflow

1. Create a feature branch.
2. Keep changes focused.
3. Run validation:

```powershell
python scripts/validate_skill.py .
```

4. If changing reconstruction rules, test them on a representative non-private figure.
5. Open a pull request that explains the problem, the rule change, and the validation used.

## Style

- Keep `SKILL.md` procedural and concise.
- Prefer imperative instructions.
- Keep local environment paths in examples or `config.example.json`, not hard-coded private paths.
- Do not add large generated assets to the repository.

