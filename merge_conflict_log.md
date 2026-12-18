# Merge Conflict Log — AfyaPlus Week 6

## Real Resolved Merge Conflict

- **Branches:** `feat/mcp-logging-docs` and `feat/release-policy` merged into `main`
- **Conflicting file:** `CONTRIBUTING.md` (`## Code standards`)

### Conflict Output
```text
Auto-merging CONTRIBUTING.md
CONFLICT (content): Merge conflict in CONTRIBUTING.md
Automatic merge failed; fix conflicts and then commit the result.
```

### Conflict Markers Observed in `CONTRIBUTING.md`
```text
<<<<<<< HEAD
- Emit timestamped MCP tool logs to both stderr and mcp_tools.log for trace correlation.
=======
- Verify 200/401/403/422 curl checks and 7/7 MCP tests pass before tagging releases.
>>>>>>> feat/release-policy
```

### Resolution
Kept **both** standards in `CONTRIBUTING.md` so both MCP log correlation and pre-release curl/MCP verification remain enforced.

### Git History Graph (`git log --graph --oneline --all -n 10`)
```text
*   071f328 Merge branch 'feat/release-policy' into main (resolved CONTRIBUTING.md conflict)
|\  
| * 4c21481 docs(contributing): require pre-release curl and MCP test verification
* |   56f3f65 Merge branch 'feat/mcp-logging-docs' into main
|\ \  
| |/  
|/|   
| * 51a02f4 docs(contributing): document MCP tool log correlation standard
|/  
* fea2ebf feat(platform): add real curl/MCP/agent/trace verification and update docs
* b3dcb5b first commit
```