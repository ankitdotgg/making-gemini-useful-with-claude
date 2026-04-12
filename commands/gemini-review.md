Use Gemini Pro to do a deep code review. Delegates the heavy reading to Gemini's 1M context so Claude stays lean.

## Instructions

1. Parse the target from $ARGUMENTS. Expect a folder path or file path.
   If no arguments, ask: "Which folder or file should Gemini review?"

2. Call `gemini_prompt` with:
   - `model`: `pro`
   - `thinking_level`: `high`
   - `working_directory`: The folder containing the target
   - `prompt`: Build this prompt:
     ```
     Review all source files in this directory for:
     1. Security issues (injection, auth bypass, secrets in code)
     2. Performance problems (N+1 queries, unbounded loops, missing pagination)
     3. Code quality (dead code, duplicated logic, overly complex functions)
     4. Error handling gaps (swallowed errors, missing validation)

     For each finding output a markdown table row:
     | File | Line/Area | Severity | Issue | Suggested Fix |

     Sort by severity (critical first). Max 15 findings.
     If the code is clean, say so in one sentence.
     ```

3. Present Gemini's findings to the user.

## Examples

```
/gemini-review ~/my-project/src
/gemini-review ~/Desktop/app/server
```

<!-- github.com/ankitdotgg/making-gemini-useful-with-claude -->
