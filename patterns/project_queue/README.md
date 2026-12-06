# Project queue (reference implementation)

`project_queue.py` is a small, standard-library reference of the project queue pattern: a project has an
owner and pieces, pieces wait for other pieces, and a priority switch turns the whole project into a cascade.
Read `docs/project-queue.md` for the plain-language explanation and the diagram.

* `project_queue.py`: projects, pieces, waits-for, guard rules, priority cascade, block handling,
  missed-deadline alarm, per-item cost log. Wake and notify are hooks that only record by default.
* `example_config.json`: example wake paths for made-up bots.
* `test_project_queue.py`: 13 unit tests with made-up bots and dates. Run inside this folder:
  `python3 -m unittest -v`

It is a simplified rewrite for sharing, not a copy of a production file.
