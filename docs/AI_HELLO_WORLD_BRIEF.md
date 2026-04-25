# AI Hello World Flow Test

## Purpose

This is a minimal test branch to verify the workflow:

1. ChatGPT creates a GitHub branch and writes the initial design brief.
2. Codex checks out the branch and reads this brief.
3. Codex implements a tiny Hello World change.
4. The user pushes the result.
5. ChatGPT reviews the pull request.

## Task for Codex Worker

Please implement a very small, safe Hello World example in this repository.

### Required output

Create the following file:

```text
experiments/hello_world/hello_world.py
```

The file should contain a tiny Python script with:

- a `main()` function
- a clear `print("Hello, KabuScope AI flow!")`
- the standard Python entrypoint guard:

```python
if __name__ == "__main__":
    main()
```

Also create:

```text
experiments/hello_world/README.md
```

The README should explain:

- this is a test of the ChatGPT -> GitHub -> Codex -> PR review workflow
- how to run the script

## Constraints

- Do not modify existing app files.
- Do not change dependencies.
- Do not touch Streamlit or yfinance logic.
- Keep the change intentionally tiny.
- If unsure, stop and report the uncertainty instead of expanding scope.

## Acceptance Criteria

The task is complete when:

- `experiments/hello_world/hello_world.py` exists
- `experiments/hello_world/README.md` exists
- running `python experiments/hello_world/hello_world.py` prints:

```text
Hello, KabuScope AI flow!
```

## Review Focus for ChatGPT

When reviewing the PR, ChatGPT should check:

- whether Codex followed this brief
- whether the scope remained tiny
- whether existing app files were untouched
- whether the run command in README is correct
