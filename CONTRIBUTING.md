# Contributing to Project Omnicapability

Thank you for helping build genuine, verifiable open-source capabilities.

## Contribution Workflow

1. **Choose a Gap:** Inspect `registry/taxonomy/departments.yaml` and `RESEARCH_INDEX.md` to identify an unimplemented capability family.
2. **Scaffold via Tool Factory:**
   ```bash
   omni factory scaffold <dept>.<subcat>.<tool_name> --name "Descriptive Name" --category <dept> --subcategory <subcat> --description "Exact functionality"
   ```
3. **Implement Real Logic:** Write deterministic, well-tested code using standard libraries or permissive open-source dependencies. Never wrap paid services while labeling them `local_free`.
4. **Write Functional & Negative Tests:** Every tool requires at least one functional correctness test and one invalid-input test in `tests/`.
5. **Verify & Check Duplicates:**
   ```bash
   python -m unittest discover -s tests -v
   ```
6. **Update Knowledge Graph:** Add or update the corresponding department note in `vault/02 - Departments/` and update `CHANGELOG.md`.
