# MVC Task API

A small JSON API for a to-do list, written to show the **Model-View-Controller**
pattern clearly. It uses **only the Python standard library** (Python 3.14+):

| Need         | Standard library tool             |
| ------------ | --------------------------------- |
| HTTP server  | `http.server.ThreadingHTTPServer` |
| Database     | `sqlite3`                         |
| JSON         | `json`                            |
| Data classes | `dataclasses`                     |
| Tests        | `unittest`, `urllib.request`      |

No `pip install` needed.

## Run it

```bash
python -m app                       # http://127.0.0.1:8000
APP_PORT=9000 python -m app         # other settings: APP_HOST, APP_DATABASE
python -m unittest -v               # run the tests
```

## Try it

```bash
curl -s -X POST localhost:8000/tasks -d '{"title": "Learn MVC"}'
curl -s localhost:8000/tasks
curl -s "localhost:8000/tasks?done=false"
curl -s localhost:8000/tasks/1
curl -s -X PATCH localhost:8000/tasks/1 -d '{"done": true}'
curl -s -X DELETE localhost:8000/tasks/1 -i
```

| Method | Path               | Action                    | Success |
| ------ | ------------------ | ------------------------- | ------- |
| GET    | `/tasks`           | `TaskController.index`    | 200     |
| POST   | `/tasks`           | `TaskController.create`   | 201     |
| GET    | `/tasks/{task_id}` | `TaskController.show`     | 200     |
| PATCH  | `/tasks/{task_id}` | `TaskController.update`   | 200     |
| DELETE | `/tasks/{task_id}` | `TaskController.destroy`  | 204     |

Errors always look the same:

```json
{ "error": { "status": 422, "message": "Validation failed.", "details": { "title": "Title is required." } } }
```

## Project layout

```
app/
├── models/                 M — data, business rules, storage
│   ├── database.py         SQLite connection + schema
│   └── task.py             Task dataclass (validation) + TaskRepository (SQL)
├── views/                  V — how data is presented to the client
│   ├── json_view.py        generic JSON / error responses
│   └── task_view.py        Task -> JSON
├── controllers/            C — handle a request, coordinate M and V
│   └── task_controller.py
├── core/                   mini framework (not part of M, V or C)
│   ├── http.py             Request / Response objects
│   ├── router.py           URL + method -> controller action
│   └── server.py           http.server adapter
├── routes.py               the URL map
├── config.py               settings from environment variables
└── main.py                 wires everything together
tests/
├── test_models.py          models alone
├── test_controllers.py     controllers without a server
└── test_api.py             the real thing over HTTP
```

## How one request flows

```
curl POST /tasks {"title": "Learn MVC"}
      │
      ▼
core/server.py      turns raw HTTP into a Request object
      │
      ▼
core/router.py      finds the action for POST /tasks
      │
      ▼
CONTROLLER          TaskController.create
      │  reads JSON from the request
      │  builds Task(...) ───────────────► MODEL  Task.validate()
      │  tasks.add(task) ────────────────► MODEL  TaskRepository.add (SQL INSERT)
      │  picks a view ───────────────────► VIEW   task_view.render_task(task, 201)
      ▼
core/server.py      writes the Response back to the client
```

## The rules each layer follows

- **Model** knows nothing about HTTP or JSON. You could reuse it in a CLI or a GUI.
- **View** only formats data. It never queries the database or makes decisions.
- **Controller** is the glue. No SQL, no hand-built JSON; it asks the model and picks a view.

A quick way to check: `grep -r "import" app/models` should never mention `core`,
`views` or `controllers`.

## Exercises

1. Add a `description` field to tasks (model, view, and controller each change in one place).
2. Add `GET /tasks?search=word` that filters by title.
3. Add a second resource, e.g. `/projects`, with its own model, view and controller.
4. Add a `PUT /tasks/{task_id}` that replaces the whole task, and write tests for it.
5. Swap SQLite for an in-memory `dict` repository. Which files had to change? Why so few?
