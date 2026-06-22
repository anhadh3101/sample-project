# taskman

A small, dependency-free command-line task manager written in Python.

## Install

No installation needed beyond Python 3.9+. Run it as a module:

```bash
python -m taskman.cli list
```

## Usage

```bash
python -m taskman.cli add "Write the report"   # add a task
python -m taskman.cli list                      # list all tasks
python -m taskman.cli done 1                     # mark task 1 complete
python -m taskman.cli rm 1                        # remove task 1
```

Tasks are stored as JSON in `~/.taskman.json`.

## Project layout

```
taskman/
  models.py    # Task dataclass
  storage.py   # JSON persistence
  service.py   # business logic
  cli.py       # argparse entry point
tests/
  test_service.py
```

## Development

```bash
pip install pytest
pytest
```
