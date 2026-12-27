# Student Management

A small Python program that keeps a list of students: add, search, enroll, drop, remove and export them. It needs nothing but Python.

[![CI](https://github.com/Athaher-Sayem/Student_Management/actions/workflows/ci.yml/badge.svg)](https://github.com/Athaher-Sayem/Student_Management/actions/workflows/ci.yml)

```bash
python students.py              # saves to students.json
python students.py cse.json     # another list
```

- Every change is saved at once. The new file replaces the old one only when it is complete.
- A damaged file is reported and never overwritten.
- Each ID can be used once, and `s101` is the same as `S101`.
- The CSV export opens in Excel, with Bangla names too.

`StudentDatabase` holds the rules, and `run` holds the menu, so the tests can check the rules without a keyboard: `pip install pytest`, then `pytest`.

## How it fits together

```mermaid
flowchart TD
    U[Keyboard] --> R[run: menu]
    R --> S[StudentDatabase: rules]
    S --> N[New file, complete]
    N -->|replaces| J[(students.json)]
    S --> C[CSV for Excel]
    J -->|damaged| X[Reported, never overwritten]
```

## Licence

[MIT](LICENSE).
