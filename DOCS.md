# Code Documentation

## Project Structure

```
.
├── main.py                        # Entry point
├── config.py                      # Constants, weights, score mapping
├── db/
│   ├── database.py                # Schema, connection manager
│   └── seed.py                    # Initial data (criteria, courses, student)
├── models/
│   ├── student.py                 # Student dataclass
│   ├── course.py                  # Course dataclass
│   └── criteria.py                # Criterion, KanseiPair, SurveyAnswer dataclasses
├── repositories/
│   ├── student_repo.py            # Student CRUD
│   ├── course_repo.py             # Course CRUD + popularity query
│   └── criteria_repo.py           # Criteria, weights, system config
├── services/
│   ├── matching_service.py        # Core algorithm (e-values, rv)
│   ├── kansei_service.py          # Interactive Kansei survey logic
│   └── recommendation_service.py  # Orchestration layer
└── cli/
    ├── menus.py                   # Top-level menu loop
    ├── student_flow.py            # Student portal flows
    ├── admin_flow.py              # Admin portal flows
    └── display.py                 # Formatted console output
```

---

## config.py

| Symbol | Description |
|--------|-------------|
| `DB_PATH` | Path to the SQLite database file |
| `AGREEMENT_SCALE` | Maps keys 1–5 to `(label, float)` for Kansei survey input |
| `COMPETENCY_LEVELS` | Ordered list: `poor → moderate → decent → advanced → hard` |
| `COMPLEXITY_LEVELS` | Same scale, used for course complexity |
| `NO_RESTRICTION_VALUES` | Values like `"no review"` that always yield `e = 1.0` |
| `DEFAULT_WEIGHTS` | Initial attribute weights seeded into the DB |
| `DEFAULT_THRESHOLD` | Initial rv threshold (0.5) |
| `score_to_competency_level(score)` | Maps integer test score (0–100) to a competency level string |

---

## db/database.py

| Symbol | Description |
|--------|-------------|
| `SCHEMA` | Raw SQL string defining all 8 tables |
| `init_db(db)` | Runs `CREATE TABLE IF NOT EXISTS` for all tables |
| `get_db()` | Async context manager — yields an `aiosqlite.Connection` with `row_factory` and FK enforcement set |
| `is_seeded(db)` | Returns `True` if the `criteria` table has rows |

### Tables

| Table | Purpose |
|-------|---------|
| `students` | Student profiles with JSON columns for multi-value fields |
| `courses` | Course metadata with JSON columns for multi-value fields |
| `criteria` | 9 ICT criteria (t1–t9) |
| `kansei_words` | Negative/positive word pairs per criterion |
| `student_aspirations` | Computed aspiration score per student per criterion |
| `course_assessments` | Computed assessment score per course per criterion |
| `attribute_weights` | Admin-configurable weight per attribute |
| `system_config` | Key-value store for `threshold` and `top_k` |

---

## models/

### `Student`
```
id, name, student_code, subject, email, level, level_english, cpa,
programming_languages: list[str],  # JSON in DB
topics: list[str],
orientations: list[str],
competency_score: int | None,
competency_level: str | None,
aspirations: dict[int, float]      # criteria_id → score, loaded on demand
```

### `Course`
```
id, name, code, subject, teacher, faculty, lessons, level, level_english, cpa,
programming_languages: list[str],
topics: list[str],
orientations: list[str],
complexity: str,
is_active: bool,
assessments: dict[int, float]      # criteria_id → score, loaded on demand
```

### `Criterion`
```
id, code (t1–t9), description, display_order,
pairs: list[KanseiPair]
```

### `KanseiPair`
```
id, criteria_id, negative_word, positive_word, pair_order
```

---

## repositories/

All functions are `async` and take `db: aiosqlite.Connection` as first argument.

### student_repo.py

| Function | Description |
|----------|-------------|
| `create_student(db, student)` | Insert and return student with assigned `id` |
| `get_student_by_code(db, code)` | Lookup by student code |
| `get_student_by_id(db, id)` | Lookup by primary key |
| `update_competency(db, id, score, level)` | Persist competency test result |
| `save_aspirations(db, id, scores)` | Upsert list of `(criteria_id, score)` |
| `get_aspirations(db, id)` | Return `dict[criteria_id, score]` |
| `list_students(db)` | All students ordered by registration date |

### course_repo.py

| Function | Description |
|----------|-------------|
| `create_course(db, course)` | Insert and return course with assigned `id` |
| `get_all_active(db)` | All courses where `is_active = 1` |
| `get_all_active_with_assessments(db)` | Same, with `assessments` dict populated |
| `save_assessment(db, course_id, scores)` | Upsert list of `(criteria_id, score)` |
| `get_assessments(db, course_id)` | Return `dict[criteria_id, score]` |
| `get_value_popularity(db, column)` | Count occurrences of each value across all active courses for a JSON column |
| `deactivate_course(db, course_id)` | Set `is_active = 0` |

### criteria_repo.py

| Function | Description |
|----------|-------------|
| `get_all_with_words(db)` | All criteria with their `KanseiPair` lists populated |
| `get_weights(db)` | Return `dict[attribute_name, weight]` |
| `update_weight(db, attr, weight)` | Upsert a weight value |
| `get_config(db, key)` | Read a system config value |
| `set_config(db, key, value)` | Upsert a system config value |

---

## services/

### matching_service.py — Core Algorithm

**E-value for single-value attributes**
```
e = 1.0  if course value is in NO_RESTRICTION_VALUES
e = 1.0  if student_val == course_val (case-insensitive)
e = 0.0  otherwise
```

Special cases: `level_english` compares extracted TOEIC integers (`student >= course`);  
`cpa` compares floats (`student >= course`).

**E-value for multi-value attributes** (`compute_multi_value_e`)
```
e = 0.5 × (|P ∩ C| / |P|  +  Σ_{P∩C} ts / Σ_C ts)

P   = student values (set)
C   = course values (set)
ts  = popularity of a value = count of active courses containing it
```

**E-value for competency** (`_competency_e`)
```
e = 1.0  if COMPETENCY_LEVELS.index(student_level) >= COMPLEXITY_LEVELS.index(course_complexity)
e = 0.0  otherwise
```

**E-value for aspiration criteria** (`compute_aspiration_e`)
```
e_n = 1.0  if course_assessment_n >= student_aspiration_n
e_n = 0.0  otherwise
```

**Resultant value** (`compute_rv`)
```
sav = Σ e_pj × w_pj  +  e_competency × w_competency  +  Σ e_sn × w_aspiration
mv  = Σ w_pj          +  w_competency                  +  Σ w_aspiration
rv  = sav / mv
```

### kansei_service.py

`conduct_survey(db)` and `conduct_course_assessment(db)` — both run the same interactive loop:

For each criterion → for each Kansei pair:
1. User picks positive or negative word (`x = +1 / -1`)
2. User picks agreement level (`sj ∈ {0, 0.25, 0.5, 0.75, 1.0}`)
3. Pair score = `sj × x`

Criterion score: `r_vi = Σ(sj × x) / m` where `m` = number of pairs

Returns `list[tuple[criteria_id, score]]`.

### recommendation_service.py

| Function | Description |
|----------|-------------|
| `recommend(db, student_id)` | Returns top-k courses where `rv >= threshold`, sorted descending |
| `score_all_courses(db, student_id)` | Same as above but returns all courses without threshold filtering |

Both functions load student, aspirations, all courses + assessments, popularity maps, weights, and config in a single async pass before computing scores.

---

## cli/

### menus.py
- `main_menu()` — top-level loop, opens a fresh DB connection per iteration
- `student_menu(db)` — routes to student flow functions
- `admin_menu(db)` — routes to admin flow functions

### student_flow.py

| Function | Description |
|----------|-------------|
| `registration_flow(db)` | Collect and persist a new student profile |
| `competency_test_flow(db)` | Input score → classify level → persist |
| `aspiration_survey_flow(db)` | Run Kansei survey and persist results |
| `get_recommendations_flow(db)` | Display ranked recommendations with optional detail view |

### admin_flow.py

| Function | Description |
|----------|-------------|
| `add_course_flow(db)` | Collect course metadata, optionally run assessment |
| `assess_course_flow(db)` | Run Kansei assessment for an existing course |
| `view_courses_flow(db)` | List all active courses with optional detail |
| `deactivate_course_flow(db)` | Soft-delete a course |
| `view_students_flow(db)` | List all registered students |
| `configure_weights_flow(db)` | Update a single attribute weight |
| `configure_system_flow(db)` | Update threshold or top-k |

### display.py
Pure formatting helpers (`header`, `section`, `student_summary`, `course_summary`, `recommendation_list`, `recommendation_detail`, `course_table`, `weights_table`, `prompt`, `pause`). No business logic.
